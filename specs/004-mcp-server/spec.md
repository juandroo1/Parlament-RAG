# Spec 004 – MCP-Server

Status: Freigegeben · Version 1.0

Baut auf [Spec 001](../001-frag-das-parlament/spec.md) und [Spec 003](../003-person-und-zeitraum/spec.md) auf. Architektur, Daten, Leitplanken und alle Akzeptanzkriterien gelten weiter. User Stories und Akzeptanzkriterien sind fortlaufend nummeriert (ab US-20), Tasks als Phase 9 (9.x).

## 1. Problem

Das Projekt Weibel (Multi-Agent-System in .NET, eigenes Repo) bereitet Termine im Bundeshaus vor. Sein Recherche-Agent braucht die Daten von Frag das Parlament: Voten und Geschäfte durchsuchen, einzelne Quellen im Wortlaut lesen, alle Voten zu einem Geschäft finden. Heute gibt es dafür nur `POST /ask`. Dieser Endpunkt ruft immer ein LLM auf und liefert eine fertige Antwort: Weibel bekäme eine Zusammenfassung aus zweiter Hand, mit eigenen Kosten, und könnte Zitate nicht gegen den Volltext prüfen.

Dazu kommt ein Portkonflikt: Die Web-UI belegt lokal `127.0.0.1:8080`, denselben Port wie der MCP-Server von Perron, den Weibel ebenfalls nutzt.

## 2. Ziel

- Frag das Parlament bietet seine Daten als MCP-Server an (Model Context Protocol, Streamable HTTP), ohne LLM-Aufruf: Suche, Dokument im Volltext, Geschäft mit seinen Voten.
- Der MCP-Server läuft im bestehenden Service `app`, ohne neuen Container und ohne neue Datenbankstruktur.
- Lokal laufen Frag das Parlament und Perron gleichzeitig.
- Die öffentliche Demo bleibt unverändert: Der MCP-Server ist dort nicht erreichbar.

## 3. Zielgruppe

Entwickler und Agenten, die die Daten lokal über MCP nutzen, an erster Stelle Weibel. Weibel erreicht den Server aus seinem eigenen Container über `host.docker.internal`.

## 4. User Stories und Akzeptanzkriterien

### US-20 MCP-Endpunkt
Als Entwickler eines Agenten will ich Frag das Parlament über MCP anbinden.

- AK-20.1: Der Service `app` bietet unter `http://127.0.0.1:8000/mcp` einen MCP-Server mit Streamable HTTP an. `tools/list` liefert genau die Tools aus US-21, mit Eingabe- und Ausgabeschema.
- AK-20.2: Alle Tools sind nur lesend und rufen kein LLM auf. Sie sind als `readOnly` und `idempotent` gekennzeichnet.
- AK-20.3: Der Server nimmt Anfragen mit dem Host `127.0.0.1`, `localhost`, `[::1]` und `host.docker.internal` (jeweils mit beliebigem Port) an. Andere Hosts werden abgewiesen (Schutz vor DNS-Rebinding). Die Liste ist konfigurierbar.
- AK-20.4: Der Server lässt sich abschalten (`MCP_ENABLED=false`); dann antwortet `/mcp` mit 404. Die bestehenden Endpunkte (`/health`, `/ask`, `/speakers`) verhalten sich mit und ohne MCP gleich.

### US-21 Tools
Als Agent will ich suchen, Quellen im Wortlaut lesen und alle Voten zu einem Geschäft finden.

- AK-21.1: `search_debates` sucht mit der Standard-Suchart des Retrievers (wie `parlrag search`) und nimmt dieselben Filter wie `POST /ask` (Rat, Zeitraum, Fraktion, Person) sowie eine Anzahl Treffer (1 bis 30, Standard 10). Person und Zeitraum werden nicht aus dem Suchtext erkannt: Es gelten nur die gesetzten Filter. Jeder Treffer nennt `source_key` und Sprache, Typ, Titel, Redner/in mit Funktion, Fraktion, Kanton, Rat, Datum, Geschäftsnummern, Abschnitt, Ausschnitt im Wortlaut, URL, Rang und Similarity.
- AK-21.2: `search_debates` gibt den abgedeckten Zeitraum der Voten zurück (wie AK-16.3). Liegt der Zeitraum der Filter ganz ausserhalb, sucht das Tool nicht und meldet `out_of_range` (wie AK-16.1).
- AK-21.3: `get_document` liefert zu einem `source_key` (`transcript:<id>` oder `business:<id>`) den vollständigen Text und die Metadaten. Ohne Angabe der Sprache kommt die deutsche Fassung, falls vorhanden, sonst die französische. Die Antwort nennt die verfügbaren Sprachen.
- AK-21.4: `get_business` liefert zu einer Geschäftsnummer (Format `NN.NNN` oder `NN.NNNN`, z. B. `25.3906`) den Geschäftstext mit Titel, Einreichungsdatum, Debattendaten, Räten und URL sowie die Voten zu diesem Geschäft (Metadaten ohne Text, nach Datum und Reihenfolge, je Votum eine Sprache, höchstens 200, mit Gesamtzahl). Dazu den abgedeckten Zeitraum.
- AK-21.5: Ungültige Eingaben (leerer Suchtext, falsches Format von `source_key` oder Geschäftsnummer, Datum `date_from` nach `date_to`) und unbekannte Schlüssel ergeben einen Tool-Fehler mit verständlicher Meldung, keinen Absturz. Ist die Datenbank nicht erreichbar, meldet das Tool das.

### US-22 Betrieb
Als Sandro will ich Frag das Parlament und Perron lokal gleichzeitig betreiben, ohne die Demo zu verändern.

- AK-22.1: Die Web-UI läuft lokal unter `127.0.0.1:8090` statt `8080`. Im Container und hinter Caddy bleibt Port 8080.
- AK-22.2: In `docker-compose.prod.yml` ist der MCP-Server abgeschaltet.
- AK-22.3: Der Smoke-Test der CI prüft, dass `/mcp` im Container antwortet und die Tools auflistet.

## 5. Datenumfang

Unverändert (Spec 001, Abschnitt 5, und der Korpus-Stand im README). Der MCP-Server liest nur die bestehenden Tabellen.

## 6. Qualitätsziele

Retrieval, Chunking und Prompts bleiben unverändert; die Eval-Werte ändern sich deshalb nicht, ein Eval-Lauf ist nicht nötig. `search_debates` liefert dieselben Treffer wie `parlrag search --no-detect` mit denselben Filtern.

## 7. Nicht-Ziele

- Kein LLM-Aufruf im MCP-Server, kein Tool für fertige Antworten (dafür bleibt `POST /ask`).
- Keine schreibenden Tools, keine Resources und keine Prompts.
- Keine Authentifizierung: Der Server ist nur lokal erreichbar.
- Kein MCP in der öffentlichen Demo.
- Keine neuen Filter in der Suche (Sprache, Geschäftsnummer): Voten zu einem Geschäft liefert `get_business`.
- Kein Transport über stdio.

## 8. Offene Fragen

- Öffentlicher MCP-Server in der Demo, mit Authentifizierung und Rate-Limit?
- Filter nach Sprache oder Geschäftsnummer in `search_debates`, falls Weibel sie braucht?
- Erkennung von Person und Zeitraum (Spec 003) als Option in `search_debates`?
