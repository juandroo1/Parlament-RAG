"""Frage → Erkennung → Retrieval → Antwort mit Quellen (Task 4.4, Spec 003 Task 8.4).

Dieselbe Pipeline nutzen `parlrag ask`, `POST /ask` (Task 5.1) und die Antwort-Evals
(Task 4.5), wie es plan.md (Abschnitt 1) verlangt. Person und Zeitraum aus der Frage erkennt
der `DetectingRetriever` (Spec 003, plan.md Abschnitt 7); liegt der Zeitraum ausserhalb der
Daten, antwortet die Pipeline ohne Suche und ohne LLM (AK-16.1).

Nennt die Frage eine Person (erkannt oder gesetzt), aber kein Thema, antwortet die Pipeline
mit der Themenliste der Person, ebenfalls ohne Suche und ohne LLM (Spec 005, US-25). Vorrang
haben «ausserhalb» und die Auswahl bei einem mehrdeutigen Namen.
"""

import time
from collections.abc import Callable
from dataclasses import dataclass

from sqlalchemy import Engine

from parlrag.config import Settings
from parlrag.db.session import get_engine
from parlrag.embeddings import get_embedder
from parlrag.generation.answer import AnswerGenerator, GeneratedAnswer
from parlrag.generation.topics import topics_answer
from parlrag.llm import get_llm
from parlrag.query.resolve import CatalogCache, Coverage, Resolution
from parlrag.query.search import DetectingRetriever, SearchOutcome
from parlrag.query.speakers import Speaker
from parlrag.query.topic import has_topic
from parlrag.query.topics import TopicList, list_topics
from parlrag.retrieval import (
    RetrievalConfig,
    Retriever,
    SearchFilters,
    SearchHit,
    SearchMode,
    SupportsSearch,
    get_reranker,
)
from parlrag.retrieval.fulltext import detect_query_language


@dataclass(frozen=True)
class AskResult:
    question: str
    filters: SearchFilters
    mode: SearchMode
    answer: GeneratedAnswer
    hits: list[SearchHit]
    min_similarity: float
    retrieval_ms: float
    generation_ms: float
    detected: tuple[str, ...] = ()  # erkannte Filter in `filters` (AK-17.5)
    speaker_candidates: tuple[Speaker, ...] = ()
    coverage: Coverage | None = None
    retried_without: tuple[str, ...] = ()
    topics: TopicList | None = None  # Themenliste statt Antwort (Spec 005, US-25)

    @property
    def total_ms(self) -> float:
        return self.retrieval_ms + self.generation_ms


TopicLister = Callable[[str, SearchFilters, str], TopicList]


class AskPipeline:
    def __init__(
        self,
        retriever: SupportsSearch,
        generator: AnswerGenerator,
        *,
        default_mode: SearchMode = "vector",
        clock: Callable[[], float] = time.perf_counter,
        topics: TopicLister | None = None,
    ) -> None:
        """`topics`: Themenliste (Person, Filter, Sprache); ohne sie keine Themenlisten."""
        self.retriever = retriever
        self.generator = generator
        self.default_mode = default_mode
        self.clock = clock
        self.topics = topics

    def warm_up(self, mode: SearchMode | None = None) -> float | None:
        """Lädt das Embedding-Modell vorab (Dauer in ms), damit die gemessene Suchzeit den
        einmaligen Start nicht enthält; None ohne Vektorsuche."""
        embedder = getattr(self.retriever, "embedder", None)
        if (mode or self.default_mode) == "fulltext":
            embedder = None
        reranker = getattr(self.retriever, "reranker", None)
        if embedder is None and reranker is None:
            return None
        start = self.clock()
        if embedder is not None:
            embedder.embed_query("Modell laden")
        if reranker is not None:
            reranker.score("Modell laden", ["Modell laden"])
        return (self.clock() - start) * 1000

    def ask(
        self,
        question: str,
        filters: SearchFilters | None = None,
        *,
        mode: SearchMode | None = None,
        detect: bool = True,
    ) -> AskResult:
        filters = filters or SearchFilters()
        mode = mode or self.default_mode
        start = self.clock()
        if isinstance(self.retriever, DetectingRetriever):
            resolution = self.retriever.resolve(question, filters, detect=detect)
        else:
            resolution = Resolution(filters=filters)
        if self._wants_topics(question, resolution) and self.topics is not None:
            return self._topics(question, resolution, mode, start)
        if isinstance(self.retriever, DetectingRetriever):
            outcome = self.retriever.run(
                question, filters, mode=mode, detect=detect, resolution=resolution
            )
        else:
            hits = self.retriever.search(question, filters, mode=mode)
            outcome = SearchOutcome(hits=hits, resolution=Resolution(filters=filters))
        retrieved = self.clock()
        resolution = outcome.resolution
        if resolution.out_of_range and resolution.coverage is not None:
            coverage = resolution.coverage
            answer = self.generator.out_of_range(question, coverage.first, coverage.last)
        else:
            answer = self.generator.generate(question, outcome.hits)
        done = self.clock()
        return AskResult(
            question=question,
            filters=resolution.filters,
            mode=mode,
            answer=answer,
            hits=outcome.hits,
            min_similarity=self.generator.min_similarity,
            retrieval_ms=(retrieved - start) * 1000,
            generation_ms=(done - retrieved) * 1000,
            detected=resolution.detected,
            speaker_candidates=resolution.speaker_candidates,
            coverage=resolution.coverage,
            retried_without=outcome.retried_without,
        )

    def _wants_topics(self, question: str, resolution: Resolution) -> bool:
        """Person gesetzt oder erkannt, Zeitraum in den Daten, Name eindeutig, kein Thema."""
        speaker = resolution.filters.speaker
        if speaker is None or resolution.out_of_range or resolution.speaker_candidates:
            return False
        return not has_topic(question, resolution.detection, speaker)

    def _topics(
        self, question: str, resolution: Resolution, mode: SearchMode, start: float
    ) -> AskResult:
        assert self.topics is not None and resolution.filters.speaker is not None
        language = detect_query_language(question) or "de"
        resolved = self.clock()
        topics = self.topics(resolution.filters.speaker, resolution.filters, language)
        answer = topics_answer(question, topics, resolution.filters, self.generator.prompt.version)
        done = self.clock()
        return AskResult(
            question=question,
            filters=resolution.filters,
            mode=mode,
            answer=answer,
            hits=[],
            min_similarity=self.generator.min_similarity,
            retrieval_ms=(resolved - start) * 1000,
            generation_ms=(done - resolved) * 1000,
            detected=resolution.detected,
            speaker_candidates=resolution.speaker_candidates,
            coverage=resolution.coverage,
            topics=topics,
        )


def database_topics(engine: Engine) -> TopicLister:
    """Themenliste aus der Datenbank der Suche (Spec 005, plan.md Abschnitt 5)."""

    def lister(speaker: str, filters: SearchFilters, language: str) -> TopicList:
        with engine.connect() as connection:
            return list_topics(connection, speaker, filters, language=language)

    return lister


def build_pipeline(
    settings: Settings | None = None, *, retriever: SupportsSearch | None = None
) -> AskPipeline:
    """Aus den Einstellungen; das LLM zuerst, damit ein fehlender Key oder eine fehlende
    Claude-CLI gemeldet wird, bevor das Embedding-Modell lädt. Ein übergebener Retriever
    wird geteilt (Eval-Runner: das Embedding-Modell nur einmal laden)."""
    settings = settings or Settings()
    llm = get_llm(settings)
    if retriever is None:
        retriever = with_detection(
            Retriever(
                get_engine(),
                get_embedder(settings),
                RetrievalConfig.from_settings(settings),
                get_reranker(settings),
            ),
            settings,
        )
    generator = AnswerGenerator(
        llm,
        context_chunks=settings.answer_context_chunks,
        min_similarity=settings.answer_min_similarity,
    )
    engine = getattr(retriever, "engine", None)
    return AskPipeline(
        retriever,
        generator,
        default_mode=settings.retrieval_mode,
        topics=database_topics(engine) if isinstance(engine, Engine) else None,
    )


def with_detection(retriever: Retriever, settings: Settings) -> DetectingRetriever:
    """Retriever mit Erkennung von Person und Zeitraum; der Katalog kommt aus derselben
    Datenbank und wird höchstens alle 10 Minuten neu geladen (plan.md, Abschnitt 3)."""
    return DetectingRetriever(
        retriever,
        CatalogCache(retriever.engine).get,
        min_similarity=settings.answer_min_similarity,
        enabled=settings.query_detection,
    )
