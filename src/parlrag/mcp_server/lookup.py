"""Dokumente und Geschäfte direkt aus `documents` lesen (Spec 004, plan.md Abschnitt 4).

`source_key` ist nur zusammen mit der Sprache eindeutig (UniqueConstraint auf `source_type`,
`source_id`, `language`); ohne Sprache gilt Deutsch vor Französisch.
"""

import re
from dataclasses import dataclass
from typing import Any

from sqlalchemy import Connection, text

from parlrag.mcp_server.schemas import Business, Document, Language, Speech, to_language

SOURCE_KEY = re.compile(r"^(transcript|business):([0-9]{1,12})$")
BUSINESS_NUMBER = r"^[0-9]{2}\.[0-9]{3,4}$"

_DOCUMENT_COLUMNS = """
source_type, source_id, language, title, text, speaker_name, speaker_function, parl_group,
canton, council, date, debate_dates, debate_councils, business_numbers, url
"""

_DOCUMENT_SQL = text(f"""
SELECT {_DOCUMENT_COLUMNS}
FROM documents
WHERE source_type = :source_type AND source_id = :source_id
ORDER BY (language = :language) DESC, language
""")

_BUSINESS_SQL = text(f"""
SELECT {_DOCUMENT_COLUMNS}
FROM documents
WHERE source_type = 'business' AND business_numbers @> CAST(ARRAY[:number] AS text[])
ORDER BY (language = :language) DESC, language, source_id
LIMIT 1
""")

# Je Votum eine Sprache: die gewünschte, sonst die andere.
_SPEECHES_SQL = text("""
SELECT * FROM (
    SELECT DISTINCT ON (source_id)
           source_id, language, title, speaker_name, speaker_function, parl_group, canton,
           council, date, sort_order, url
    FROM documents
    WHERE source_type = 'transcript' AND business_numbers @> CAST(ARRAY[:number] AS text[])
    ORDER BY source_id, (language = :language) DESC
) AS speech
ORDER BY date, sort_order NULLS LAST, source_id
""")


class LookupFailed(ValueError):
    """Ungültiger Schlüssel oder nichts gefunden; die Meldung geht an den Client."""


@dataclass(frozen=True)
class SpeechList:
    speeches: list[Speech]
    total: int


def parse_source_key(source_key: str) -> tuple[str, str]:
    match = SOURCE_KEY.match(source_key.strip())
    if match is None:
        raise LookupFailed(
            f"Invalid source_key {source_key!r}: expected transcript:<id> or business:<id>."
        )
    return match.group(1), match.group(2)


def get_document(connection: Connection, source_key: str, language: Language | None) -> Document:
    source_type, source_id = parse_source_key(source_key)
    rows = connection.execute(
        _DOCUMENT_SQL,
        {"source_type": source_type, "source_id": source_id, "language": language or "de"},
    ).all()
    if not rows:
        raise LookupFailed(f"No document {source_key} in the corpus.")
    available = [to_language(row.language) for row in rows]
    if language is not None and language not in available:
        raise LookupFailed(
            f"Document {source_key} is not available in {language!r}, only in "
            f"{', '.join(available)}."
        )
    row = rows[0]
    return Document(
        source_key=f"{row.source_type}:{row.source_id}",
        language=to_language(row.language),
        available_languages=sorted(available),
        source_type="transcript" if row.source_type == "transcript" else "business",
        title=row.title,
        text=row.text,
        speaker_name=row.speaker_name,
        speaker_function=row.speaker_function,
        parl_group=row.parl_group,
        canton=row.canton,
        council=row.council,
        date=row.date,
        debate_dates=list(row.debate_dates),
        debate_councils=list(row.debate_councils),
        business_numbers=list(row.business_numbers),
        url=row.url,
    )


def get_business(connection: Connection, number: str, language: Language) -> Business | None:
    row = connection.execute(_BUSINESS_SQL, {"number": number, "language": language}).first()
    if row is None:
        return None
    return Business(
        source_key=f"business:{row.source_id}",
        language=to_language(row.language),
        business_number=number,
        title=row.title,
        text=row.text,
        submission_date=row.date,
        debate_dates=list(row.debate_dates),
        debate_councils=list(row.debate_councils),
        url=row.url,
    )


def get_speeches(connection: Connection, number: str, language: Language, limit: int) -> SpeechList:
    rows = connection.execute(_SPEECHES_SQL, {"number": number, "language": language}).all()
    return SpeechList(speeches=[_speech(row) for row in rows[:limit]], total=len(rows))


def _speech(row: Any) -> Speech:
    return Speech(
        source_key=f"transcript:{row.source_id}",
        language=to_language(row.language),
        title=row.title,
        speaker_name=row.speaker_name,
        speaker_function=row.speaker_function,
        parl_group=row.parl_group,
        canton=row.canton,
        council=row.council,
        date=row.date,
        url=row.url,
    )
