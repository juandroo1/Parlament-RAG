# Tasks 005 – Daten ab 2019 und Themen einer Person

Immer nur einen Task gleichzeitig bearbeiten. Ein Task ist erst erledigt, wenn die Definition of Done in `CLAUDE.md` erfüllt ist. Der nächste Task beginnt erst, wenn der Pull Request des vorherigen gemergt ist. Die Nummerierung setzt Spec 004 fort (Phase 10); Branches heissen `task/10.x-<kurzname>`.

## Phase 10 – Daten ab 2019 und Themen

- [x] 10.0 Spec, Plan und Tasks; `CLAUDE.md` nennt Spec 005 als aktive Spec
- [ ] 10.1 Ingest der 51. Legislatur: Standard `--since 2019-12-01`, Ingest ab Wintersession 2019 lokal (Rohdaten-Cache), Debattendaten von Geschäften über beide Legislaturen zusammengeführt, Statistik (Sessionen, Voten, Geschäfte, Personen, Fraktionen pro Jahr); neue Fraktionskürzel mit Beschriftung DE/FR in Quellen und Fraktionsfilter; Tests mit einer echten Session der 51. Legislatur (AK-23.1, AK-23.4)
- [ ] 10.2 Index und Messung: inkrementelle Indexierung über Nacht, Dauer, Chunks, Grösse der Datenbank und des Index; Suchzeit und Retrieval (Smoke und Full ohne Antworten) vorher und nachher; Texte mit dem Zeitraum in Footer, «So funktioniert's» und README (AK-23.2, AK-23.3, AK-23.5)
- [ ] 10.3 Goldset v4 und Evals: q77 bis q79 überarbeitet, neue Fragen `ausserhalb` vor Dezember 2019, Teilset `legislatur-51` (mindestens 10 Fragen), Prüfung bestehender Fragen ohne Zeitangabe auf ältere Quellen; Review-Datei für Sandro; voller Antwort-Lauf auf dem erweiterten Korpus, Vergleich mit der Baseline aus 8.6 pro Frage (AK-24.1 bis AK-24.4)
- [ ] 10.4 Themen einer Person im Backend: `has_topic` und `list_topics` (`query/`), Pipeline (Themenliste ohne Suche und LLM), `POST /ask` mit `answer_type` und `topics`, CLI; Teilset `ohne-thema` (mindestens 6 Fragen, `expected_topics`) mit Eval-Metrik; Latenz gemessen (AK-25.1 bis AK-25.3, AK-25.5, AK-25.6)
- [ ] 10.5 Themen in der Web-UI: `TopicList` mit Klick auf ein Thema, Hinweis ohne Voten im Zeitraum, Deutsch und Französisch, axe, Edge-Prüfung bei 360, 768 und 1440 px, Screenshots früh zeigen (AK-25.4)
- [ ] 10.6 Abschluss und Demo: Speicher auf dem Server prüfen (Sandro mit Anleitung), Transfer der Datenbank per Dump, Demo aktualisieren, von aussen prüfen (Health, ausserhalb 2018, Frage zu 2021, Themenliste, Lighthouse), Ergebnisse und Screenshots im README, Spec 005 als umgesetzt markieren (AK-23.6)
