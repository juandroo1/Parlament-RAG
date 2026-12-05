"""Goldset `evals/datasets/golden.jsonl`: Schema und Laden (Task 3.1, plan.md Abschnitt 9).

Eine Zeile pro Frage. Erwartete Quellen sind Dokumente im Format `<source_type>:<source_id>`
(ein Votum oder ein Geschäftstext), nie Chunks. Fragen und Quellen bestimmt ein Mensch.

Fragen ohne Thema (`ohne-thema`, Spec 005) erwarten statt Quellen eine Themenliste: Sie sind
beantwortbar, haben keine erwarteten Quellen und nennen in `expected_topics` die
Geschäftsnummern, die in der Liste stehen müssen (leer, wenn die Person im Zeitraum nicht
gesprochen hat).
"""

import json
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from parlrag.ingest.mapping import Language
from parlrag.retrieval.filters import SearchFilters

DEFAULT_GOLDEN_PATH = Path("evals/datasets/golden.jsonl")

# fr: Frage auf Französisch; crosslingual: erwartete Voten in der anderen Sprache;
# filter: Frage mit Filter; unanswerable: Korpus enthält keine Antwort; wertend: verlangt eine
# Bewertung (AK-7.1); teilkorpus: Quellen in der Herbstsession 2026; smoke: Smoke-Suite;
# person-zeit: Frage nennt eine Person und/oder einen Zeitraum (Spec 003, US-19);
# ausserhalb: Zeitraum liegt ausserhalb des Datenbestands (AK-16.1), immer unbeantwortbar;
# legislatur-51: beantwortbare Frage zu 2019 bis 2023 (Spec 005, AK-24.2);
# ohne-thema: Frage mit Person, aber ohne Thema; erwartet ist die Themenliste (Spec 005, US-25).
Tag = Literal[
    "fr",
    "crosslingual",
    "filter",
    "unanswerable",
    "wertend",
    "teilkorpus",
    "smoke",
    "person-zeit",
    "ausserhalb",
    "legislatur-51",
    "ohne-thema",
]

SourceId = Annotated[str, Field(pattern=r"^(transcript|business):[0-9]+$")]
BusinessNumber = Annotated[str, Field(pattern=r"^[0-9]{2}\.[0-9]{3,4}$")]


class GoldenSetError(ValueError):
    """Das Goldset ist ungültig (mit Zeilennummer)."""


class GoldenItem(BaseModel):
    """Eine Frage des Goldsets mit den erwarteten Quellen."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(pattern=r"^q[0-9]{2,3}$")
    question: str = Field(min_length=10)
    language: Language
    filters: SearchFilters | None = None
    expected_source_ids: tuple[SourceId, ...]
    answerable: bool
    tags: tuple[Tag, ...] = ()
    expected_topics: tuple[BusinessNumber, ...] = ()
    notes: str | None = None

    @model_validator(mode="after")
    def _check_consistency(self) -> Self:
        problems = []
        if len(set(self.tags)) != len(self.tags):
            problems.append("Tag doppelt")
        if len(set(self.expected_source_ids)) != len(self.expected_source_ids):
            problems.append("Quelle doppelt")
        if self.answerable == self.has("unanswerable"):
            problems.append("`answerable` passt nicht zum Tag `unanswerable`")
        if self.has("ohne-thema"):
            if not self.answerable or self.expected_source_ids:
                problems.append("`ohne-thema`: beantwortbar, ohne Quellen (Themenliste)")
        elif self.answerable != bool(self.expected_source_ids):
            problems.append("beantwortbare Fragen brauchen Quellen, unbeantwortbare keine")
        if self.expected_topics and not self.has("ohne-thema"):
            problems.append("`expected_topics` nur bei `ohne-thema`")
        if len(set(self.expected_topics)) != len(self.expected_topics):
            problems.append("Thema doppelt")
        if self.has("ausserhalb") and self.answerable:
            problems.append("`ausserhalb` gilt nur für unbeantwortbare Fragen")
        if self.has("legislatur-51") and not self.answerable:
            problems.append("`legislatur-51` gilt nur für beantwortbare Fragen")
        if self.has("wertend") and not self.answerable:
            problems.append("wertende Fragen sind beantwortbar (Entscheidungsprotokoll 3.1)")
        if self.has("fr") != (self.language == "fr"):
            problems.append("Tag `fr` passt nicht zur Sprache")
        if self.has("filter") != (self.filters is not None):
            problems.append("Tag `filter` passt nicht zu `filters`")
        if self.filters is not None and self.filters == SearchFilters():
            problems.append("`filters` ist leer")
        if problems:
            raise ValueError("; ".join(problems))
        return self

    def has(self, tag: Tag) -> bool:
        return tag in self.tags

    @property
    def retrieval(self) -> bool:
        """Zählt zum Retrieval-Eval: beantwortbar mit erwarteten Quellen (nicht `ohne-thema`)."""
        return self.answerable and not self.has("ohne-thema")


def load_golden(path: Path = DEFAULT_GOLDEN_PATH) -> list[GoldenItem]:
    """Liest das Goldset; leere Zeilen werden übersprungen, IDs müssen eindeutig sein."""
    items: list[GoldenItem] = []
    seen: set[str] = set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = GoldenItem.model_validate(json.loads(line))
        except (json.JSONDecodeError, ValidationError) as exc:
            raise GoldenSetError(f"{path.name}, Zeile {number}: {exc}") from exc
        if item.id in seen:
            raise GoldenSetError(f"{path.name}, Zeile {number}: ID {item.id} doppelt")
        seen.add(item.id)
        items.append(item)
    return items
