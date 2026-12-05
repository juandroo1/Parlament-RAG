# Spec 005 – Daten ab 2019 und Themen einer Person

Status: Freigegeben · Version 1.0

Baut auf [Spec 001](../001-frag-das-parlament/spec.md), [Spec 003](../003-person-und-zeitraum/spec.md) und [Spec 004](../004-mcp-server/spec.md) auf. Architektur, Leitplanken und alle Akzeptanzkriterien gelten weiter. User Stories und Akzeptanzkriterien sind fortlaufend nummeriert (ab US-23), Tasks als Phase 10 (10.x).

## 1. Problem

1. **Der Datenbestand ist kurz.** Die Voten beginnen am 4. Dezember 2023, mit der 52. Legislatur. Wer nach der Pandemie, der Energiekrise 2022 oder den Debatten zum Krieg in der Ukraine fragt, bekommt nur den Hinweis «ausserhalb des Datenbestands». Personen, die bis 2023 im Rat oder im Bundesrat waren, kennt das System nicht (z. B. Ueli Maurer, Simonetta Sommaruga) oder nur mit wenigen Voten (Alain Berset: 15 Voten aus der Wintersession 2023).
2. **Fragen ohne Thema laufen ins Leere.** «Was sagte Tamara Funiciello 2025?» nennt eine Person und einen Zeitraum, aber kein Thema. Die Suche findet dann zufällige Voten, die Similarity ist tief, und die Antwort lautet meist «keine ausreichende Grundlage». Dabei wäre die nützliche Antwort einfach: wozu die Person in diesem Zeitraum gesprochen hat.

## 2. Ziel

- Der Korpus umfasst auch die 51. Legislatur: Voten ab der Wintersession 2019 (2. Dezember 2019) und die Geschäfte, die in dieser Zeit behandelt wurden.
- Die Qualität wird auf dem erweiterten Korpus neu gemessen: nicht schlechter auf den bisherigen Fragen, gut auf neuen Fragen zu 2019 bis 2023.
- Nennt eine Frage eine Person (mit oder ohne Zeitraum), aber kein Thema, listet das System die Themen auf, zu denen die Person gesprochen hat, ohne LLM-Aufruf. Ein Klick auf ein Thema stellt die passende Frage.

## 3. Zielgruppe

Wie Spec 002 und 003: interessierte Bürgerinnen und Bürger. Typische neue Fragen: «Was sagte Bundesrat Berset im März 2020 zum Lockdown?», «Qu’a dit Simonetta Sommaruga sur la pénurie d’électricité en 2022 ?», «Was sagte Damian Müller 2021?».

## 4. User Stories und Akzeptanzkriterien

### US-23 Daten ab 2019
Als Nutzerin will ich auch Debatten der Jahre 2019 bis 2023 durchsuchen.

- AK-23.1: Der Korpus enthält die Voten (Amtliches Bulletin) ab der Wintersession 2019 bis zum bisherigen Stichtag (2. Oktober 2026) sowie die Geschäfte aus Curia Vista, die in diesem Zeitraum im Rat behandelt wurden, auf Deutsch und Französisch. Der Ingest bleibt idempotent und schont den OData-Dienst (Rohdaten-Cache, gedrosselte Requests).
- AK-23.2: Der Index wird inkrementell ergänzt; bestehende Chunks werden nicht neu eingebettet. Dauer, Zahl der Dokumente und Chunks sowie die Grösse der Datenbank werden gemessen und im README genannt.
- AK-23.3: Abgedeckter Zeitraum, Sessionen und Personen (Spec 003) passen sich ohne Codeänderung an: Fragen zu 2020 bis 2023 werden nicht mehr als «ausserhalb» behandelt, Personen der 51. Legislatur werden erkannt.
- AK-23.4: Fraktionen der 51. Legislatur, die es heute nicht mehr gibt (z. B. die Mitte-Fraktion CVP-EVP-BDP vor der Fusion), werden in Quellen richtig beschriftet und lassen sich filtern. Die genaue Zuordnung der Kürzel legt der Plan fest.
- AK-23.5: Texte mit dem Zeitraum werden nachgeführt: Footer (Stand und Download-Datum), «So funktioniert's», README, Hinweise in der API-Dokumentation.
- AK-23.6: Die öffentliche Demo bekommt den erweiterten Korpus. Suchzeit und Speicher auf dem Server werden vorher geprüft (Datenbank etwa doppelt so gross).

### US-24 Qualität auf dem erweiterten Korpus
Als Entwickler will ich wissen, ob mehr Daten die Antworten verbessern oder verwässern.

- AK-24.1: Vor der Erweiterung wird der letzte Stand als Baseline festgehalten (Goldset v3, Lauf aus Task 8.6).
- AK-24.2: Goldset v4: Fragen, die durch die neuen Daten beantwortbar werden (q77 bis q79 liegen heute «ausserhalb»), werden überarbeitet; neue Fragen «ausserhalb» liegen vor Dezember 2019. Dazu kommt ein Teilset `legislatur-51` mit mindestens 10 beantwortbaren Fragen zu 2019 bis 2023 (Deutsch und Französisch, mit und ohne Person). Claude schlägt die Fragen aus dem Korpus vor, Sandro prüft jede.
- AK-24.3: Für bestehende Fragen ohne Zeitangabe wird geprüft, ob ältere Voten sie ebenfalls beantworten; erwartete Quellen werden wo nötig ergänzt, damit Recall nicht künstlich sinkt.
- AK-24.4: Die Smoke-Suite bleibt unverändert (Vergleichbarkeit).

### US-25 Themen einer Person
Als Nutzerin will ich bei «Was sagte X 2025?» sehen, wozu X gesprochen hat, statt eine Ablehnung zu bekommen.

- AK-25.1: Nennt eine Frage eine Person (erkannt oder als Filter gesetzt), aber kein Thema, antwortet das System mit einer Liste der Themen, zu denen die Person im Zeitraum (falls genannt) gesprochen hat: Titel des Geschäfts oder Traktandums in der Sprache der Frage, Geschäftsnummer, Rat, Datum (bzw. erstes und letztes Datum) und Zahl der Voten; sortiert nach der Zahl der Voten, dann nach dem neuesten Datum; höchstens 15 Themen, dazu die Gesamtzahl.
- AK-25.2: Die Liste entsteht direkt aus der Datenbank, ohne Suche nach Ähnlichkeit und ohne LLM-Aufruf. Liegt der Zeitraum ausserhalb, gilt weiterhin der Hinweis aus AK-16.1.
- AK-25.3: Ob eine Frage ein Thema hat, wird ohne LLM bestimmt (Regeln wie in Spec 003). Fragen mit Thema («Was sagte Funiciello 2025 zum Stalking?») laufen wie bisher. Die Regel wird mit Beispielsätzen auf Deutsch und Französisch getestet.
- AK-25.4: In der Web-UI erscheint die Liste statt einer Antwort, mit kurzer Einleitung («Tamara Funiciello sprach 2025 zu diesen Themen:»). Ein Klick auf ein Thema stellt die Frage «Was sagte <Person> zu <Thema>?» mit Person und Zeitraum als gesetzten Filtern. Bei einem mehrdeutigen Namen gilt weiterhin die Auswahl aus AK-17.3. Deutsch und Französisch, per Tastatur bedienbar, axe ohne Verstösse.
- AK-25.5: Die API liefert die Themen strukturiert (`POST /ask`), sodass andere Clients sie nutzen können; alte Clients bleiben gültig. Die CLI (`parlrag ask`) zeigt die Liste ebenfalls.
- AK-25.6: Hat die Person im Zeitraum nicht gesprochen, sagt das System das klar und nennt, falls vorhanden, den Zeitraum ihrer Voten im Korpus.

## 5. Datenumfang

- Voten des Amtlichen Bulletins von Nationalrat, Ständerat und Vereinigter Bundesversammlung ab der Wintersession 2019 (51. und 52. Legislatur) bis zum Stichtag 2. Oktober 2026.
- Geschäfte aus Curia Vista, sofern sie in diesem Zeitraum im Rat behandelt wurden.
- Deutsch und Französisch.
- Der eingefrorene Korpus für Evals erhält einen neuen Stand (Korpus v2); Läufe vor und nach der Erweiterung werden nicht direkt verglichen, sondern über die Baseline aus AK-24.1 und Goldset v4.

## 6. Qualitätsziele

| Metrik | Beschreibung | Ziel |
|---|---|---|
| Recall@10, MRR@10 | bisherige beantwortbare Fragen (Goldset v4 ohne `legislatur-51`) | nicht schlechter als Task 8.6 (0.840 / 0.728), Abweichungen pro Frage erklärt |
| Recall@10 `legislatur-51` | neue Fragen zu 2019 bis 2023 | ≥ 0.80 |
| Falsche Ablehnungen | beantwortbare Fragen | ≤ 0.05 |
| `ausserhalb` | Fragen vor Dezember 2019 oder nach dem Stichtag | 100 % ohne LLM-Aufruf |
| Themenliste | Fragen ohne Thema mit Person (neues Teilset, mindestens 6) | 100 % als Themenliste, ohne LLM-Aufruf |
| Erkennung «ohne Thema» | Beispielsätze in Unit-Tests | alle korrekt |
| Suchzeit | p95 der Suche auf dem erweiterten Korpus | höchstens 1.5-mal der heutige Wert |
| Themenliste Latenz | p95 der Datenbankabfrage | unter 500 ms |
| Kosten | zusätzliche Kosten pro Frage | keine; Themenlisten sparen den LLM-Aufruf |

## 7. Nicht-Ziele

- Keine Daten vor der 51. Legislatur (vor Dezember 2019).
- Keine neuen Sessionen nach dem Stichtag; der Korpus bleibt bis 2. Oktober 2026 eingefroren.
- Keine Zusammenfassung der Themen durch ein LLM; die Liste kommt direkt aus der Datenbank.
- Keine Themenliste für Fragen ohne Person («Was wurde 2025 gesagt?»); dafür gibt es weiterhin die Suche.
- Keine Statistik oder Rangliste, wer wie oft gesprochen hat.
- Keine neue Embedding-Variante und kein Neuaufbau des bestehenden Index.

## 8. Offene Fragen

- Themenliste auch im MCP-Server (Spec 004) als eigenes Tool, z. B. für Weibel?
- Themen nur mit Zeitraum, ohne Person («Worüber wurde in der Herbstsession 2025 debattiert?»)?
- Lohnt sich ein Reranker oder ein anderes Embedding-Modell, wenn der Korpus doppelt so gross ist?
- Noch ältere Legislaturen (50. ab 2015)?
- Rat aus der Frage erkennen («Zu welchen Themen sprach Damian Müller im Ständerat?»)? Heute fällt «im Ständerat» bei der Themenliste nur als Füllwort weg; die Liste umfasst beide Räte, ausser der Rat ist als Filter gesetzt (Task 10.4).
- Themenliste ohne API-Key: Die Pipeline prüft den Key beim Start, auch wenn eine Themenliste kein LLM braucht (lokal im Container ohne Key nicht nutzbar; die Demo hat einen Key).
