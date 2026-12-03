"""Ausgaben der MCP-Tools (Spec 004, plan.md Abschnitt 4). Das SDK leitet daraus das
Ausgabeschema ab (`outputSchema`) und liefert die Werte als `structuredContent`."""

import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field

from parlrag.query.resolve import Coverage as ResolvedCoverage
from parlrag.retrieval import SearchHit

Language = Literal["de", "fr"]
SourceType = Literal["transcript", "business"]


class Coverage(BaseModel):
    """Zeitraum der Voten im Korpus (AK-16.3)."""

    first: dt.date = Field(description="First date of speeches in the corpus.")
    last: dt.date = Field(description="Last date of speeches in the corpus (data cutoff).")
    partial: bool = Field(
        default=False, description="The requested date range reaches beyond the corpus."
    )

    @classmethod
    def from_resolved(cls, coverage: ResolvedCoverage | None) -> "Coverage | None":
        if coverage is None:
            return None
        return cls(first=coverage.first, last=coverage.last, partial=coverage.partial)


class Hit(BaseModel):
    source_key: str = Field(
        description="Document key `<source_type>:<id>`, e.g. transcript:418982."
    )
    language: Language = Field(description="Language of this version; use it with get_document.")
    source_type: SourceType = Field(description="transcript = speech, business = business text.")
    title: str
    speaker_name: str | None = Field(description="Speaker as `Last First`; null for businesses.")
    speaker_function: str | None = Field(description="E.g. BR-F for a Federal Councillor.")
    parl_group: str | None
    canton: str | None
    council: str | None = Field(description="NR = National Council, SR = Council of States.")
    date: dt.date
    business_numbers: list[str]
    section: str | None
    text: str = Field(description="Excerpt (one chunk) verbatim; full text via get_document.")
    url: str = Field(description="Original on parlament.ch.")
    rank: int
    similarity: float | None = Field(description="Cosine similarity of the vector search.")

    @classmethod
    def from_search_hit(cls, hit: SearchHit) -> "Hit":
        return cls(
            source_key=hit.source_key,
            language=to_language(hit.language),
            source_type=_source_type(hit.source_type),
            title=hit.title,
            speaker_name=hit.speaker_name,
            speaker_function=hit.speaker_function,
            parl_group=hit.parl_group,
            canton=hit.canton,
            council=hit.council,
            date=hit.date,
            business_numbers=list(hit.business_numbers),
            section=hit.section,
            text=hit.text,
            url=hit.url,
            rank=hit.rank,
            similarity=hit.vector_similarity,
        )


class SearchResult(BaseModel):
    hits: list[Hit]
    coverage: Coverage | None = Field(description="Date range of speeches in the corpus.")
    out_of_range: bool = Field(
        description="The date filters lie entirely outside the corpus; no search was run."
    )


class Document(BaseModel):
    source_key: str
    language: Language
    available_languages: list[Language]
    source_type: SourceType
    title: str
    text: str = Field(description="Full text verbatim.")
    speaker_name: str | None
    speaker_function: str | None
    parl_group: str | None
    canton: str | None
    council: str | None
    date: dt.date = Field(description="Date of the speech, or submission date of a business.")
    debate_dates: list[dt.date]
    debate_councils: list[str]
    business_numbers: list[str]
    url: str


class Business(BaseModel):
    source_key: str
    language: Language
    business_number: str
    title: str
    text: str = Field(description="Business text verbatim (submitted text, reasons, etc.).")
    submission_date: dt.date
    debate_dates: list[dt.date]
    debate_councils: list[str]
    url: str


class Speech(BaseModel):
    source_key: str
    language: Language
    title: str
    speaker_name: str | None
    speaker_function: str | None
    parl_group: str | None
    canton: str | None
    council: str | None
    date: dt.date
    url: str


class BusinessResult(BaseModel):
    business: Business | None = Field(description="Null if only speeches are in the corpus.")
    speeches: list[Speech] = Field(description="Speeches on this business, by date and order.")
    speeches_total: int
    coverage: Coverage | None


def to_language(value: str) -> Language:
    if value not in ("de", "fr"):
        raise ValueError(f"unbekannte Sprache {value!r}")
    return "de" if value == "de" else "fr"


def _source_type(value: str) -> SourceType:
    if value not in ("transcript", "business"):
        raise ValueError(f"unbekannter Typ {value!r}")
    return "transcript" if value == "transcript" else "business"
