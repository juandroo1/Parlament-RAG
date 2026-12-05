"""Themen einer Person (Spec 005, US-25; plan.md Abschnitt 5).

Eine Abfrage auf `documents`, ohne Suche nach Ähnlichkeit und ohne LLM (AK-25.2): Voten der
Person, gefiltert nach Zeitraum, Rat und Fraktion, gruppiert nach der ersten Geschäftsnummer
des Traktandums. Pro Thema: Titel in der Sprache der Frage (aus dem Geschäftstext, sonst aus dem
Votum), Räte, erstes und letztes Datum, Zahl der Voten und Link zum neuesten Votum. Sortiert
nach Zahl der Voten, dann nach dem neuesten Datum; höchstens `limit` Themen, dazu die
Gesamtzahlen (AK-25.1). Ohne Voten im Zeitraum: leere Liste und der Zeitraum aller Voten der
Person im Korpus (AK-25.6).
"""

import datetime as dt
import re

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Connection, text

from parlrag.retrieval.filters import SearchFilters

MAX_TOPICS = 15

TOPICS_SQL = text("""
WITH votes AS (
    SELECT business_numbers[1] AS business_number, council, date, sort_order, url, title
    FROM documents
    WHERE source_type = 'transcript'
      AND speaker_name = :speaker
      AND (CAST(:date_from AS date) IS NULL OR date >= CAST(:date_from AS date))
      AND (CAST(:date_to AS date) IS NULL OR date <= CAST(:date_to AS date))
      AND (CAST(:council AS text) IS NULL OR council = CAST(:council AS text))
      AND (CAST(:parl_group AS text) IS NULL OR parl_group = CAST(:parl_group AS text))
),
topics AS (
    SELECT business_number,
           count(*) AS votes,
           min(date) AS first_date,
           max(date) AS last_date,
           array_agg(DISTINCT council) FILTER (WHERE council IS NOT NULL) AS councils,
           (array_agg(url ORDER BY date DESC, sort_order DESC NULLS LAST))[1] AS url,
           (array_agg(title ORDER BY date DESC, sort_order DESC NULLS LAST))[1] AS vote_title
    FROM votes
    GROUP BY business_number
)
SELECT topics.*,
       count(*) OVER () AS total_topics,
       sum(votes) OVER () AS total_votes,
       business.title AS business_title
FROM topics
LEFT JOIN LATERAL (
    SELECT title
    FROM documents
    WHERE source_type = 'business' AND business_numbers @> ARRAY[topics.business_number]
    ORDER BY (language = :language) DESC
    LIMIT 1
) AS business ON true
ORDER BY votes DESC, last_date DESC, business_number
LIMIT :limit
""")

SPAN_SQL = text("""
SELECT min(date) AS first_date, max(date) AS last_date
FROM documents
WHERE source_type = 'transcript' AND speaker_name = :speaker
""")

COUNCIL_ORDER = {"NR": 0, "SR": 1, "V": 2}
# «25.3866 Motion Michel Matthias. …; 25.3902 Motion …»: Nummer vorne, weitere Geschäfte danach
LEADING_NUMBER = re.compile(r"^\s*\d{2}\.\d{3,4}\s+")
NEXT_BUSINESS = re.compile(r";\s*\d{2}\.\d{3,4}\s")


class Topic(BaseModel):
    model_config = ConfigDict(frozen=True)

    business_number: str = Field(description="Erste Geschäftsnummer des Traktandums, z. B. 22.072.")
    title: str = Field(description="Titel des Geschäfts in der Sprache der Frage, falls vorhanden.")
    councils: list[str] = Field(description="Räte der Voten: NR, SR, V.")
    first_date: dt.date = Field(description="Datum des ersten Votums zum Thema.")
    last_date: dt.date = Field(description="Datum des neuesten Votums zum Thema.")
    votes: int = Field(description="Zahl der Voten der Person zum Thema.")
    url: str = Field(description="Neuestes Votum auf parlament.ch.")


class SpeakerSpan(BaseModel):
    model_config = ConfigDict(frozen=True)

    first: dt.date = Field(description="Erstes Votum der Person im Korpus.")
    last: dt.date = Field(description="Neuestes Votum der Person im Korpus.")


class TopicList(BaseModel):
    model_config = ConfigDict(frozen=True)

    speaker: str = Field(description="Person wie in den Daten, «Nachname Vorname».")
    topics: list[Topic] = Field(description="Höchstens 15 Themen, die häufigsten zuerst.")
    total_topics: int = Field(description="Zahl aller Themen der Person im Zeitraum.")
    total_votes: int = Field(description="Zahl aller Voten der Person im Zeitraum.")
    speaker_span: SpeakerSpan | None = Field(
        default=None,
        description="Nur ohne Voten im Zeitraum: Zeitraum aller Voten der Person (AK-25.6).",
    )


def clean_title(title: str) -> str:
    """Titel eines Votums ohne Nummer vorne und ohne weitere Geschäfte desselben Traktandums."""
    first = NEXT_BUSINESS.split(title, maxsplit=1)[0]
    return " ".join(LEADING_NUMBER.sub("", first).split())


def list_topics(
    connection: Connection,
    speaker: str,
    filters: SearchFilters | None = None,
    *,
    language: str = "de",
    limit: int = MAX_TOPICS,
) -> TopicList:
    filters = filters or SearchFilters()
    rows = connection.execute(
        TOPICS_SQL,
        {
            "speaker": speaker,
            "date_from": filters.date_from,
            "date_to": filters.date_to,
            "council": filters.council,
            "parl_group": filters.parl_group,
            "language": language,
            "limit": limit,
        },
    ).all()
    topics = [
        Topic(
            business_number=row.business_number,
            title=" ".join((row.business_title or "").split()) or clean_title(row.vote_title),
            councils=sorted(row.councils or [], key=lambda council: COUNCIL_ORDER.get(council, 9)),
            first_date=row.first_date,
            last_date=row.last_date,
            votes=row.votes,
            url=row.url,
        )
        for row in rows
    ]
    if topics:
        return TopicList(
            speaker=speaker,
            topics=topics,
            total_topics=rows[0].total_topics,
            total_votes=int(rows[0].total_votes),
        )
    span = connection.execute(SPAN_SQL, {"speaker": speaker}).one()
    return TopicList(
        speaker=speaker,
        topics=[],
        total_topics=0,
        total_votes=0,
        speaker_span=(
            SpeakerSpan(first=span.first_date, last=span.last_date)
            if span.first_date is not None
            else None
        ),
    )
