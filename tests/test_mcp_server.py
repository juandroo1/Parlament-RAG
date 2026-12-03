"""MCP-Tools gegen `parlrag_test` (Task 9.1; AK-20.1, AK-20.2, AK-21.1 bis AK-21.5).

Daten: Herbstsession 2026, Sitzungstag 15.09.2026 (Ständerat), Geschäft 25.3906, Deutsch und
Französisch. Die Suche läuft im Volltext-Modus, damit die Treffer ohne Embedding-Modell
deterministisch sind; der Client des SDK spricht den Server im Speicher an.
"""

import datetime as dt
from typing import Any

import anyio
import pytest
from mcp import Client
from mcp.types import CallToolResult, Tool
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import sessionmaker

from fakes import FakeEmbedder
from ingest_fakes import PFAS_DAY, FixtureSource
from parlrag.index.indexer import IndexConfig, index_documents
from parlrag.ingest.mapping import Language
from parlrag.ingest.pipeline import run_ingest
from parlrag.mcp_server import build_server
from parlrag.query.resolve import CatalogCache
from parlrag.query.search import DetectingRetriever
from parlrag.retrieval import RetrievalConfig, Retriever, SearchFilters

BOTH: frozenset[Language] = frozenset({"de", "fr"})
BUSINESS = "25.3906"
TOOLS = {"search_debates", "get_document", "get_business"}


@pytest.fixture(scope="module")
def corpus(migrated_engine: Engine) -> Engine:
    """Einmal pro Modul laden und indexieren (die Tools lesen nur)."""
    with migrated_engine.begin() as connection:
        connection.execute(text("TRUNCATE documents CASCADE"))
    run_ingest(FixtureSource(), sessionmaker(migrated_engine), PFAS_DAY, PFAS_DAY, BOTH)
    index_documents(migrated_engine, FakeEmbedder(), IndexConfig(model_name="fake/model"))
    return migrated_engine


def retriever(engine: Engine) -> Retriever:
    return Retriever(engine, FakeEmbedder(), RetrievalConfig(mode="fulltext"))


def searcher(engine: Engine) -> DetectingRetriever:
    return DetectingRetriever(retriever(engine), CatalogCache(engine).get, min_similarity=0.55)


def server_for(engine: Engine) -> Any:
    search = searcher(engine)
    return build_server(engine=lambda: engine, searcher=lambda: search)


def call(engine: Engine, tool: str, arguments: dict[str, Any]) -> CallToolResult:
    async def run() -> CallToolResult:
        async with Client(server_for(engine)) as client:
            return await client.call_tool(tool, arguments)

    return anyio.run(run)


def ok(engine: Engine, tool: str, arguments: dict[str, Any]) -> dict[str, Any]:
    result = call(engine, tool, arguments)
    assert not result.is_error, result.content
    content: dict[str, Any] | None = result.structured_content
    assert content is not None
    return content


def error_text(engine: Engine, tool: str, arguments: dict[str, Any]) -> str:
    result = call(engine, tool, arguments)
    assert result.is_error
    return " ".join(getattr(block, "text", "") for block in result.content)


def list_tools(engine: Engine) -> list[Tool]:
    async def run() -> list[Tool]:
        async with Client(server_for(engine)) as client:
            return (await client.list_tools()).tools

    return anyio.run(run)


def rows(engine: Engine, sql: str, **params: Any) -> list[Any]:
    with engine.connect() as connection:
        return list(connection.execute(text(sql), params))


# --- tools/list (ohne Datenbank) ----------------------------------------------------------


def test_lists_exactly_the_read_only_tools_with_schemas() -> None:
    unused = create_engine("sqlite://")
    tools = {tool.name: tool for tool in list_tools(unused)}

    assert set(tools) == TOOLS
    for tool in tools.values():
        assert tool.description and "\n" not in tool.description
        assert tool.output_schema is not None
        assert tool.annotations is not None
        assert tool.annotations.read_only_hint is True
        assert tool.annotations.idempotent_hint is True
        assert tool.annotations.destructive_hint is False
    search = tools["search_debates"].input_schema
    assert search["required"] == ["query"]
    assert {"council", "date_from", "date_to", "parl_group", "speaker", "limit"} <= set(
        search["properties"]
    )
    business = tools["get_business"].input_schema["properties"]["business_number"]
    assert business["pattern"] == r"^[0-9]{2}\.[0-9]{3,4}$"


# --- search_debates -------------------------------------------------------------------------


@pytest.mark.db
def test_search_returns_the_same_hits_as_the_retriever(corpus: Engine) -> None:
    result = ok(corpus, "search_debates", {"query": "PFAS Trinkwasser", "limit": 5})

    expected = retriever(corpus).search("PFAS Trinkwasser", SearchFilters(), top_n=5)
    assert expected, "Fixture muss Treffer liefern"
    assert [(hit["source_key"], hit["language"]) for hit in result["hits"]] == [
        (hit.source_key, hit.language) for hit in expected
    ]
    first = result["hits"][0]
    assert first["text"] == expected[0].text
    assert first["url"].startswith("https://www.parlament.ch/")
    assert first["rank"] == 1
    assert result["coverage"] == {
        "first": PFAS_DAY.isoformat(),
        "last": PFAS_DAY.isoformat(),
        "partial": False,
    }
    assert result["out_of_range"] is False


@pytest.mark.db
def test_search_applies_filters_and_does_not_detect_from_the_query(corpus: Engine) -> None:
    # «Michel» im Suchtext setzt keinen Personenfilter (AK-21.1); der gesetzte Filter wirkt.
    unfiltered = ok(corpus, "search_debates", {"query": "Michel PFAS", "limit": 30})
    assert any(hit["source_type"] == "business" for hit in unfiltered["hits"])

    filtered = ok(
        corpus,
        "search_debates",
        {"query": "PFAS", "speaker": "Michel Matthias", "council": "SR", "limit": 30},
    )
    assert filtered["hits"]
    for hit in filtered["hits"]:
        assert hit["source_type"] == "transcript"
        assert hit["speaker_name"] == "Michel Matthias"
        assert hit["council"] == "SR"


@pytest.mark.db
def test_search_outside_the_corpus_does_not_search(corpus: Engine) -> None:
    result = ok(
        corpus,
        "search_debates",
        {"query": "PFAS", "date_from": "2020-01-01", "date_to": "2020-12-31"},
    )
    assert result["hits"] == []
    assert result["out_of_range"] is True
    assert result["coverage"]["last"] == PFAS_DAY.isoformat()


@pytest.mark.db
def test_search_reports_partial_coverage(corpus: Engine) -> None:
    result = ok(corpus, "search_debates", {"query": "PFAS", "date_from": "2020-01-01"})
    assert result["hits"]
    assert result["coverage"]["partial"] is True


@pytest.mark.db
@pytest.mark.parametrize(
    ("arguments", "fragment"),
    [
        ({"query": "PFAS", "date_from": "2026-10-01", "date_to": "2026-09-01"}, "date_from"),
        ({"query": ""}, "query"),
        ({"query": "PFAS", "limit": 31}, "limit"),
        ({"query": "PFAS", "council": "XX"}, "council"),
    ],
)
def test_search_rejects_invalid_input(
    corpus: Engine, arguments: dict[str, Any], fragment: str
) -> None:
    assert fragment in error_text(corpus, "search_debates", arguments)


# --- get_document ---------------------------------------------------------------------------


def _stored(engine: Engine, source_type: str, source_id: str) -> dict[str, Any]:
    return {
        row.language: row
        for row in rows(
            engine,
            "SELECT language, text, url, speaker_name FROM documents "
            "WHERE source_type = :type AND source_id = :id",
            type=source_type,
            id=source_id,
        )
    }


@pytest.mark.db
def test_get_document_returns_full_text_german_first(corpus: Engine) -> None:
    # Das Geschäft liegt in beiden Sprachen vor (Voten nur in ihrer Originalsprache).
    source_id = str(
        rows(corpus, "SELECT source_id FROM documents WHERE source_type = 'business' LIMIT 1")[
            0
        ].source_id
    )
    stored = _stored(corpus, "business", source_id)
    assert set(stored) == {"de", "fr"}

    german = ok(corpus, "get_document", {"source_key": f"business:{source_id}"})
    french = ok(corpus, "get_document", {"source_key": f"business:{source_id}", "language": "fr"})

    assert german["language"] == "de" and german["text"] == stored["de"].text
    assert french["language"] == "fr" and french["text"] == stored["fr"].text
    assert german["available_languages"] == ["de", "fr"]
    assert german["source_key"] == f"business:{source_id}"
    assert german["url"] == stored["de"].url
    assert german["source_type"] == "business" and german["speaker_name"] is None
    assert BUSINESS in german["business_numbers"]


@pytest.mark.db
def test_get_document_returns_a_speech_in_its_only_language(corpus: Engine) -> None:
    row = rows(
        corpus,
        "SELECT source_id, language FROM documents WHERE source_type = 'transcript' "
        "AND language = 'fr' ORDER BY source_id LIMIT 1",
    )[0]
    key = f"transcript:{row.source_id}"
    stored = _stored(corpus, "transcript", str(row.source_id))

    # Ohne Sprache: Deutsch gibt es nicht, also die französische Fassung.
    speech = ok(corpus, "get_document", {"source_key": key})
    assert speech["language"] == "fr" and speech["available_languages"] == ["fr"]
    assert speech["text"] == stored["fr"].text
    assert speech["speaker_name"] == stored["fr"].speaker_name

    message = error_text(corpus, "get_document", {"source_key": key, "language": "de"})
    assert "not available in 'de'" in message


@pytest.mark.db
@pytest.mark.parametrize(
    ("source_key", "fragment"),
    [
        ("transcript:999999999", "No document"),
        ("speech:1", "Invalid source_key"),
        ("transcript:abc", "Invalid source_key"),
    ],
)
def test_get_document_reports_unknown_and_invalid_keys(
    corpus: Engine, source_key: str, fragment: str
) -> None:
    assert fragment in error_text(corpus, "get_document", {"source_key": source_key})


# --- get_business ---------------------------------------------------------------------------


def _speech_ids(engine: Engine) -> list[str]:
    found = rows(
        engine,
        """SELECT DISTINCT source_id FROM documents
           WHERE source_type = 'transcript' AND :number = ANY(business_numbers)""",
        number=BUSINESS,
    )
    return sorted(str(row.source_id) for row in found)


@pytest.mark.db
def test_get_business_returns_text_and_each_speech_once(corpus: Engine) -> None:
    speech_ids = _speech_ids(corpus)
    assert speech_ids, "Fixture muss Voten zum Geschäft enthalten"
    title = rows(
        corpus,
        "SELECT title FROM documents WHERE source_type = 'business' AND language = 'de'",
    )[0].title

    result = ok(corpus, "get_business", {"business_number": BUSINESS})

    business = result["business"]
    assert business["business_number"] == BUSINESS
    assert business["language"] == "de" and business["title"] == title
    assert business["text"] and business["url"].startswith("https://www.parlament.ch/")
    assert business["debate_dates"] == [PFAS_DAY.isoformat()]
    keys = [speech["source_key"] for speech in result["speeches"]]
    assert sorted(key.split(":")[1] for key in keys) == speech_ids
    assert result["speeches_total"] == len(speech_ids)
    dates = [dt.date.fromisoformat(speech["date"]) for speech in result["speeches"]]
    assert dates == sorted(dates)
    assert result["coverage"]["last"] == PFAS_DAY.isoformat()


@pytest.mark.db
def test_get_business_prefers_the_requested_language(corpus: Engine) -> None:
    result = ok(corpus, "get_business", {"business_number": BUSINESS, "language": "fr"})
    assert result["business"]["language"] == "fr"
    french = {
        str(row.source_id)
        for row in rows(
            corpus,
            "SELECT source_id FROM documents WHERE source_type = 'transcript' "
            "AND language = 'fr' AND :number = ANY(business_numbers)",
            number=BUSINESS,
        )
    }
    for speech in result["speeches"]:
        expected = "fr" if speech["source_key"].split(":")[1] in french else "de"
        assert speech["language"] == expected


@pytest.mark.db
def test_get_business_limits_the_list_but_reports_the_total(corpus: Engine) -> None:
    result = ok(corpus, "get_business", {"business_number": BUSINESS, "speeches_limit": 1})
    assert len(result["speeches"]) == 1
    assert result["speeches_total"] == len(_speech_ids(corpus))


@pytest.mark.db
def test_get_business_unknown_number_names_the_covered_period(corpus: Engine) -> None:
    message = error_text(corpus, "get_business", {"business_number": "99.9999"})
    assert "No business 99.9999" in message
    assert PFAS_DAY.isoformat() in message


@pytest.mark.db
@pytest.mark.parametrize("number", ["25-3906", "2025.3906", "25.39", "abc"])
def test_get_business_rejects_invalid_numbers(corpus: Engine, number: str) -> None:
    assert "business_number" in error_text(corpus, "get_business", {"business_number": number})


# --- Datenbank nicht erreichbar -------------------------------------------------------------


def test_tools_report_an_unreachable_database() -> None:
    unreachable = create_engine(
        "postgresql+psycopg://user:secret@127.0.0.1:1/none", connect_args={"connect_timeout": 1}
    )
    message = error_text(unreachable, "get_document", {"source_key": "transcript:1"})
    assert "database is not reachable" in message
    assert "secret" not in message
