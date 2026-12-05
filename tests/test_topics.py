"""Themen einer Person (Spec 005, US-25): Erkennung «ohne Thema» (AK-25.3), Themenliste aus der
Datenbank (AK-25.1, AK-25.2, AK-25.6) und Antworttext für alte Clients."""

import datetime as dt
import time
from collections.abc import Iterator
from itertools import count

import pytest
from sqlalchemy import Connection, Engine, text

from parlrag.evals.dataset import load_golden
from parlrag.generation.topics import display_name, period_phrase, topics_answer, topics_text
from parlrag.query.detect import Detection, detect
from parlrag.query.topic import content_words, has_topic
from parlrag.query.topics import SpeakerSpan, Topic, TopicList, clean_title, list_topics
from parlrag.retrieval import SearchFilters
from test_query_detection import CATALOG

D = dt.date
TODAY = D(2026, 11, 24)


def _topic(question: str) -> bool:
    return has_topic(question, detect(question, CATALOG, TODAY))


# --- Erkennung «ohne Thema» (AK-25.3) ----------------------------------------------------------


@pytest.mark.parametrize(
    "question",
    [
        "Was sagte Tamara Funiciello 2025?",
        "Was hat Bundesrat Rösti in der Herbstsession 2025 gesagt?",
        "Qu'a dit Céline Amaudruz en 2024 ?",
        "Worüber sprach Bundesrätin Keller-Sutter im März 2022?",
        "Zu welchen Themen sprach Damian Müller im Ständerat?",
        "Sur quels sujets Simonetta Sommaruga est-elle intervenue en 2021 ?",
        "Qu'a dit le conseiller fédéral Ueli Maurer ?",
        "Was sagte Maurer?",
        "De quoi a parlé Alain Berset en 2025 ?",
        "Was hat Albert Rösti in der Sommersession gesagt?",  # Session ohne Jahr: kein Thema
        "Was sagte Ueli Maurer im Jahr 2021?",
        "Welche Voten hielt Tamara Funiciello 2025?",
        "Was sagte Bundesrat Rösti seit 2025?",
        "Was sagte Bundesrätin Baume-Schneider zwischen 2024 und 2025?",
        "Qu'a déclaré Ignazio Cassis en mars 2022 ?",
        "Wozu äusserte sich Nationalrätin Funiciello in der Wintersession 2025?",
        "Qu'a-t-il dit, Guy Parmelin, en 2023 ?",
    ],
)
def test_questions_without_topic(question: str) -> None:
    assert not _topic(question), content_words(question, detect(question, CATALOG, TODAY))


@pytest.mark.parametrize(
    ("question", "words"),
    [
        ("Was sagte Funiciello 2025 zum Stalking?", ["Stalking"]),
        ("Was sagte Ueli Maurer zur AHV?", ["AHV"]),
        ("Qu'a dit Céline Amaudruz sur la LAMal en 2024 ?", ["LAMal"]),
        ("Was sagte Rösti 2025 zum Wolf?", ["Wolf"]),
        ("Wie begründete Keller-Sutter im März 2022 den Schutzstatus S?", ["Schutzstatus"]),
        ("Was sagte Maurer zum Budget 2022?", ["Budget"]),  # «Budget 2022» ist ein Titel
        ("Qu'a dit Sommaruga sur la réserve hydroélectrique ?", ["réserve", "hydroélectrique"]),
        ("Was sagte Bundesrat Rösti 2025 im Nationalrat zur Energie?", ["Energie"]),
        ("Was sagte Funiciello 2025 zu Frauen?", ["Frauen"]),
        ("Welche Themen sprach Funiciello 2025 zur Gleichstellung an?", ["Gleichstellung"]),
    ],
)
def test_questions_with_topic(question: str, words: list[str]) -> None:
    assert content_words(question, detect(question, CATALOG, TODAY)) == words


def test_set_speaker_counts_like_a_detected_one() -> None:
    """Gesetzte Person: Ihre Namenswörter sind kein Thema, auch ohne Erkennung."""
    assert not has_topic("Was sagte sie 2025?", Detection(), "Funiciello Tamara")
    assert not has_topic("Was sagte Funiciello?", Detection(), "Funiciello Tamara")
    assert has_topic("Was sagte Funiciello?", Detection())
    assert has_topic("Wolf", Detection(), "Rösti Albert")


def test_no_goldset_question_with_a_topic_becomes_a_topic_list() -> None:
    """Schutz vor Fehlgriffen (plan.md, Abschnitt 10): Nur die Fragen `ohne-thema` haben kein
    Thema; alle anderen laufen wie bisher durch Suche und LLM."""
    for item in load_golden():
        detection = detect(item.question, CATALOG, TODAY)
        assert has_topic(item.question, detection) != item.has("ohne-thema"), item.id


# --- Antworttext ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "shown"),
    [
        ("Funiciello Tamara", "Tamara Funiciello"),
        ("Keller-Sutter Karin", "Karin Keller-Sutter"),
        ("de Quattro Jacqueline", "Jacqueline de Quattro"),
        ("Bundeskanzlei", "Bundeskanzlei"),
    ],
)
def test_display_name(name: str, shown: str) -> None:
    assert display_name(name) == shown


@pytest.mark.parametrize(
    ("filters", "de", "fr"),
    [
        (SearchFilters(), "", ""),
        (SearchFilters(date_from=D(2025, 1, 1), date_to=D(2025, 12, 31)), "2025", "en 2025"),
        (
            SearchFilters(date_from=D(2022, 3, 1), date_to=D(2022, 3, 31)),
            "vom 1. März 2022 bis 31. März 2022",
            "du 1er mars 2022 au 31 mars 2022",
        ),
        (
            SearchFilters(date_from=D(2025, 1, 1)),
            "seit 1. Januar 2025",
            "depuis le 1er janvier 2025",
        ),
        (
            SearchFilters(date_to=D(2024, 12, 31)),
            "bis 31. Dezember 2024",
            "jusqu'au 31 décembre 2024",
        ),
    ],
)
def test_period_phrase(filters: SearchFilters, de: str, fr: str) -> None:
    assert period_phrase(filters, "de") == de
    assert period_phrase(filters, "fr") == fr


TOPICS = TopicList(
    speaker="Funiciello Tamara",
    topics=[
        Topic(
            business_number="25.041",
            title="Voranschlag 2026",
            councils=["NR"],
            first_date=D(2025, 12, 4),
            last_date=D(2025, 12, 18),
            votes=26,
            url="https://www.parlament.ch/v1",
        ),
        Topic(
            business_number="19.433",
            title="StGB-Tatbestände mit Stalking ergänzen",
            councils=["NR", "SR"],
            first_date=D(2025, 3, 10),
            last_date=D(2025, 3, 10),
            votes=1,
            url="https://www.parlament.ch/v2",
        ),
    ],
    total_topics=12,
    total_votes=40,
)
YEAR = SearchFilters(date_from=D(2025, 1, 1), date_to=D(2025, 12, 31))


def test_topics_text_in_german_and_french() -> None:
    assert topics_text(TOPICS, YEAR, "de").splitlines() == [
        "Tamara Funiciello sprach 2025 zu 12 Themen (40 Voten). Die häufigsten:",
        "",
        "- Voranschlag 2026 (25.041, NR, 26 Voten, 4.12.2025–18.12.2025)",  # noqa: RUF001
        "- StGB-Tatbestände mit Stalking ergänzen (19.433, NR/SR, 1 Votum, 10.3.2025)",
    ]
    french = topics_text(TOPICS, YEAR, "fr").splitlines()
    assert french[0] == (
        "Tamara Funiciello a pris la parole en 2025 sur 12 sujets (40 interventions). "
        "Les plus fréquents :"
    )
    assert (
        french[3]
        == "- StGB-Tatbestände mit Stalking ergänzen (19.433, NR/SR, 1 intervention, 10.3.2025)"
    )


def test_topics_text_without_votes_names_the_span() -> None:
    """AK-25.6: Keine Voten im Zeitraum, aber im Korpus."""
    empty = TopicList(
        speaker="Berset Alain",
        topics=[],
        total_topics=0,
        total_votes=0,
        speaker_span=SpeakerSpan(first=D(2019, 12, 4), last=D(2023, 12, 21)),
    )
    assert topics_text(empty, YEAR, "de") == (
        "Alain Berset hat 2025 nicht gesprochen. Die Voten von Alain Berset im Korpus reichen "
        "vom 4. Dezember 2019 bis 21. Dezember 2023."
    )
    assert topics_text(empty, YEAR, "fr") == (
        "Alain Berset n'a pas pris la parole en 2025. Les interventions de Alain Berset dans le "
        "corpus vont du 4 décembre 2019 au 21 décembre 2023."
    )
    nobody = empty.model_copy(update={"speaker_span": None})
    assert topics_text(nobody, YEAR, "de") == "Im Korpus gibt es keine Voten von Alain Berset."


def test_topics_answer_is_no_refusal_and_has_no_llm_usage() -> None:
    answer = topics_answer("Was sagte Tamara Funiciello 2025?", TOPICS, YEAR, "v1")
    assert not answer.insufficient_context and answer.insufficient_reason is None
    assert answer.sources == [] and answer.usage is None and answer.attempts == 0
    assert answer.answer.startswith("Tamara Funiciello sprach 2025")


@pytest.mark.parametrize(
    ("title", "clean"),
    [
        (
            "22.036 Bundesbeschluss\nüber eine besondere Besteuerung",
            "Bundesbeschluss über eine besondere Besteuerung",
        ),
        (
            "25.3866 Motion Michel Matthias.\nPFAS; 25.3902 Motion Vincenz-Stauffacher S.\nPFAS",
            "Motion Michel Matthias. PFAS",
        ),
        ("Fragestunde", "Fragestunde"),
    ],
)
def test_clean_title(title: str, clean: str) -> None:
    assert clean_title(title) == clean


# --- Themenliste aus der Datenbank (AK-25.1, AK-25.2, AK-25.6) --------------------------------

_ids = count(1)


def _vote(
    connection: Connection,
    speaker: str,
    number: str,
    day: dt.date,
    *,
    council: str = "NR",
    title: str | None = None,
    language: str = "de",
) -> None:
    n = next(_ids)
    connection.execute(
        text(
            "INSERT INTO documents (source_type, source_id, language, title, text, speaker_name, "
            "council, date, business_numbers, sort_order, url, raw_hash) VALUES ('transcript', "
            ":id, :language, :title, 'Votum', :speaker, :council, :date, ARRAY[:number], :n, "
            ":url, 'h')"
        ),
        {
            "id": str(100000 + n),
            "language": language,
            "title": title or f"{number} Traktandum {number}",
            "speaker": speaker,
            "council": council,
            "date": day,
            "number": number,
            "n": n,
            "url": f"https://www.parlament.ch/votum{n}",
        },
    )


def _business(connection: Connection, number: str, language: str, title: str) -> None:
    n = next(_ids)
    connection.execute(
        text(
            "INSERT INTO documents (source_type, source_id, language, title, text, date, "
            "business_numbers, url, raw_hash) VALUES ('business', :id, :language, :title, 'Text', "
            "'2024-01-01', ARRAY[:number], 'https://www.parlament.ch/g', 'h')"
        ),
        {"id": str(200000 + n), "language": language, "title": title, "number": number},
    )


@pytest.fixture
def topics_db(empty_db: Engine) -> Iterator[Engine]:
    with empty_db.begin() as c:
        _business(c, "24.001", "de", "Wolf. Regulierung")
        _business(c, "24.001", "fr", "Loup. Régulation")
        _business(c, "24.002", "de", "Budget 2025")
        for day in (D(2024, 3, 4), D(2024, 3, 5), D(2024, 6, 3)):
            _vote(c, "Rösti Albert", "24.001", day)
        _vote(c, "Rösti Albert", "24.001", D(2024, 6, 10), council="SR")
        _vote(c, "Rösti Albert", "24.002", D(2024, 12, 2))
        _vote(c, "Rösti Albert", "24.002", D(2024, 12, 9), council="SR")
        _vote(c, "Rösti Albert", "24.003", D(2025, 3, 3), title="24.003 Postulat X.\nEnergie")
        _vote(c, "Rösti Albert", "24.004", D(2023, 12, 5))
        _vote(c, "Funiciello Tamara", "24.001", D(2024, 3, 4))
    yield empty_db


@pytest.mark.db
def test_topics_are_grouped_sorted_and_counted(topics_db: Engine) -> None:
    with topics_db.connect() as c:
        result = list_topics(c, "Rösti Albert")
    assert [t.business_number for t in result.topics] == ["24.001", "24.002", "24.003", "24.004"]
    wolf = result.topics[0]
    assert wolf.title == "Wolf. Regulierung"
    assert wolf.councils == ["NR", "SR"] and wolf.votes == 4
    assert (wolf.first_date, wolf.last_date) == (D(2024, 3, 4), D(2024, 6, 10))
    assert wolf.url.startswith("https://www.parlament.ch/votum")
    # gleich viele Voten: das neueste Datum zuerst
    assert result.topics[2].title == "Postulat X. Energie"  # ohne Geschäftstext: aus dem Votum
    assert (result.total_topics, result.total_votes) == (4, 8)
    assert result.speaker_span is None


@pytest.mark.db
def test_topics_respect_period_council_limit_and_language(topics_db: Engine) -> None:
    with topics_db.connect() as c:
        year = list_topics(
            c, "Rösti Albert", SearchFilters(date_from=D(2024, 1, 1), date_to=D(2024, 12, 31))
        )
        states = list_topics(c, "Rösti Albert", SearchFilters(council="SR"))
        first = list_topics(c, "Rösti Albert", limit=1)
        french = list_topics(c, "Rösti Albert", language="fr")
    assert [t.business_number for t in year.topics] == ["24.001", "24.002"]
    assert (year.total_topics, year.total_votes) == (2, 6)
    assert [(t.business_number, t.votes) for t in states.topics] == [("24.002", 1), ("24.001", 1)]
    assert len(first.topics) == 1 and first.total_topics == 4  # Gesamtzahl trotz Grenze
    assert french.topics[0].title == "Loup. Régulation"
    assert french.topics[1].title == "Budget 2025"  # kein französischer Text: deutscher


@pytest.mark.db
def test_no_votes_in_period_gives_the_span(topics_db: Engine) -> None:
    """AK-25.6."""
    with topics_db.connect() as c:
        empty = list_topics(c, "Rösti Albert", SearchFilters(date_from=D(2026, 1, 1)))
        unknown = list_topics(c, "Niemand Nina")
    assert empty.topics == [] and (empty.total_topics, empty.total_votes) == (0, 0)
    assert empty.speaker_span == SpeakerSpan(first=D(2023, 12, 5), last=D(2025, 3, 3))
    assert unknown.topics == [] and unknown.speaker_span is None


@pytest.mark.db
def test_topic_list_is_fast(topics_db: Engine) -> None:
    """Qualitätsziel unter 500 ms; hier nur grob, gemessen wird auf dem echten Korpus."""
    with topics_db.connect() as c:
        start = time.perf_counter()
        list_topics(c, "Rösti Albert")
        assert time.perf_counter() - start < 0.5
