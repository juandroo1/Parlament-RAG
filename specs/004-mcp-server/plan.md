# Plan 004 – MCP-Server

Status: Freigegeben · Version 1.0 · gehört zu [spec.md](spec.md)

## 1. Grundsatz

- Der MCP-Server ist eine dünne Schicht über dem, was es schon gibt: Retriever und Katalog aus Spec 001 und Spec 003, die Tabelle `documents`. Keine neue Tabelle, keine Migration, keine Änderung an Retrieval, Chunking oder Prompts.
- Er läuft im bestehenden FastAPI-App des Service `app` (gleicher Prozess, gleiche Engine, gleiches Embedding-Modell). Kein neuer Container, kein neuer Port.
- Jedes Tool ist rein lesend, ohne LLM. Fehler werden zu Tool-Fehlern mit verständlicher Meldung, nie zu einem Absturz.

## 2. Stack

- Offizielles MCP-SDK für Python, `mcp` 2.x (`mcp>=2.3,<3`). In Version 2 heisst die Klasse `MCPServer` (`from mcp.server import MCPServer`), nicht mehr `FastMCP`. Geprüft gegen die Doku unter py.sdk.modelcontextprotocol.io und das installierte Paket 2.3.0.
- Transport: Streamable HTTP über `MCPServer.streamable_http_app()`.

## 3. Einbindung in die API

- `parlrag.api.main.create_app()` baut den FastAPI-App; `app = create_app()` bleibt der Einstiegspunkt für uvicorn (`parlrag.api.main:app`).
- Ist MCP eingeschaltet, hängt `create_app()` die Starlette-App des MCP-Servers als letzte Route unter `/` ein (`app.mount("/", …)`), mit `streamable_http_path="/mcp"`. Die Routen der API (`/health`, `/ask`, `/speakers`) stehen davor und haben Vorrang. So ist der Endpunkt genau `/mcp`, ohne Weiterleitung von `/mcp` auf `/mcp/` (ein POST, der umgeleitet wird, ist bei Clients fehleranfällig).
- Der Lifespan des FastAPI-App startet `session_manager.run()` des MCP-Servers; der Lifespan einer eingehängten App läuft sonst nicht. `run()` geht pro Session-Manager nur einmal, deshalb erzeugt jeder Aufruf von `create_app()` eine neue Starlette-App mit eigenem Session-Manager (wichtig für Tests).
- Synchrone Tool-Funktionen: Das SDK führt sie in einem Worker-Thread aus, wie FastAPI die synchronen Endpunkte. Datenbank und Embedding-Modell werden wie bei `POST /ask` benutzt.

## 4. Tools

Modul `parlrag.mcp_server`: `schemas.py` (Ausgabemodelle, Pydantic), `lookup.py` (SQL für Dokument und Geschäft), `server.py` (`build_server()` mit den Tools). Die Abhängigkeiten (Engine, Suche) kommen als Fabriken in `build_server()`, damit Tests eine Testdatenbank und den `FakeEmbedder` einsetzen können. Beschreibungen der Tools auf Englisch, wie bei Perron: Tool-Namen und Schemas sind ohnehin englisch, und die Agenten arbeiten auf Deutsch und Französisch.

| Tool | Eingabe | Ausgabe |
|---|---|---|
| `search_debates` | `query` (1–500 Zeichen), `council` (`NR`/`SR`/`V`), `date_from`, `date_to`, `parl_group`, `speaker`, `limit` (1–30, Standard 10) | `hits[]`, `coverage { first, last, partial }`, `out_of_range` |
| `get_document` | `source_key` (`transcript:<id>` oder `business:<id>`), `language` (`de`/`fr`, optional) | Dokument mit Volltext und Metadaten, `available_languages[]` |
| `get_business` | `business_number` (`^\d{2}\.\d{3,4}$`), `language` (`de`/`fr`, Standard `de`), `speeches_limit` (1–200, Standard 100) | `business` (oder `null`), `speeches[]`, `speeches_total`, `coverage` |

- `search_debates` nutzt `DetectingRetriever.run(…, detect=False)`: gesetzte Filter, Prüfung «ganz ausserhalb» und Abdeckung aus dem Katalog (Spec 003), aber keine Erkennung aus dem Suchtext. Ein Agent setzt Filter ausdrücklich; eine Erkennung im Hintergrund wäre für ihn nicht nachvollziehbar. Suchart: Standard der Konfiguration (`RETRIEVAL_MODE`), wie `parlrag search`.
- Ein Treffer ist ein Chunk (`text` = Ausschnitt). Den ganzen Text liefert `get_document`.
- `source_key` ist nur zusammen mit der Sprache eindeutig (`UniqueConstraint(source_type, source_id, language)`): Treffer nennen beides, `get_document` nimmt beides.
- `get_business`: Geschäft über `business_numbers @> ARRAY[:nummer]` (GIN-Index), bevorzugt in der gewünschten Sprache. Voten mit `DISTINCT ON (source_id)`, je Votum die gewünschte Sprache, sonst die andere; sortiert nach Datum und `sort_order`. Gibt es weder Geschäft noch Voten: Tool-Fehler mit dem abgedeckten Zeitraum.
- Fehler: `ToolError` für ungültige Schlüssel, unbekannte Dokumente und Geschäfte, `date_from` nach `date_to`, nicht erreichbare Datenbank (`SQLAlchemyError`) und Fehler beim Einbetten. Ungültige Eingaben laut Schema (Länge, Muster, Bereich) weist das SDK vor dem Aufruf ab.
- Annotationen: `readOnlyHint`, `idempotentHint`, nicht `destructiveHint`, nicht `openWorldHint` (nur eigene Daten).

## 5. Sicherheit

- Schutz vor DNS-Rebinding des SDK (`TransportSecuritySettings`): erlaubte Hosts aus `MCP_ALLOWED_HOSTS`, Standard `127.0.0.1:*,localhost:*,[::1]:*,host.docker.internal:*`. Ohne eigene Einstellung liesse das SDK nur `127.0.0.1`, `localhost` und `[::1]` zu; Weibel kommt aus seinem Container mit dem Host `host.docker.internal`. Andere Hosts erhalten 421.
- Keine erlaubten Origins: Browser sind nicht vorgesehen; eine Anfrage mit fremdem `Origin` erhält 403.
- Öffentliche Demo: `docker-compose.prod.yml` setzt `MCP_ENABLED: "false"`. Zusätzlich käme eine Anfrage über Caddy und nginx (`/api/mcp` → `app:8000/mcp`) mit dem Host der Demo an und würde abgewiesen.
- Ports bleiben nur auf `127.0.0.1` gebunden.

## 6. Konfiguration

Eigene Klasse `McpSettings` (pydantic-settings, gleiche `.env`) mit Standardwerten für alle Felder. Sie wird beim Import von `parlrag.api.main` gelesen, um zu entscheiden, ob `/mcp` eingehängt wird; `Settings` braucht dafür das Datenbank-Passwort und eignet sich nicht.

```
MCP_ENABLED=true
MCP_ALLOWED_HOSTS=127.0.0.1:*,localhost:*,[::1]:*,host.docker.internal:*
```

## 7. Port der Web-UI

`docker-compose.yml`: `web` auf `127.0.0.1:8090:8080`. Container-Port, nginx, Caddy und Produktion bleiben bei 8080. Angepasst werden CI-Smoke-Test, Tests der Konfiguration, README und `CLAUDE.md`.

## 8. Tests

- `tests/test_mcp_server.py` (Datenbank, Fixture Herbstsession mit Geschäft 25.3906, `FakeEmbedder`): In-Memory-Client des SDK (`mcp.Client(server)`); `tools/list` mit Schemas und Annotationen; Suche mit Filtern und `out_of_range`; gleiches Ergebnis wie der Retriever direkt; `get_document` mit und ohne Sprache, unbekannter und ungültiger Schlüssel; `get_business` mit Voten (eine Sprache pro Votum, Sortierung, Limit, Gesamtzahl), unbekannte Nummer, ungültiges Format; nicht erreichbare Datenbank.
- `tests/test_api_mcp.py` (ohne Datenbank): `/mcp` über HTTP mit `TestClient` (Lifespan aktiv): `initialize` und `tools/list` mit Host `127.0.0.1:8000` und `host.docker.internal:8000`; Host `evil.example` → 421; fremder `Origin` → 403; `MCP_ENABLED=false` → 404; `/health` unverändert.
- Konfiguration: Port 8090 in Compose, CI-Smoke-Test, `MCP_ENABLED` in der Produktion, Variablen in `.env.example`.
- CI-Smoke-Test: `initialize` und `tools/list` per `curl` gegen `127.0.0.1:8000/mcp`.

## 9. Risiken

| Risiko | Massnahme |
|---|---|
| SDK 2.x ist neu, APIs ändern sich | Version auf `>=2.3,<3`; Tests gegen das installierte Paket; Prüfung der Anbindung mit dem C#-SDK (Weibel, Perron) über HTTP |
| Erste Suche lädt das Embedding-Modell (mehrere Sekunden) | Wie bei `/ask`; Clients brauchen einen grosszügigen Timeout (Weibel: `WEIBEL_MCP_TIMEOUT_SECONDS`) |
| Öffentliche Erreichbarkeit über die Demo | `MCP_ENABLED=false` in der Produktion, Host-Prüfung des SDK |
| Einhängen unter `/` verdeckt eigene 404 der API | API-Routen stehen vor dem Mount; unbekannte Pfade erhalten weiterhin 404 (von der MCP-App) |

## 10. Entscheidungsprotokoll

| Datum | Entscheidung | Grund |
|---|---|---|
| 2026-12-03 | MCP im bestehenden Service `app` unter `/mcp`, eingehängt unter `/` mit `streamable_http_path="/mcp"` | Kein neuer Container; gleiche Engine und gleiches Modell; kein Redirect `/mcp` → `/mcp/` |
| 2026-12-03 | Offizielles SDK `mcp` 2.x (`MCPServer`) statt des separaten Pakets `fastmcp` | Offizielles SDK, wie das C#-SDK bei Perron und Weibel; weniger Abhängigkeiten |
| 2026-12-03 | Drei Tools ohne LLM: `search_debates`, `get_document`, `get_business` | Weibel braucht Quellen im Wortlaut für die Zitatprüfung; `/ask` liefert eine Antwort aus zweiter Hand mit eigenen Kosten |
| 2026-12-03 | `search_debates` ohne Erkennung aus dem Suchtext (`detect=False`), Filter nur ausdrücklich | Für einen Agenten nachvollziehbar; Erkennung bleibt als offene Frage |
| 2026-12-03 | Voten zu einem Geschäft über `get_business` statt eines neuen Suchfilters | Keine Änderung an Retrieval (kein Eval nötig); direkte Abfrage über den GIN-Index ist vollständig statt nach Similarity begrenzt |
| 2026-12-03 | Erlaubte Hosts inkl. `host.docker.internal`, konfigurierbar; MCP in der Produktion aus | Weibel läuft im eigenen Container; Demo bleibt unverändert |
| 2026-12-03 | Eigene `McpSettings` neben `Settings` | Wird beim Import gelesen; `Settings` verlangt das Datenbank-Passwort |
| 2026-12-03 | Web-UI lokal auf `127.0.0.1:8090` | Perron belegt `127.0.0.1:8080`; Weibel nutzt beide gleichzeitig |
| 2026-12-03 | Anbindung geprüft (Task 9.1): C#-SDK `ModelContextProtocol` 2.4.0 (wie Perron und Weibel) gegen `mcp` 2.3.0 handelt Protokoll 2026-07-28 aus; `tools/list` mit Annotationen und Ausgabeschema, strukturierte Ergebnisse und Tool-Fehler kommen an, auch aus einem .NET-Container über `host.docker.internal:8000`. Auf dem vollen Korpus: erste Suche 15.6 s (Laden von bge-m3), danach unter 1 s | Bestätigt die Risiken aus Abschnitt 9 als beherrscht; Weibel braucht keinen Sonderweg |
