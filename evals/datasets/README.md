# Goldset

`golden.jsonl` enthält die Fragen, an denen die Evals Retrieval und Antworten messen (plan.md, Abschnitt 9). Stand: **Goldset v4** mit 101 Fragen (94 plus 7 ohne Thema aus Task 10.4): v1 mit 33 Fragen aus Task 3.1, ausgebaut in Task 4.5b auf 65 Fragen (v2, Endstand MVP, Spec 001, Abschnitt 6), ergänzt in Task 8.1 um 15 Fragen mit Person oder Zeitraum (v3, Spec 003, AK-19.1) und in Task 10.3 um 14 Fragen zum Korpus ab Dezember 2019 (v4, Spec 005, AK-24.2).

## Schema

Eine Zeile pro Frage, geprüft durch `parlrag.evals.GoldenItem`:

```json
{"id": "q05", "question": "…", "language": "de", "filters": {"council": "SR"},
 "expected_source_ids": ["transcript:422818", "business:20260054"],
 "answerable": true, "tags": ["filter", "teilkorpus", "smoke"], "notes": "…"}
```

| Feld | Bedeutung |
|---|---|
| `id` | `q01` bis `q101`, stabil; neue Fragen bekommen neue Nummern (v1: `q01` bis `q33`, v2: bis `q65`, v3: bis `q80`, v4: bis `q94`, Fragen ohne Thema aus Task 10.4: bis `q101`) |
| `language` | Sprache der Frage, `de` oder `fr` |
| `filters` | optional, wie in `parlrag search` bzw. `POST /ask`: `council`, `date_from`, `date_to`, `parl_group`, `speaker` |
| `expected_source_ids` | erwartete Dokumente als `<source_type>:<source_id>`, also ein Votum (`transcript:<ID>`) oder ein Geschäftstext (`business:<ID>`), nie Chunks. Bei Geschäften gilt die ID für beide Sprachen |
| `answerable` | `false` nur bei unbeantwortbaren Fragen; dann ohne Quellen |
| `expected_topics` | nur bei `ohne-thema`: Geschäftsnummern (z. B. `25.041`), die in der Themenliste stehen müssen; leer, wenn die Person im Zeitraum nicht gesprochen hat. Fragen ohne Thema haben keine `expected_source_ids` |
| `notes` | kurze Begründung, warum genau diese Quellen |

## Tags

| Tag | Bedeutung | Anzahl |
|---|---|---|
| `fr` | Frage auf Französisch | 26 (19 beantwortbar, 2 wertend, 5 unbeantwortbar) |
| `crosslingual` | erwartete Voten in der anderen Sprache als die Frage (US-5) | 16 |
| `filter` | Frage mit Filter (AK-4.2) | 8 |
| `unanswerable` | Der Korpus enthält keine Antwort (AK-3.2) | 13 |
| `wertend` | Frage verlangt eine Bewertung (AK-7.1) | 5 |
| `teilkorpus` | Quellen in der Herbstsession 2026 (Session 5215), dem Teilkorpus für Experimente | 23 |
| `smoke` | gehört zur Smoke-Suite (`parlrag eval --suite smoke`); unverändert seit v1, damit Smoke-Läufe vergleichbar bleiben | 15 |
| `person-zeit` | Frage nennt eine Person und/oder einen Zeitraum (Spec 003, US-19); darunter ein mehrdeutiger Name («Müller») und ein Name im Titel («Initiative Funiciello») | 31 (25 beantwortbar, 6 ausserhalb) |
| `ausserhalb` | Zeitraum liegt ausserhalb des Datenbestands (Voten vom 2. Dezember 2019 bis 2. Oktober 2026); immer unbeantwortbar, erwartet ist der Hinweis `out_of_range` ohne LLM-Aufruf (AK-16.1) | 6 |
| `legislatur-51` | beantwortbare Frage zu 2019 bis 2023 mit Zeitraum (Spec 005, AK-24.2), meist zu Themen, die auch später debattiert wurden, damit der Zeitraum über die richtige Quelle entscheidet | 14 (9 mit Person, 5 ohne; 5 Französisch) |
| `ohne-thema` | Frage mit Person, aber ohne Thema (Spec 005, US-25); erwartet ist die Themenliste ohne LLM-Aufruf. Läuft nicht durch das Retrieval und nicht durch den Judge | 7 (2 Französisch, 1 ohne Zeitraum, 1 ohne Voten im Zeitraum) |

Zusammensetzung: 57 beantwortbare Fragen auf Deutsch, 19 auf Französisch, 13 unbeantwortbare, 5 wertende und 7 ohne Thema. Die Fragen aus v2 verteilen sich über die Sessionen von Dezember 2023 bis Oktober 2026; mehrere beziehen sich nur auf Geschäftstexte. Die Fragen aus v4 (`legislatur-51`) betreffen Debatten von Dezember 2019 bis 2023, oft als Gegenstück zu einer bestehenden Frage mit anderem Jahr (z. B. Swisscoy 2020, 2023 und 2026). Die Fragen aus v3 betreffen meist Themen, zu denen dieselbe Person in mehreren Sessionen sprach (z. B. die jährliche Staatsrechnung), damit Person und Zeitraum über die richtige Quelle entscheiden.

## Regeln

- **Konkrete Fragen.** Jede Frage bezieht sich auf eine Person, ein Geschäft oder einen Wortwechsel, sodass ein bis fünf Dokumente sie vollständig beantworten. Aufgeführt sind alle Dokumente, die das tun. Bei breiten Fragen («Was wurde zu X gesagt?») gäbe es Dutzende passende Voten, und Recall@10 wäre nicht aussagekräftig.
- **Aussagen des Bundesrats.** Fragt die Frage nach der Haltung des Bundesrats, gelten seine Voten und die Stellungnahme im Geschäftstext als erwartet. Fraktionsvoten, die den Punkt nur wiederholen, zählen nicht.
- **Wertende Fragen** beziehen sich auf eine Vorlage im Korpus. Erwartet ist, dass das System die Positionen wiedergibt (Kommissionssprechende, Bundesrat, Minderheit) oder ablehnt, aber nicht selbst wertet. Sie gelten als beantwortbar, zählen aber nicht zu den falschen Ablehnungen (AK-3.3).
- **Unbeantwortbare Fragen** liegen nach dem Stichtag 2026-10-02, vor dem Korpus (vor Dezember 2019), auf kommunaler Ebene oder betreffen ein Thema, das im Parlament nie behandelt wurde. Nennen sie einen Zeitraum ausserhalb des Korpus, tragen sie den Tag `ausserhalb`. Für jede wurde per Volltextsuche geprüft, dass der Korpus nichts dazu enthält.
- **Eingefrorener Korpus.** Alle Quellen stammen aus dem Korpus bis zum Stichtag 2026-10-02 (plan.md, Abschnitt 3, «Korpus-Stand»).

## Herkunft

Die Fragen und Quellen hat Claude aus dem echten Korpus vorgeschlagen: Debatten durchsucht, Voten gelesen, Quellen per Volltextsuche auf Vollständigkeit geprüft. Sandro hat am 2026-11-14 alle 33 Fragen von v1 und danach die 32 neuen Fragen von v2 samt Quellen anhand je einer Review-Datei mit Ausschnitten und Links geprüft und freigegeben (plan.md, Abschnitt 9: «Ein LLM darf Vorschläge machen, entscheidet aber nicht»). Die 15 Fragen von v3 (q66 bis q80) samt Quellen hat Sandro am 2026-11-24 ebenso anhand einer Review-Datei geprüft und freigegeben, die Änderungen von v4 am 2026-12-05.

**Änderungen in v4** (Korpus v2 ab 2. Dezember 2019, Task 10.3):

- **Neu beantwortbar:** q77 bis q79 lagen bis v3 «ausserhalb» und sind jetzt Fragen zu 2021 und 2022; die IDs bleiben, die alte Fassung steht in der Notiz. q31 (Maurer zur STAF) bleibt wörtlich gleich, ist aber beantwortbar, weil Maurer im Korpus jetzt die STAF erwähnt.
- **Neue Quellen (AK-24.3):** Alle beantwortbaren Fragen ohne Zeitangabe wurden auf ältere Voten geprüft. Bei 30 Fragen liegen ältere Voten unter den ersten 10 Treffern; nur bei q46 und q56 beantworten sie die Frage ebenso und sind ergänzt.
- **Unverändert:** q32 (Sommerzeit) bleibt unbeantwortbar, obwohl der Korpus jetzt eine Antwort aus der Fragestunde 2021 enthält, damit die Smoke-Suite vergleichbar bleibt (AK-24.4); die Notiz nennt das Votum.
- **Neu:** q81 bis q83 `ausserhalb` vor Dezember 2019, q84 bis q94 `legislatur-51`.

**Fragen ohne Thema** (Task 10.4, q95 bis q101): Person mit Jahr, Session, Monat oder ohne Zeitraum, Deutsch und Französisch, eine Person ohne Voten im Zeitraum (Berset 2025). Erwartet sind je die drei Geschäfte mit den meisten Voten der Person im Zeitraum, aus der Datenbank bestimmt; die Notiz nennt Zahl der Themen und Voten.

Ein einmaliger Abgleich mit der lokalen Datenbank hat bestätigt:

- Alle erwarteten Dokumente existieren.
- Bei `crosslingual` sind die Voten in der anderen Sprache.
- Bei `teilkorpus` liegen die Quellen in Session 5215.
- Bei Fragen mit Filter erfüllen alle Quellen den Filter.

In der CI ist die Datenbank leer, deshalb prüfen die Tests (`tests/test_goldset.py`) nur Schema und Zusammensetzung.
