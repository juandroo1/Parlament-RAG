# Plan 005 – Daten ab 2019 und Themen einer Person

Status: Freigegeben · Version 1.0 · gehört zu [spec.md](spec.md)

## 1. Grundsatz

- Mehr Daten ohne neue Architektur: Ingest, Index, Suche und Erkennung (Spec 003) bleiben, wie sie sind. Sie werden nur über einen längeren Zeitraum gefüllt; Katalog und Hinweise «ausserhalb» passen sich von selbst an.
- Zuerst messen, dann ausliefern: Der erweiterte Korpus geht erst auf die Demo, wenn Evals, Suchzeit und Speicher geprüft sind.
- Themenliste ohne LLM: Sie ist eine Abfrage auf `documents`, kein Retrieval und kein Prompt. Sie läuft durch dieselbe Pipeline wie `ask`, damit CLI, API und Web-UI gleich antworten (Spec 001, plan.md Abschnitt 1).

## 2. Daten ab 2019

### Ingest

- `parlrag ingest --since 2019-12-02 --until 2023-12-03` lädt die 51. Legislatur (Wintersession 2019 bis Herbstsession 2023) mit dem bestehenden Ablauf: Sessionen, Traktanden, Voten, Geschäfte; Rohdaten-Cache unter `data/raw`, gedrosselte Requests, Upsert (idempotent).
- Der Standard von `--since` wird `2019-12-01` (heute `2023-12-01`, Beginn der 52. Legislatur), damit ein neuer Ingest den ganzen Korpus abdeckt.
- Geschäfte: Wie bisher kommen die Geschäfte dazu, die in diesem Zeitraum im Rat behandelt wurden. Geschäfte, die schon im Korpus sind (z. B. 2023 begonnen, 2024 abgeschlossen), bekommen die zusätzlichen Debattendaten (`debate_dates`, `debate_councils`); das Upsert führt sie zusammen. In Task 10.1 geprüft.
- Messen: Dauer, Zahl der Sessionen, Voten und Geschäfte pro Jahr und Sprache, Fraktionen, Personen (`parlrag stats`).

### Fraktionen der 51. Legislatur

Heute kommen im Korpus nur die Kürzel V, S, M-E, RL, G, GL und FRAKTIONSLOS vor. In der 51. Legislatur hiess die Mitte-Fraktion bis 2021 anders (CVP-EVP-BDP). Vorgehen in Task 10.1:

1. Nach dem Ingest alle Kürzel mit Zeitraum auflisten.
2. Jedes neue Kürzel bekommt eine eigene Beschriftung auf Deutsch und Französisch (z. B. «Mitte-Fraktion CVP-EVP-BDP (bis 2021)») und eine eigene Option im Fraktionsfilter. Kürzel werden nicht zusammengelegt: Eine Fraktion ist ein eigener Zusammenschluss mit eigenem Zeitraum, und der Filter soll genau das liefern, was in den Daten steht.
3. Unbekannte Kürzel zeigt die Oberfläche als Kürzel an (wie heute).

### Index

- `parlrag index` bettet nur Dokumente ohne Chunks ein (inkrementell, gleiche Index-Signatur). Erwartet: rund 25 000 Voten und einige tausend Geschäfte, etwa 100 000 Chunks; bei 1.7 Chunks/s auf der CPU rund 16 bis 20 Stunden, lokal über Nacht.
- Lokal wenig Arbeitsspeicher: Während der Indexierung laufen nur `db` und der Index-Container, nicht `app` und `web`.
- Messen: Dauer, Chunks, Grösse der Datenbank, Grösse des HNSW-Index, Suchzeit p50/p95 vorher und nachher (Smoke- und Full-Eval ohne Antworten).

## 3. Goldset v4 und Evals

- Baseline (AK-24.1) ist der volle Lauf aus Task 8.6 (`2026-12-03_b01a6c5_full-vector-haiku-low-detect-answers`) auf Korpus v1 (bis 4.12.2023 zurück).
- Goldset v4 (Task 10.3):
  - q77 bis q79 (2021/2022) werden beantwortbar: als Fragen zu 2019 bis 2023 mit erwarteten Quellen umgeschrieben oder ersetzt; ihre IDs bleiben stabil, die Änderung steht in den Notizen.
  - Neue Fragen `ausserhalb` vor dem 2. Dezember 2019 (z. B. 2018, Herbstsession 2019).
  - Neues Teilset `legislatur-51`: mindestens 10 beantwortbare Fragen zu 2019 bis 2023, Deutsch und Französisch, mit und ohne Person, mit Themen, zu denen auch nach 2023 debattiert wurde (damit der Zeitraum zählt).
  - AK-24.3: Für jede bestehende beantwortbare Frage ohne Zeitangabe prüft eine Volltext- und Vektorsuche im neuen Zeitraum, ob ältere Voten sie ebenfalls beantworten; Kandidaten kommen in die Review-Datei, Sandro entscheidet.
  - Die Smoke-Suite bleibt unverändert.
- Neues Teilset `ohne-thema` (Task 10.4): mindestens 6 Fragen mit Person, ohne Thema, mit und ohne Zeitraum, Deutsch und Französisch, eine mit einer Person ohne Voten im Zeitraum. Neues Feld `expected_topics` (Geschäftsnummern, die in der Liste stehen müssen). Diese Fragen laufen nicht durch das Retrieval; die Antwort-Evals prüfen: Themenliste ja/nein, kein LLM-Aufruf, erwartete Geschäfte enthalten.
- Läufe: Retrieval `full` nach dem Index, Antworten `full` mit Haiku `low` über das Claude-Abo nach Goldset v4, verglichen mit der Baseline pro Frage (AK-24.1).

## 4. Fragen ohne Thema

Neues Modul `query/topic.py`:

- `has_topic(question, detection) -> bool`: Aus der Frage werden die erkannte Person (Namen und Funktion), die erkannte Zeitangabe, Fragewörter, Verben des Sagens und Funktionswörter (bestehende Listen aus `retrieval/fulltext.py` und `query/person.py`) entfernt. Bleibt kein inhaltliches Wort von mindestens drei Buchstaben, hat die Frage kein Thema. Beispiele: «Was sagte Tamara Funiciello 2025?», «Was hat Bundesrat Rösti in der Herbstsession 2025 gesagt?», «Qu’a dit Céline Amaudruz en 2024 ?» sind ohne Thema; «Was sagte Funiciello 2025 zum Stalking?» hat ein Thema.
- Ohne Person (weder erkannt noch gesetzt) gibt es keine Themenliste, auch wenn die Frage kein Thema hat (Nicht-Ziel).
- Ist der Name mehrdeutig, gilt die Auswahl aus Spec 003 (AK-17.3); nach der Auswahl folgt die Themenliste.

## 5. Themenliste

- `query/topics.py`, `list_topics(connection, speaker, filters) -> TopicList`: Voten der Person (`source_type = 'transcript'`, `speaker_name`, Zeitraum und Rat aus den angewandten Filtern), gruppiert nach der ersten Geschäftsnummer des Traktandums (`business_numbers[1]`; heute hat jedes Votum mindestens eine). Pro Thema: Geschäftsnummer, Titel, Räte, erstes und letztes Datum, Zahl der Voten, URL des neuesten Votums. Sortiert nach Zahl der Voten, dann nach dem neuesten Datum (Sandro); höchstens 15, dazu die Gesamtzahl der Themen und Voten.
- Titel in der Sprache der Frage: aus dem Geschäftstext in dieser Sprache (`source_type = 'business'`), sonst aus dem Votum. Titel von Traktanden mit mehreren Geschäften (z. B. Postulate in einer Gruppe) werden auf das erste Geschäft gekürzt.
- Keine Voten im Zeitraum (AK-25.6): leere Liste plus erstes und letztes Datum aller Voten der Person im Korpus.
- Messen: Latenz p95 der Abfrage für häufige Rednerinnen und Redner (Ziel unter 500 ms); bei Bedarf ein Index auf `(speaker_name, date)`, der als Migration dazukommt.

## 6. Pipeline, API und CLI

- `AskPipeline.ask`: nach dem Auflösen der Filter (Spec 003) und vor der Suche: Person gesetzt oder erkannt, Zeitraum nicht ausserhalb, Frage ohne Thema → Themenliste statt Suche und LLM. `AskResult` trägt `topics`.
- Antworttext für alte Clients: ein Satz in der Sprache der Frage und die Themen als Liste in Textform («Tamara Funiciello sprach 2025 zu 12 Themen. Die häufigsten: …»). `insufficient_context` bleibt `false`, `sources` leer, `usage` ohne Modell.
- `POST /ask` neu: `answer_type` (`answer` oder `topics`) und `topics` (`{business_number, title, councils, first_date, last_date, votes, url}`, dazu `total_topics`, `total_votes`, `speaker_span` für AK-25.6). Alle neuen Felder optional bzw. mit Standard, alte Clients bleiben gültig.
- CLI `parlrag ask`: Liste als Tabelle, `--json` mit denselben Feldern.

## 7. Web-UI

- Neue Komponente `TopicList`, im Stil von Variante A (Quellenkarten): Einleitung «Tamara Funiciello sprach 2025 zu diesen Themen:», Liste mit Titel, Geschäftsnummer, Rat, Zeitraum und Zahl der Voten; jedes Thema ist ein Knopf.
- Klick fragt «Was sagte <Name> zu <Titel>?» mit `speaker` und dem Zeitraum als gesetzten Filtern (wie «Person wählen» in Spec 003).
- Keine Voten im Zeitraum: Hinweis mit dem Zeitraum der Voten der Person.
- Texte in `de.ts` und `fr.ts`; axe-Tests; Edge-Prüfung bei 360, 768 und 1440 px; Screenshots früh zeigen.
- Texte mit dem Zeitraum (AK-23.5): Footer und «So funktioniert's» nennen neu Dezember 2019; das Download-Datum kommt nach dem Ingest dazu.

## 8. Demo und Betrieb

- Vor dem Transfer prüft Sandro auf dem Server `df -h` und `free -h` (Anleitung im Task). Erwartet: Datenbank rund 3.5 GB statt 1.7 GB, Dump komprimiert deutlich kleiner.
- Transfer wie in Task 6.3b mit `scripts/db_transfer.sh` (Dump lokal, Kopie, Restore auf dem Server); die Demo ist während des Restores kurz nicht verfügbar.
- Danach von aussen prüfen: Health, Hinweis «ausserhalb» für 2018, Frage zu 2021, Themenliste, Lighthouse.

## 9. Tests

- Ingest: Fixture einer Session der 51. Legislatur (echte OData-Antwort), Mapping neuer Fraktionskürzel, Zusammenführen der Debattendaten eines Geschäfts über beide Legislaturen.
- `has_topic`: Tabelle mit Beispielsätzen DE/FR (mit und ohne Thema, mit Funktion, mit Zeitangaben, mit Füllwörtern).
- `list_topics`: DB-Tests (Gruppierung, Sortierung, Begrenzung, Zeitraum, Titel je Sprache, keine Voten).
- Pipeline: Themenliste ohne Suche und ohne LLM (Aufrufe gezählt); mit Thema wie bisher; mehrdeutiger Name; ausserhalb hat Vorrang.
- API und CLI: neue Felder, alte Anfragen.
- Web: `TopicList`, Klick stellt die Frage mit Filtern, Hinweis ohne Voten, axe.
- Goldset: Schema mit `expected_topics`, Zusammensetzung v4.

## 10. Risiken

| Risiko | Gegenmassnahme |
|---|---|
| Indexierung dauert sehr lange oder bricht ab (wenig Arbeitsspeicher) | über Nacht, nur `db` und Index-Container; der Index ist inkrementell und setzt nach einem Abbruch fort |
| Mehr Daten verwässern die Treffer (ältere Voten zu denselben Themen) | Evals pro Teilset und pro Frage; Erkennung des Zeitraums hilft bei Fragen mit Jahr |
| Recall sinkt scheinbar, weil ältere Voten ebenfalls passen | AK-24.3: erwartete Quellen prüfen und ergänzen |
| Server zu klein | `df -h` und `free -h` vor dem Transfer; sonst grössere Disk bei netcup |
| Fraktionskürzel verwirren | eigene Beschriftung je Kürzel mit Zeitraum |
| «Ohne Thema» falsch erkannt | Regeln mit vielen Beispielsätzen; bei Zweifel normale Suche (eine Frage mit Thema wird nie zur Themenliste, wenn ein Inhaltswort bleibt) |
| OData-Dienst belastet | Rohdaten-Cache, Drosselung, Ingest pro Session |

## 11. Entscheidungsprotokoll

| Datum | Entscheid | Begründung |
|---|---|---|
| 2026-12-03 | Spec 005 als eigener Ordner; User Stories ab US-23, Tasks als Phase 10 (10.x). | Fortlaufende Nummern wie in Spec 003 und 004. |
| 2026-12-03 | Themenliste sortiert nach Zahl der Voten, dann nach dem neuesten Datum; höchstens 15 Themen. | Sandro. |
| 2026-12-03 | Erweiterter Korpus mit lokaler Indexierung über Nacht und Transfer per Dump wie in Task 6.3b; Datenbank etwa doppelt so gross. | Sandro; bewährter Weg, keine Indexierung auf dem Server. |
| 2026-12-03 | Themen gruppiert nach der ersten Geschäftsnummer des Traktandums, Titel aus dem Geschäftstext in der Sprache der Frage. | Jedes Votum hat mindestens eine Geschäftsnummer; dasselbe Geschäft wird über mehrere Sessionen zusammengefasst. |
| 2026-12-03 | Fraktionskürzel der 51. Legislatur bleiben eigene Werte mit eigener Beschriftung, keine Zusammenlegung. | Filter und Quellen geben wieder, was in den Daten steht. |
| 2026-12-03 | Task 10.1, **Ingest der 51. Legislatur** (`--since 2019-12-01 --until 2023-12-03`, im Container): 22 Sessionen (16 ordentliche und Sondersessionen sowie die ausserordentlichen Sessionen, u. a. BernExpo 2020 und Credit Suisse 2023), 1'440 OData-Requests ohne Cache, 28 Minuten. 58'508 Dokumente geschrieben (54'892 neu, 3'616 geändert: Geschäfte, deren Debattendaten mit dem Bestand zusammengeführt wurden; ihre Chunks werden in Task 10.2 neu eingebettet). Korpus danach: 97'407 Dokumente, davon 58'857 Voten (2019: 1'394, 2020: 8'337, 2021: 8'085, 2022: 7'809, 2023: 8'253, 2024: 8'943, 2025: 8'764, 2026: 7'272; rund 72 % Deutsch) und 19'275 Geschäfte je Sprache; 356 Personen mit Voten (78 nur vor Dezember 2023); Datenbank 1.8 GB vor dem Index; 55'480 Dokumente ohne Chunks. **Abweichung von Abschnitt 2 (Fraktionen):** Der OData-Dienst liefert für alle Voten die heutigen Kürzel; die Mitte-Fraktion heisst 2019 bis 2021 in den Rohdaten «Die Mitte-Fraktion. CVP-EVP-BDP.», trägt aber dasselbe Kürzel M-E wie heute. Es ist dieselbe Fraktion (2021 umbenannt), kein eigener Zusammenschluss. Deshalb kein neues Kürzel und keine neue Filteroption; die Beschriftung von M-E nennt den früheren Namen («Mitte-Fraktion (bis 2021: CVP-EVP-BDP)»). AK-23.4 ist damit erfüllt: Quellen sind richtig beschriftet, die Fraktion lässt sich über den ganzen Zeitraum filtern. Test mit einer echten Antwort der Wintersession 2019 (`tests/fixtures/odata/transcript_subject47832_de.json`, eine Anfrage an den Dienst). | AK-23.1, AK-23.4. |
| 2026-12-04 | Task 10.2, **Index der 51. Legislatur** (`parlrag index`, losgelöst im Container): 55'480 Dokumente ohne Chunks (54'892 neue, dazu geänderte Geschäfte aus 10.1), 143'222 neue Chunks. Bestehende Chunks unveränderter Dokumente wurden nicht neu eingebettet (AK-23.2). Zwei Etappen, weil der Laptop nachts in den Ruhezustand ging: 10.4 Stunden für 62'162 Chunks, nach Postgres-Recovery fortgesetzt, 14.6 Stunden für 81'060 Chunks; zusammen rund 25 Stunden, 1.6 Chunks/s. Danach 97'407 Dokumente, 243'470 Chunks (Mittel 265 Tokens), 0 Dokumente ohne Chunks; Datenbank 4'020 MB (vorher 1.8 GB), Tabelle `chunks` 3'777 MB, davon HNSW-Index 1'902 MB. **Suchzeit:** Der erste Smoke-Lauf direkt nach dem Index lag bei p95 862 ms (kalter Cache, der HNSW-Index war noch nicht im Speicher); wiederholt p50 116 ms, p95 254 ms (vorher 176 / 287 ms); committet ist der warme Lauf. Full ohne Antworten: p50 152 ms, p95 534 ms (letzter Full-Lauf ohne Antworten 345 / 734 ms, Lauf aus 8.6 mit Antworten 287 / 701 ms). Ziel höchstens 1.5-mal erfüllt. **Retrieval** (Goldset v3, mit Erkennung): Smoke unverändert (Recall@10 0.808, MRR@10 0.556). Full Recall@10 0.813, MRR@10 0.707 (8.6: 0.840 / 0.728). Schlechter sind fünf Fragen ohne Zeitangabe (q08, q38, q39, q56, q57): Ältere Debatten zum selben Geschäft oder Thema rücken vor, etwa die Swisscoy-Verlängerung 2020 (q38), die Motion Mazzone zur Lex Koller 2020/21 (q08), Zwangsarbeit in der Fragestunde 2021 (q56) und Rösti zum Wolf 2023 (q57). Das ist der in AK-24.3 erwartete Effekt; die Prüfung und Anpassung der erwarteten Quellen folgt in Task 10.3. **AK-23.3 ohne Codeänderung:** Abdeckung 2019-12-02 bis 2026-10-02, 37 Sessionen, 356 Personen; «Was sagte Bundesrat Maurer 2021 zur Covid-Kreditlinie?» erkennt Maurer Ueli und 2021, nicht mehr ausserhalb; Sommaruga 2022 (FR) und Berset Frühjahrssession 2020 (2.–12.3.2020) ebenso; 2018 bleibt ausserhalb. **AK-23.5:** Footer (Sessionen vom 2. Dezember 2019, Download zusätzlich am 3. Dezember 2026), «So funktioniert's» und README nachgeführt; API- und MCP-Beschreibungen nennen keinen Zeitraum. Dump-Grösse und Speicher auf dem Server folgen in Task 10.6. | AK-23.2, AK-23.3, AK-23.5. |
| 2026-12-05 | Task 10.3, **Goldset v4 und Evals**: 94 Fragen. q77 bis q79 umgeschrieben zu beantwortbaren Fragen zu 2021 und 2022 (IDs bleiben, alte Fassung in der Notiz); q81 bis q83 `ausserhalb` vor Dezember 2019; q84 bis q94 neu, Teilset `legislatur-51` mit 14 Fragen (9 mit Person, 5 ohne, 5 Französisch). AK-24.3: Bei 30 Fragen ohne Zeitangabe lagen ältere Voten unter den ersten 10; nur bei q46 und q56 beantworten sie die Frage ebenso und sind als Quellen ergänzt, bei q08, q38, q39 und q57 betreffen sie ein anderes Geschäft oder den anderen Rat. **Abweichungen von der Review-Datei**, beim Umsetzen entdeckt und mit Sandro entschieden: q31 «Maurer zur STAF» war unbeantwortbar, weil Maurer nicht im Korpus war; im erweiterten Korpus erwähnt er die STAF im Nationalrat dreimal nebenbei, die Frage ist deshalb beantwortbar (wörtlich gleich). q32 zur Sommerzeit bleibt unbeantwortbar und in der Smoke-Suite (AK-24.4), obwohl der Korpus jetzt die Antwort des Bundesrates aus der Fragestunde 2021 enthält; die Notiz nennt das Votum. Die übrigen unbeantwortbaren Fragen wurden auf denselben Effekt geprüft (Volltext in den neuen Daten), ohne Befund. **Testkatalog** `tests/fixtures/catalog.json` neu aus der Datenbank exportiert (356 Personen, 37 Sessionen ab 2. Dezember 2019); Beispiele «ausserhalb» in den Tests auf 2018 verschoben, «Maurer» durch «Leuthard» ersetzt, weil Maurer jetzt im Katalog ist. Neue Regel im Goldset: `legislatur-51` nur für beantwortbare Fragen. **Läufe:** Smoke unverändert (Recall@10 0.808, `2026-12-05_4039e5a_smoke-vector`). Full mit Antworten (`2026-12-05_740f144_full-vector-haiku-low-detect-answers`, Haiku `low` über das Abo, Judge Sonnet `medium`, 0 Fehler): Recall@10 0.823, `legislatur-51` 0.929 (Ziel ≥ 0.80, nur q92 auf Rang 12), bisherige 66 Fragen 0.813 / MRR 0.710 gegenüber 0.840 / 0.728 (Abweichungen nur q08, q38, q57, erklärt), Zitiergenauigkeit 0.966, Faithfulness 0.974, falsche Ablehnungen 0.026 (q31: Suche findet die Nebenbemerkungen nicht; q88: Ähnlichkeit 0.544 knapp unter 0.55), ausserhalb 6 von 6 ohne LLM, Neutralität 5 von 5, Suche p95 190 ms. Ablehnungsquote 0.85 (11 von 13) unter dem Ziel 0.90 aus Spec 001: q63 wie in 8.6, neu q32, das korrekt mit «nicht vorgeschlagen» und der Quelle von 2021 beantwortet wird; ohne q32 0.92. | AK-24.1 bis AK-24.4; Review-Datei von Sandro am 2026-12-05 freigegeben. |
| 2026-12-05 | Task 10.4, **Themen einer Person im Backend**. `query/topic.py` (`has_topic`, `content_words`): entfernt erkannte Person (neu `Detection.person_spans`) und Zeitangabe, Zahlen, Funktions-, Frage- und Füllwörter, Rat und Gremium, «Thema/Themen/sujets», Verben des Sagens (Liste aus Spec 003 plus «sprach», «parlé», «intervenu»); Wörter mit Bindestrich zählen nur, wenn ein Teil Inhalt ist («est-elle», «a-t-il»). `query/topics.py` (`list_topics`): eine Abfrage mit Gruppierung nach `business_numbers[1]`, Titel aus dem Geschäftstext der Sprache der Frage (sonst des anderen, sonst aus dem Votum ohne Nummer; 187 Geschäftsnummern ohne Geschäftstext), Fraktionsfilter wird wie Rat und Zeitraum angewandt. Pipeline: `DetectingRetriever.resolve` getrennt von `run`, `Resolution.detection`; Reihenfolge ausserhalb → mehrdeutiger Name → Themenliste → Suche. API: `answer_type`, `topics`, `total_topics`, `total_votes`, `speaker_span` als Felder auf oberster Ebene, alle mit Standardwert. Namen in Texten als «Vorname Nachname» (letztes Wort = Vorname, wie in der Erkennung). Evals: `expected_topics`, Tag `ohne-thema` (beantwortbar, ohne Quellen, nicht im Retrieval, kein Judge, nicht bei den falschen Ablehnungen), Metriken `topic_list_rate` und `topic_recall`; q95 bis q101 mit je den drei häufigsten Geschäften aus der Datenbank. **Gemessen:** 7 von 7 als Themenliste ohne LLM, erwartete Geschäfte 100 %; Latenz der Abfrage für die 20 Personen mit den meisten Voten p95 202 ms ohne Zeitraum, 44 ms mit Jahr, deshalb kein zusätzlicher Index; Smoke-Retrieval unverändert (Recall@10 0.808). Kein voller Antwort-Lauf, weil Retrieval und Prompts gleich bleiben; stattdessen prüft ein Test, dass keine der 94 bisherigen Goldset-Fragen als «ohne Thema» gilt. Rat aus der Frage zu erkennen und Themenlisten ohne API-Key stehen unter «Offene Fragen». | AK-25.1 bis AK-25.3, AK-25.5, AK-25.6; Plan von Sandro am 2026-12-05 bestätigt. |
| 2026-12-05 | Task 10.5, **Themen in der Web-UI**. Komponente `TopicList` im Stil der Quellenkarten: Titel «Themen» mit Badge «Aus der Datenbank, ohne KI», Einleitung aus Person und Zeitraum der angewandten Filter (Texte in der Sprache der Oberfläche, nicht der Antworttext der API), Zeile mit Zahl der Themen und Voten («15 von 58 Themen …, die häufigsten zuerst»); jedes Thema ein Knopf (Titel, Geschäftsnummer, Rat, Datum, Voten) und daneben der Link «Neuestes Votum auf parlament.ch» (ein Link im Knopf wäre ungültiges HTML). Klick fragt «Was sagte <Vorname Nachname> zu «<Titel>»?» bzw. «Qu’a dit … sur « … » ?» in der Sprache der Oberfläche, mit allen angewandten Filtern als gesetzte Filter und `detect: false`, weil Jahreszahlen im Titel («Voranschlag 2026», «Finanzplan 2027-2029») sonst als Zeitraum erkannt würden. **Ergänzt nach den Screenshots (Sandro):** «Zurück zu den Themen» (ohne neue Anfrage) und «Gefragt: … (Voten von …, 2025)», weil das Fragefeld die ursprüngliche Frage zeigt und gesetzte Filter nicht in «Gesucht in» erscheinen; eine neue Frage verwirft den Weg zurück. Keine Voten im Zeitraum: gelber Hinweis wie «ausserhalb» mit dem Zeitraum aus `speaker_span`. Nebenbei: französisch «d’» vor Namen mit Vokal («Interventions d’Amaudruz Céline», auch im Antworttext des Backends). Geprüft mit Edge (playwright-core, Antworten der lokalen API, nach dem Klick eine echte Antwort von Haiku über das Abo) bei 360, 768 und 1440 px, hell und dunkel, DE und FR: kein horizontales Scrollen; Tastatur in Vitest; axe ohne Verstösse für Liste, Frage zu einem Thema und Hinweis ohne Voten, je DE und FR. Grösse: JavaScript gzip 84.6 kB (+1.4 kB), CSS 8.5 kB, zusammen 93.1 kB (+21 % gegenüber dem Stand vor Spec 002, weiches Ziel). Länge der Karten auf dem Handy mit dem Link: Sandro prüft im PR. | AK-25.4, AK-25.6; Plan von Sandro am 2026-12-05 bestätigt, «Zurück» und «Gefragt» nach den ersten Screenshots. |
| 2026-12-05 | Task 10.6, **Demo mit dem erweiterten Korpus**. Server vorher geprüft (Sandro): 120 GB frei, 5,9 GB RAM verfügbar, Swap 4 GB kaum genutzt. Dump lokal 1,4 GB (2 min 42 s), Prüfsumme auf dem Server verglichen, `git pull`, `app`, `web` und `caddy` gestoppt, `FORCE=1 scripts/db_transfer.sh restore`, Neustart: 97'407 Dokumente, 243'470 Chunks, 4'034 MB; danach 5,9 GB RAM verfügbar. Von aussen geprüft: Health, «ausserhalb» für 2018 ohne LLM, Themenlisten DE und FR ohne LLM (0,1 bis 0,5 s), Berset 2025 ohne Voten mit Zeitraum, Frage zu März 2021 mit Haiku (5 Quellen zu 21.016, 0.0015 USD, 18,6 s, davon vermutlich rund 12 s für das erstmalige Laden des Embedding-Modells in der API), Lighthouse mobil hell und dunkel 100/100/100/100 (ein Lauf Performance 99). Suche auf dem Server: rund 0,7 s nach dem Aufwärmen, die ersten Anfragen nach dem Neustart bis 2,7 s, bis der HNSW-Index (1,9 GB) im Cache liegt; gemessen mit Fragen unter der Schwelle (ohne LLM), bis das Limit von 10 Fragen pro Stunde griff. Korrektur in `docs/deployment.md`: `parlrag search` per `exec` wärmt die API nicht vor (eigener Prozess). Screenshot auf dem Handy im README zeigt jetzt die Themenliste aus der Demo statt des veralteten Hinweises «ausserhalb» für 2022. Spec 005 als umgesetzt markiert. | AK-23.6; Plan von Sandro am 2026-12-05 bestätigt (Server-Schritte durch Sandro, eine Frage mit LLM-Aufruf). |
