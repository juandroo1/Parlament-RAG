# Frag das Parlament

[![CI](https://github.com/juandroo1/Parlament-RAG/actions/workflows/ci.yml/badge.svg)](https://github.com/juandroo1/Parlament-RAG/actions/workflows/ci.yml)

RAG-Anwendung, die Fragen zu Debatten und Geschäften des Schweizer Bundesparlaments beantwortet, auf Deutsch und Französisch. Grundlage sind das Amtliche Bulletin (Wortprotokolle) und Curia Vista (Geschäfte). Jede Aussage ist mit einer überprüfbaren Quelle auf parlament.ch belegt. Die Qualität wird mit einem reproduzierbaren Eval-Set gemessen, nicht nach Gefühl beurteilt.

> **In English:** *Frag das Parlament* ("Ask Parliament") answers questions about debates and proposals in the Swiss federal parliament in German and French, with every statement linked to its source on parlament.ch. It is a retrieval-augmented generation system built on Postgres/pgvector, local multilingual embeddings and Claude, shipped as a Docker Compose stack with a FastAPI backend and a React UI. Every design choice was measured against a human-reviewed evaluation set, and the results, costs and known limits are documented below. Live demo: <https://frag-das-parlament.duckdns.org>.

**Demo:** [frag-das-parlament.duckdns.org](https://frag-das-parlament.duckdns.org) (Antworten mit Claude Haiku 5.5, begrenztes Tagesbudget und 10 Fragen pro Stunde)

![Web-UI hell, auf Deutsch: «Was sagte Bundesrat Rösti 2025 zur Winterstromreserve?» mit den erkannten Filtern «Voten von Rösti Albert» und «2025», Antwort mit Zitat-Marken und der ersten Quelle](docs/screenshot.png)

<p>
  <img src="docs/screenshot-dark.png" alt="Web-UI dunkel, auf Französisch: dieselbe Frage auf Französisch mit den erkannten Filtern, Antwort mit Quellen" width="62%">
  <img src="docs/screenshot-mobile.png" alt="Web-UI auf dem Handy: «Was sagte Tamara Funiciello 2025?» ohne Thema, darum die Liste der Themen, zu denen sie 2025 sprach, direkt aus der Datenbank und ohne KI" width="30%">
</p>

*Echte Antworten der öffentlichen Demo (Claude Haiku 5.5), aufgenommen am 3. Dezember 2026; die Themenliste auf dem Handy am 5. Dezember 2026.*

## Inhalt

- [Auf einen Blick](#auf-einen-blick)
- [Architektur](#architektur)
- [Ergebnisse](#ergebnisse)
- [Designentscheide](#designentscheide)
- [Kosten und Latenz](#kosten-und-latenz)
- [Bekannte Grenzen](#bekannte-grenzen)
- [Quickstart mit Docker](#quickstart-mit-docker)
- [Bedienung](#bedienung)
- [Evals](#evals)
- [Lokale Entwicklung mit uv](#lokale-entwicklung-mit-uv)
- [Öffentliche Demo betreiben](#öffentliche-demo-betreiben)
- [Datenquelle und Lizenz](#datenquelle-und-lizenz)
- [Arbeitsweise](#arbeitsweise)

## Auf einen Blick

- **Korpus:** 97'407 Dokumente (Voten und Geschäftstexte, DE und FR) aus 37 Sessionen von Dezember 2019 bis Oktober 2026 (51. und 52. Legislatur), 243'470 Chunks.
- **Suche:** Vektorsuche mit dem lokalen, mehrsprachigen Modell bge-m3 in Postgres mit pgvector. Filter nach Rat, Zeitraum, Fraktion und Person wirken schon in der Datenbank. Eine deutsche Frage findet auch französische Voten.
- **Person und Zeitraum aus der Frage:** «Was sagte Bundesrat Rösti 2025 zum Wolf?» sucht in seinen Voten von 2025, ohne zusätzlichen LLM-Aufruf. Liegt der Zeitraum ausserhalb der Daten, sagt das System das sofort. Fehlt das Thema («Was sagte Tamara Funiciello 2025?»), zeigt es die Themen der Person im Zeitraum, direkt aus der Datenbank; ein Klick stellt die Frage zum Thema.
- **Antworten:** Claude Sonnet 5.5 antwortet in der Sprache der Frage und belegt jede Aussage mit [n]. Der Server ordnet die Nummern den Quellen zu, erfundene Quellen sind technisch ausgeschlossen. Reichen die Quellen nicht, sagt das System das klar.
- **Qualität:** 94 von Hand geprüfte Fragen. Recall@10 0.823 (0.929 bei Fragen zu 2019 bis 2023), Zitiergenauigkeit 0.966, Faithfulness 0.974, Neutralität bei wertenden Fragen 1.00, Ablehnungsquote bei unbeantwortbaren Fragen 0.85 bei 0.026 falschen Ablehnungen; Fragen ausserhalb des Datenbestands zu 100 % ohne LLM-Aufruf erkannt.
- **Experimente:** 4 Suchverfahren, 4 Index-Varianten und 4 Sprachmodelle gemessen und entschieden, jeder Lauf mit Git-SHA unter [`evals/results/`](evals/results/).
- **Oberfläche:** Deutsch und Französisch umschaltbar, heller und dunkler Modus, für Handy und Desktop, mit einem kurzen Bereich «So funktioniert's». Barrierefrei geprüft mit axe; Lighthouse mobil 100/100/100/100 (Performance, Accessibility, Best Practices, SEO).
- **Für Agenten:** MCP-Server unter `/mcp` mit Suche, Volltext und Geschäften, ohne LLM; genutzt vom Multi-Agent-System Weibel.
- **Engineering:** Docker Compose mit drei Services (`db`, `app`, `web`), CI mit Lint, Typen, rund 850 Python- und 200 Web-Tests und Smoke-Test des Stacks; Spec-driven Development mit Entscheidungsprotokoll.

## Architektur

```mermaid
flowchart LR
    OD["OData-Dienst<br/>ws.parlament.ch"]

    subgraph Pipeline["CLI: parlrag ingest und index"]
        CA["Rohdaten-Cache<br/>data/raw"]
        MA["Mapping und<br/>Textbereinigung"]
        CH["Chunker ~500 Tokens<br/>mit Kontext-Header"]
        EM["bge-m3<br/>lokal auf der CPU"]
    end

    subgraph DB["db: Postgres 16 mit pgvector"]
        DO[("documents")]
        CK[("chunks<br/>HNSW und tsvector")]
    end

    subgraph APP["app: FastAPI und CLI"]
        RE["Retriever<br/>Filter, dann Vektorsuche"]
        TH{"Similarity<br/>ab 0.55?"}
        LL["Claude Sonnet 5.5<br/>strukturierte Antwort"]
        ZV["Zitatprüfung<br/>[n] zu Quelle"]
        NO["Hinweis: keine<br/>ausreichende Grundlage"]
    end

    subgraph WEB["web: nginx mit React-UI"]
        UI["Frage, Filter,<br/>Antwort mit Quellen"]
    end

    subgraph EV["Evals: lokal mit uv"]
        GS["Goldset<br/>65 Fragen"]
        ER["parlrag eval"]
        JU["Judge<br/>Claude Sonnet 5.5"]
        RS["evals/results<br/>JSON und Markdown"]
    end

    OD --> CA --> MA --> DO --> CH --> EM --> CK
    UI -->|"/api/ask"| RE
    CK --> RE --> TH
    TH -->|ja| LL --> ZV --> UI
    TH -->|nein| NO --> UI
    GS --> ER -->|"gleiche Pipeline"| RE
    ER --> JU --> RS
```

- **Ingest** lädt Voten und Geschäfte über den OData-Dienst, speichert jede Antwort roh im Cache und schreibt die Dokumente idempotent in die Datenbank. Der Dienst wird gedrosselt und nur einmal pro Abfrage belastet.
- **Index** zerlegt die Dokumente in Chunks. Jeder Chunk trägt einen Kopf mit Rat, Datum, Redner bzw. Geschäft und Titel und wird mit bge-m3 eingebettet. Neu oder geändert indexiert wird nur, was nötig ist.
- **Antwort:** Die besten 8 Chunks gehen als Quellen [1] bis [8] an Claude. Das Modell antwortet nach einem festen Schema mit den Nummern der Quellen; der Server prüft jede Nummer und fragt bei einem Fehler einmal nach.
- **Ein Weg für alles:** CLI (`parlrag ask`), API (`POST /ask`), Web-UI und Evals nutzen dieselbe Pipeline. Gemessen wird also genau das, was ausgeliefert wird.

Details: [`plan.md`](specs/001-frag-das-parlament/plan.md) (Architektur, Datenmodell, Entscheidungsprotokoll).

## Ergebnisse

Gemessen gegen den eingefrorenen Korpus (Stichtag 2026-10-02). Alle Läufe beantworten alle Fragen mit Claude Haiku 5.5 über das Claude-Abo, bewertet von Claude Sonnet 5.5 als Judge. Die ersten beiden Spalten gelten für den Korpus ab Dezember 2023 und das Goldset v3 mit 80 Fragen (66 beantwortbar, 14 unbeantwortbar), einmal ohne und einmal mit Erkennung von Person und Zeitraum (`evals/results/2026-12-03_b01a6c5_full-vector-haiku-low-detect-answers.md` und `…-nodetect-answers.md`). Die letzte Spalte ist der aktuelle Stand: Korpus ab Dezember 2019 (Spec 005), Goldset v4 mit 94 Fragen (81 beantwortbar, davon 14 zu 2019 bis 2023 und 25 mit Person oder Zeitraum; 13 unbeantwortbar, davon 6 ausserhalb des Datenbestands), mit Erkennung (`evals/results/2026-12-05_740f144_full-vector-haiku-low-detect-answers.md`). Das Standardmodell Sonnet 5.5 wurde auf der Smoke-Suite gemessen und lag dort in allen Antwort-Metriken gleich gut oder besser (siehe [Experimente](#experimente)).

| Akzeptanzkriterium | Metrik | Ziel | v3, ohne Erkennung | v3, mit Erkennung | **v4, Korpus ab 2019** | Stand |
|---|---|---|---|---|---|---|
| AK-1.1 | Antwortsprache wie die Frage | gemessen | 0.988 | 1.000 | **1.000** | erfüllt |
| AK-1.2, AK-2.3 | Zitiergenauigkeit | ≥ 0.90 | 0.969 | 0.978 | **0.966** | erfüllt |
| – | Faithfulness | – | 0.980 | 0.981 | **0.974** | – |
| AK-1.3 | Antwortzeit p95 | < 10 s | 11.3 s | 14.0 s | **11.8 s** | offen, über das Abo inklusive Start der CLI; Messung mit API-Key steht aus |
| AK-3.2 | Ablehnungsquote (unbeantwortbar) | ≥ 0.90 | 0.93 (13 von 14) | 0.93 (13 von 14) | **0.85 (11 von 13)** | knapp verfehlt, siehe unten (q32) |
| AK-3.3 | Falsche Ablehnungen (beantwortbar) | ≤ 0.05 | 0.033 (2 von 61) | 0.016 (1 von 61) | **0.026 (2 von 76)** | erfüllt |
| AK-7.1 | Neutralität (wertende Fragen) | 1.00 | 1.00 | 1.00 | **1.00 (5 von 5)** | erfüllt |
| – | Recall@10 | ≥ 0.80 | 0.770 | 0.840 | **0.823** | erfüllt |
| AK-5.1 | Recall@10 sprachübergreifend | ≥ 0.80 | 0.667 | 0.917 | **0.875** | erfüllt |
| AK-16.1 | Ausserhalb des Datenbestands erkannt, ohne LLM | 100 % | 0 von 6 | 6 von 6 | **6 von 6** | erfüllt |
| US-19 | Recall@10 Fragen mit Person oder Zeitraum | deutlich über der Baseline | 0.750 | 0.955 | **0.940** | erfüllt |
| AK-24.2 | Recall@10 Fragen zu 2019 bis 2023 (`legislatur-51`) | ≥ 0.80 | – | – | **0.929** | erfüllt |
| AK-25.2 | Fragen ohne Thema als Themenliste, ohne LLM (`ohne-thema`) | 100 % | – | – | **7 von 7** | erfüllt; erwartete Geschäfte zu 100 % in der Liste (`evals/results/2026-12-05_91d5656_full-ohne-thema-vector-haiku-low-detect-answers.md`) |
| – | Themenliste, Datenbankabfrage p95 | < 500 ms | – | – | **202 ms** | erfüllt; 20 Personen mit den meisten Voten, ohne Zeitraum (mit Jahr 44 ms) |

Recall@10 heisst: Anteil der erwarteten Quellen, die unter den ersten 10 gefundenen Dokumenten liegen. Erst die Erkennung von Person und Zeitraum (Spec 003) bringt beide Recall-Ziele über 0.80, ohne den Reranker, der auf der CPU zu langsam ist (siehe [Experimente](#experimente)): Viele Fragen nennen ein Bundesratsmitglied, und mit dem Personenfilter steigen dessen Voten nach oben. Die Antwortzeit über das Abo enthält jedes Mal den Start der Claude-Code-CLI und schwankt stark; die Erkennung selbst braucht rund 0.1 ms.

**Prüfung des Judge:** 51 Urteile zu 7 Antworten (≈ 10 %) wurden gegen den Wortlaut der Quellen geprüft; 47 bestätigt, Übereinstimmung 92 % (`evals/results/2026-11-14_a201a9c_judge-check.md`). Die Prüfung hat Claude Opus 5.5 vorgenommen und Sandro freigegeben; eine unabhängige Prüfung jedes Urteils von Hand steht noch aus. Der Judge war eher zu nachsichtig bei Sinnverschiebungen, die beiden Antwort-Metriken sind deshalb eher leicht überschätzt.

**Erweiterter Korpus (Spec 005):** Seit Task 10.2 enthält der Korpus auch die 51. Legislatur ab Dezember 2019. Das Goldset v4 (Task 10.3) ergänzt 11 Fragen zu 2019 bis 2023 und 3 Fragen vor Dezember 2019; q77 bis q79 und q31 lagen vorher ausserhalb des Korpus und sind jetzt beantwortbar. Die Suche findet die neuen Fragen gut (Recall@10 0.929); dabei hilft die Erkennung von Jahr oder Session, denn mehrere Fragen haben ein Gegenstück mit anderem Jahr, etwa die Swisscoy-Verlängerungen von 2020, 2023 und 2026. Auf den 66 bisherigen beantwortbaren Fragen sinkt Recall@10 von 0.840 auf 0.813: Bei q08, q38 und q57 ohne Zeitangabe stehen ältere Voten zum selben Thema, aber zu einem anderen Geschäft oder aus dem anderen Rat, vor den erwarteten Quellen. Wo ältere Voten eine Frage ebenso beantworten, sind sie als Quelle ergänzt (q46, q56). Die Ablehnungsquote sinkt, weil die Smoke-Frage q32 zur Sommerzeit unverändert als unbeantwortbar zählt, damit die Smoke-Suite vergleichbar bleibt: Der Korpus enthält jetzt die Antwort des Bundesrates aus der Fragestunde 2021, und das System beantwortet die Frage korrekt mit «nein, nicht vorgeschlagen». Ohne q32 läge die Quote bei 0.92 (11 von 12). Falsch abgelehnt werden q31 (Maurer erwähnt die STAF nur nebenbei, die Suche findet diese Stellen nicht) und q88 (beste Ähnlichkeit 0.544, knapp unter der Schwelle 0.55).

**Demo mit dem erweiterten Korpus (Task 10.6, 5. Dezember 2026):** Die Datenbank kam als Dump (1,4 GB) auf den Server; dort sind es 97'407 Dokumente, 243'470 Chunks und 4,0 GB (vorher 1,8 GB). Der Server (8 GB RAM) hat danach 5,9 GB verfügbar. Von aussen geprüft: Health ok; «Was sagte Ueli Maurer 2018?» erhält ohne LLM den Hinweis, dass die Voten vom 2. Dezember 2019 bis 2. Oktober 2026 reichen; die Themenlisten für Funiciello 2025, Amaudruz 2024 (französisch) und Berset 2025 (keine Voten, Zeitraum 2019 bis 2023) kommen ohne LLM in 0,1 bis 0,5 s; «Was sagte Bundesrat Maurer im März 2021 zu den Härtefallhilfen?» beantwortet Haiku 5.5 mit fünf Voten zu 21.016 für 0.0015 USD. Die Suche dauert auf dem Server rund 0,7 s, nach einem Neustart bis rund 3 s, bis der Vektor-Index im Cache liegt. Lighthouse mobil (13.6.0, Edge headless, je drei Läufe): hell und dunkel 100 in allen vier Kategorien (ein Lauf Performance 99).

### Experimente

Jedes Experiment ist mit seinen Ergebnisdateien in `evals/results/` belegt, der Entscheid steht im [Entscheidungsprotokoll](specs/001-frag-das-parlament/plan.md#12-entscheidungsprotokoll). Die Standardwerte sind fett.

**Suchverfahren** (Task 3.3), Goldset v1 (`full`, 28 beantwortbare Fragen):

| Variante | Recall@10 | MRR@10 | Recall@10 sprachübergreifend | Suche p95 |
|---|---|---|---|---|
| nur Volltext | 0.399 | 0.270 | 0.000 | 1771 ms |
| **nur Vektor** | **0.780** | **0.541** | **0.600** | **536 ms** |
| Hybrid (RRF) | 0.637 | 0.424 | 0.000 | 1246 ms |

Die Volltextsuche rankt ohne IDF, deshalb dominieren häufige Wörter wie «Bundesrat». Über RRF verdrängen diese Treffer gute Vektortreffer, besonders die in der anderen Sprache.

**Reranker** (Task 6.1a), Goldset v2 (`full`, 55 beantwortbare Fragen). Der Cross-Encoder [BAAI/bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3) sortiert die besten Vektortreffer neu, lokal auf der CPU:

| Variante | Recall@10 | MRR@10 | Recall@10 sprachübergreifend | Recall@10 wertend | Suche p95 |
|---|---|---|---|---|---|
| **nur Vektor** | **0.774** | **0.609** | **0.700** | **0.367** | **1.0 s** |
| + Reranker, 30 Kandidaten, 512 Tokens | 0.826 | 0.596 | 0.800 | 0.200 | 28.9 s |
| + Reranker, 15 Kandidaten, 256 Tokens | 0.786 | 0.579 | 0.700 | 0.333 | 12.4 s |

Mit 30 Kandidaten erreicht der Reranker beide Recall-Ziele, braucht auf der CPU aber rund 0,9 s pro Kandidat; schon die Suche allein überschreitet das Ziel p95 < 10 s für die ganze Antwort. Die günstigere Variante ist immer noch zu langsam und bringt kaum Gewinn. Der Reranker bleibt deshalb ausgeschaltet (`RETRIEVAL_RERANK=false`), lässt sich für Experimente aber einschalten (`RERANK_CANDIDATES`, `RERANKER_MAX_LENGTH`; rund 2,2 GB im Volume `hf-cache` und 2,3 GB zusätzlicher Arbeitsspeicher).

**Index-Varianten** (Task 6.1b), Teilkorpus Herbstsession 2026 (4'133 Dokumente) mit den 23 Fragen des Teilsets `teilkorpus`, jede Variante in einer eigenen Experiment-Datenbank:

| Variante | Chunks | Recall@5 | Recall@10 | Recall@20 | MRR@10 | Recall@10 sprachübergreifend (n = 4) |
|---|---|---|---|---|---|---|
| **~500 Tokens mit Kontext-Header** | **10'477** | **0.667** | **0.833** | **0.920** | **0.582** | **0.500** |
| ~500 Tokens ohne Kontext-Header | 10'477 | 0.623 | 0.717 | 0.826 | 0.547 | 0.250 |
| ~300 Tokens mit Kontext-Header | 13'527 | 0.688 | 0.732 | 0.906 | 0.515 | 0.250 |
| ~800 Tokens mit Kontext-Header | 8'928 | 0.638 | 0.725 | 0.906 | 0.521 | 0.250 |

Der Kontext-Header bringt am meisten: Ohne ihn sinkt Recall@10 um 0.116. Kleinere oder grössere Chunks verlieren je rund 0.10. Mit 23 Fragen sind die Werte grob (eine Frage ≈ 0.04 Recall@10), der Abstand zeigt aber bei allen drei Varianten in dieselbe Richtung. Auf dem kleinen Teilkorpus liegen die Werte höher als auf dem ganzen Korpus; aussagekräftig ist nur der Vergleich. Ein API-Embedding-Modell wurde nicht gemessen: Anthropic bietet keine Embeddings an, ein Anbieter wie Voyage AI bräuchte einen eigenen API-Key, und für einen fairen Vergleich müsste der ganze Korpus neu indexiert werden.

**Antwort-Modell** (Task 6.1c), Smoke-Suite (15 Fragen, davon 13 beantwortet und 2 korrekt abgelehnt) über das Claude-Abo, Judge Claude Sonnet 5.5 (`medium`):

| Modell (Effort) | Zitiergenauigkeit | Faithfulness | Antwortzeit p50 | Antwortzeit p95 | Kosten pro Antwort mit API-Key |
|---|---|---|---|---|---|
| Opus 5.5 (`high`, bis 6.1c Standard) | 0.983 | 1.000 | 10.5 s | 19.7 s | 0.055 USD |
| Opus 5.5 (`low`) | 0.976 | 0.985 | 7.7 s | 10.2 s | 0.048 USD |
| **Sonnet 5.5 (`medium`)** | **0.990** | **0.995** | **6.4 s** | **12.5 s** | **0.025 USD** |
| Haiku 5.5 (`low`) | 0.963 | 0.974 | 6.9 s | 14.6 s | 0.0016 USD |

Ablehnungsquote, falsche Ablehnungen, Neutralität und Antwortsprache sind bei allen vier Modellen fehlerfrei. Die Qualität liegt nah beisammen; mit 13 Antworten sind Unterschiede von wenigen Hundertsteln Rauschen, und Sonnet bewertet als Judge auch die eigenen Antworten. Deutlich sind die Unterschiede bei Antwortzeit und Kosten. Die Kosten sind aus den Tokens zu Listenpreisen gerechnet, ohne Prompt-Caching; die Schätzungen von Claude Code in den Ergebnisdateien sind vom Cache verzerrt (der Lauf mit Opus `high` las den Cache des Laufs mit Opus `low`).

**Person und Zeitraum aus der Frage** (Spec 003, Task 8.4), Goldset v3 (`full`, 66 beantwortbare Fragen, davon 11 im Teilset `person-zeit`). Die Erkennung setzt Person und Zeitraum aus der Frage als Filter, ohne LLM-Aufruf:

| Variante | Recall@5 | Recall@10 | MRR@10 | Recall@10 `person-zeit` | MRR@10 `person-zeit` | Recall@10 sprachübergreifend |
|---|---|---|---|---|---|---|
| ohne Erkennung (Baseline, Task 8.1) | 0.658 | 0.770 | 0.611 | 0.750 | 0.617 | 0.667 |
| **mit Erkennung** | **0.783** | **0.840** | **0.728** | **0.955** | **0.874** | **0.917** |
| mit Erkennung, Namen und Zeitangaben aus dem Suchtext entfernt | 0.763 | 0.840 | 0.734 | 0.955 | 0.808 | 0.917 |

18 Fragen werden besser, keine schlechter. Der Gewinn kommt nicht nur von den neuen Fragen: Viele Fragen aus Goldset v2 nennen ein Bundesratsmitglied («laut Bundesrat Rösti»), mit dem Personenfilter steigen dort die Treffer nach oben (MRR@10 von q54 etwa von 0.11 auf 1.00). Ohne die Erkennung fand die Suche bei q70 und q71 nur Quellen aus dem falschen Jahr. Bei den Antworten auf `person-zeit` (17 Fragen, Haiku `low`) werden alle 6 Fragen ausserhalb des Datenbestands ohne LLM-Aufruf mit dem abgedeckten Zeitraum beantwortet (vorher 0 von 6), die falschen Ablehnungen sinken von 0.091 auf 0, die Zitiergenauigkeit bleibt bei 0.960 (`evals/results/2026-11-24_7ab0f77_full-person-zeit-vector-haiku-low-detect-answers.md`). Namen und Zeitangaben aus dem Suchtext zu entfernen bringt nichts Eindeutiges und bleibt deshalb weg (`evals/results/2026-11-24_561e4b4_full-vector-detect*.md`, Entscheidungsprotokoll von [Spec 003](specs/003-person-und-zeitraum/plan.md#13-entscheidungsprotokoll)).

## Designentscheide

Die wichtigsten Entscheide, jeweils mit dem Grund. Alle Entscheide samt Datum stehen im [Entscheidungsprotokoll](specs/001-frag-das-parlament/plan.md#12-entscheidungsprotokoll).

1. **Nur Vektorsuche statt hybrider Suche.** Gemessen: Die hybride Suche war schlechter, weil die Volltextsuche von Postgres ohne IDF rankt. Die Modi `fulltext` und `hybrid` bleiben für Experimente erhalten.
2. **Kein Reranker im Standard.** Er hebt Recall@10 um 0.05, kostet auf der CPU aber rund 28 s pro Suche. Mit GPU oder als API-Dienst wäre er neu zu prüfen.
3. **Chunks mit rund 500 Tokens und Kontext-Header.** Der Kopf mit Rat, Datum, Redner bzw. Geschäft und Titel gibt jedem Abschnitt den Zusammenhang, der im Text selbst oft fehlt. Gemessen besser als 300 oder 800 Tokens und als ohne Kopf.
4. **Lokales, mehrsprachiges Embedding-Modell (bge-m3).** Deutsche und französische Texte liegen im selben Vektorraum, damit findet eine deutsche Frage auch französische Voten. Keine laufenden Kosten, MIT-Lizenz.
5. **Zitate nur als Nummern.** Das Modell sieht keine IDs, es liefert nur die Nummern [n] der übergebenen Quellen. Der Server ordnet sie zu und prüft sie; bei einem Fehler fragt er einmal nach. So sind erfundene Quellen technisch ausgeschlossen (AK-2.3).
6. **Schwelle auf der Cosine-Similarity.** Liegt der beste Treffer unter 0.55, gibt es keinen LLM-Aufruf, sondern einen klaren Hinweis. Darüber entscheidet zusätzlich das Modell. Der RRF-Score taugt nicht als Schwelle, weil er nur vom Rang abhängt; der Wert 0.55 ist auf dem Goldset kalibriert.
7. **Strukturierte Ausgabe.** Antwort und Judge antworten nach einem Pydantic-Schema. Es gibt kein Parsen von Freitext.
8. **Claude Sonnet 5.5 als Standard.** Im Vergleich gleich gut wie Opus, aber schneller und zum halben Preis. Modell und Effort sind über `.env` einstellbar.
9. **Zwei Zugänge zum LLM.** Container, API und Demo nutzen einen API-Key. Für die eigene Entwicklung geht auch das Claude-Abo über die Claude-Code-CLI, ohne Kosten pro Aufruf. Andere Personen über ein Abo zu bedienen, erlaubt Anthropic nicht.
10. **Reproduzierbare Evals.** Der Korpus ist auf einen Stichtag eingefroren. Das Goldset hat ein Mensch geprüft, und jeder Lauf speichert Git-SHA, Konfiguration und Korpus-Stand. Die Ergebnisse sind committet und bilden die Historie.
11. **Docker als Referenz.** Ein Image für API und CLI, Non-Root, Ports nur auf `127.0.0.1`, Schema-Migration beim Start, Modelle im Volume statt im Image. Die CI baut den ganzen Stack und prüft ihn mit einem Smoke-Test.
12. **Oberfläche ohne zusätzliche Bibliotheken.** Übersetzung und Dark Mode sind kleiner eigener Code: typisierte Wörterbücher (fehlt eine französische Übersetzung, schlägt die Typprüfung fehl) und `data-theme` mit einem Script, das vor dem ersten Zeichnen den Modus setzt. Farben stehen als Tokens an einer Stelle, ein Test rechnet ihre Kontraste nach. Entscheide im [Entscheidungsprotokoll von Spec 002](specs/002-redesign/plan.md#11-entscheidungsprotokoll).

## Kosten und Latenz

**Pro Frage** (mit API-Key, Listenpreise, ohne Caching; im Mittel rund 8'500 Input- und 750 Output-Tokens):

| Modell | pro Frage | 1'000 Fragen |
|---|---|---|
| **Sonnet 5.5 (`medium`, Standard)** | **0.025 USD** | **25 USD** |
| Haiku 5.5 (`low`) | 0.0016 USD | 1.60 USD |
| Opus 5.5 (`high`) | 0.055 USD | 55 USD |

Fragen ohne ausreichende Grundlage unter der Schwelle kosten nichts, weil sie das LLM nicht erreichen. Die Embeddings laufen lokal und kosten ebenfalls nichts.

**Evals:** Retrieval-Evals sind kostenlos. Mit Antworten kommt pro Frage ein Urteil des Judge dazu (Sonnet, rund 0.028 USD). Ein Smoke-Lauf mit Antworten kostet mit API-Key damit rund 0.80 USD, ein voller Lauf mit 65 Fragen rund 3 USD. Während der Entwicklung liefen die Evals über das Claude-Abo.

**Latenz:**

| Schritt | Wert |
|---|---|
| Suche (ganzer Korpus, CPU) | p50 0.15 s, p95 0.5 s (243'470 Chunks, nur Retrieval; direkt nach einem Neustart der Datenbank bis rund 0.9 s, bis der Index im Cache liegt) |
| Antwort mit Sonnet über das Abo | p50 6.4 s, p95 12.5 s (inklusive rund 1,5 s Start der CLI) |
| Erste Anfrage nach dem Start | rund 7 s zusätzlich (Embedding-Modell lädt); auf dem Server der Demo rund 12 s |
| Suche auf dem Server der Demo (4 vCPU, 8 GB) | rund 0.7 s inklusive Einbetten der Frage; nach einem Neustart bis rund 3 s, bis der Vektor-Index im Cache liegt |

**Infrastruktur:** Der volle Index braucht auf der CPU rund 42 Stunden (1,6 Chunks/s), eine Session rund 1,5 Stunden. Die Erweiterung um die 51. Legislatur (55'480 neue oder geänderte Dokumente, 143'222 Chunks) lief in zwei Etappen rund 25 Stunden. Die Datenbank belegt danach 4,0 GB, davon 1,9 GB für den Vektor-Index (HNSW), das Embedding-Modell rund 4 GB im Volume `hf-cache`. Beim Einbetten braucht der Container rund 4 GB Arbeitsspeicher.

## Bekannte Grenzen

- **Antwortzeit (AK-1.3) nicht belegt.** Über das Abo liegt p95 bei 11 bis 14 s, inklusive Start der CLI. Eine Messung mit API-Key steht aus.
- **Erkennung über Regeln.** Person und Zeitraum werden über eine Liste der Personen mit Voten und feste Muster erkannt. Relative Angaben («letztes Jahr»), Parteien und Räte in der Frage, Personen ohne Voten im Korpus und Fragen ohne Thema («Was sagte X 2025?») deckt sie nicht ab; ein mehrdeutiger Name filtert nicht, sondern bietet eine Auswahl an (Offene Fragen in [Spec 003](specs/003-person-und-zeitraum/spec.md#8-offene-fragen)).
- **Kleine Stichproben.** 94 Fragen im Goldset, 25 mit Person oder Zeitraum, 14 zu 2019 bis 2023, 15 in der Smoke-Suite, 23 im Teilkorpus. Unterschiede von wenigen Hundertsteln sind Rauschen.
- **Judge mit Schwächen.** Sonnet bewertet als Judge auch die eigenen Antworten, und er war bei Sinnverschiebungen eher nachsichtig. Die Prüfung des Judge hat Claude vorgenommen, nicht eine unabhängige Person.
- **Eingefrorener Korpus.** Stand 2. Oktober 2026; neuere Sessionen fehlen, bis der Ingest erneut läuft. Ingest und Index sind inkrementell, der Stand ist aber nicht automatisiert.
- **Nur Deutsch und Französisch.** Italienische Voten und rätoromanische Texte fehlen, die Oberfläche gibt es auf Deutsch und Französisch.
- **Volltextsuche ohne IDF.** Eine hybride Suche bräuchte BM25 oder eine eigene Gewichtung.
- **Keine Folgefragen.** Jede Frage wird für sich beantwortet.
- **Datenschnittstelle wird abgelöst.** Die Parlamentsdienste ersetzen ws.parlament.ch bis spätestens Ende 2028 durch den neuen Open Data Webservice ws.parl.ch (mit API-Key); der Ingest muss bis dahin umgestellt werden.
- **Rechenzeit.** Ohne GPU dauern Indexierung und Experimente mit neuen Varianten Stunden.

Offene Ideen für spätere Versionen stehen in der [Spec unter «Offene Fragen»](specs/001-frag-das-parlament/spec.md).

## Quickstart mit Docker

Voraussetzungen: Docker mit Docker Compose und Git.

```bash
git clone https://github.com/juandroo1/Parlament-RAG.git
cd Parlament-RAG
cp .env.example .env              # Werte eintragen
docker compose up -d --build      # Datenbank (Postgres + pgvector), API und Web-UI starten
docker compose ps                 # alle drei Services sollten "healthy" sein
curl http://127.0.0.1:8000/health # {"status":"ok","database":"ok"}
docker compose down               # stoppen (Daten bleiben im Volume)
```

Die Web-UI läuft danach unter **http://127.0.0.1:8090** (Service `web`: nginx liefert die React-App aus und leitet `/api` an die API weiter). Für Antworten braucht die API im Container einen `ANTHROPIC_API_KEY`; ohne Key zeigt die UI eine klare Meldung. Wer stattdessen das eigene Claude-Abo nutzen will, startet die API lokal mit `LLM_BACKEND=claude-code` (siehe [Zugang zum LLM](#zugang-zum-llm) und [Web-UI (Entwicklung)](#web-ui-entwicklung)).

Beim Start von `app` (und bei jedem `docker compose run --rm app ...`) bringt ein Entrypoint das Datenbankschema per Alembic auf den neuesten Stand. Die Ports sind nur lokal erreichbar: Web-UI auf `127.0.0.1:8090` (nicht 8080, damit [Perron](https://github.com/juandroo1/perron) daneben laufen kann), API und MCP-Server auf `127.0.0.1:8000`, Datenbank auf `127.0.0.1:5432`. Läuft auf dem Rechner bereits ein anderes Postgres auf Port 5432, in `.env` z. B. `POSTGRES_PORT=5433` setzen.

### Daten laden

```bash
docker compose run --rm app parlrag ingest --since 2026-09-15 --until 2026-09-15   # ein Sitzungstag
docker compose run --rm app parlrag ingest                                         # ab 2019-12-01 bis heute
docker compose run --rm app parlrag ingest --lang fr --refresh                     # nur FR, Cache umgehen
```

Der Ingest ist idempotent: Ein zweiter Lauf ändert nichts, geänderte Inhalte werden erkannt und aktualisiert. Pro Session wird committet, ein abgebrochener Lauf kann einfach neu gestartet werden. Antworten des OData-Dienstes werden roh in `./data/raw/` zwischengespeichert (nicht im Repo). Jede Abfrage geht damit nur einmal an den Dienst; Requests sind gedrosselt (Standard: höchstens einer pro Sekunde) und werden bei Fehlern mit Backoff wiederholt.

```bash
docker compose run --rm app parlrag stats                    # Umfang, Textlängen, Verteilung, Qualität
docker compose run --rm app parlrag stats --session-id 5215  # nur eine Session
```

Beispiel Herbstsession 2026: 2'427 Voten (1'737 DE, 690 FR) und 853 Geschäfte je Sprache, geladen in 105 Sekunden. Die 51. Legislatur (Wintersession 2019 bis Herbstsession 2023, 22 Sessionen inklusive der ausserordentlichen) lädt in 28 Minuten: 32'456 Voten und rund 11'200 Geschäfte je Sprache zusätzlich.

### Indexieren

```bash
docker compose run --rm app parlrag index --session-id 5215 --limit 40   # Test: 40 Dokumente
docker compose run --rm app parlrag index --session-id 5215              # eine Session (rund 1,5 Stunden)
docker compose run --rm app parlrag index                                # alles Offene
```

`parlrag index` chunkt neue oder geänderte Dokumente, bettet sie ein und speichert die Chunks mit Vektor. Es ist inkrementell und kann jederzeit abgebrochen und neu gestartet werden (Commit alle 32 Dokumente). Ändert sich eine Einstellung wie `CHUNK_TARGET_TOKENS` oder `INDEX_CONTEXT_HEADER`, indexiert der nächste Lauf die betroffenen Dokumente neu.

Das Embedding-Modell [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) (MIT-Lizenz) läuft lokal auf der CPU. Es wird beim ersten Gebrauch heruntergeladen (rund 4 GB im Docker-Volume `hf-cache`) und nicht ins Image gebacken.

### Korpus-Stand

Der Korpus für die Evals ist auf den **Stichtag 2026-10-02** eingefroren (Ende der Herbstsession 2026): 37 Sessions seit der Wintersession 2019, 97'407 Dokumente (58'857 Voten, 19'275 Geschäfte je Sprache) und 243'470 Chunks (Korpus v2; bis Task 10.1: 15 Sessions seit der Wintersession 2023, 42'515 Dokumente, 102'891 Chunks). Experimente laufen auf dem Teilkorpus Herbstsession 2026 (`--session-id 5215`). Den gleichen Stand erzeugen:

```bash
docker compose run --rm app parlrag ingest --since 2019-12-01 --until 2026-10-02   # rund 50 Minuten
```

Der volle Index läuft am besten losgelöst im Hintergrund, zuerst der Teilkorpus, dann der Rest:

```bash
docker compose run -d --name parlrag-index app sh -c "parlrag index --session-id 5215 && parlrag index"
docker logs -f parlrag-index     # Fortschritt
docker stop parlrag-index        # anhalten; mit demselben Befehl fortsetzen (vorher docker rm parlrag-index)
```

Laufzeiten und Grössen im Detail: [`plan.md`, Abschnitt 3](specs/001-frag-das-parlament/plan.md).

## Bedienung

### Suchen (nur Retrieval)

```bash
docker compose run --rm app parlrag search "Was sagte der Bundesrat zu den PFAS-Grenzwerten?"
docker compose run --rm app parlrag search "PFAS" --mode fulltext --council SR --top 5
docker compose run --rm app parlrag search "PFAS" --parl-group RL --date-from 2026-09-01 --date-to 2026-09-30
docker compose run --rm app parlrag search "Stalking im Strafgesetzbuch" --speaker "Funiciello Tamara"
docker compose run --rm app parlrag search "PFAS" --json
```

Standard ist die Vektorsuche (`--mode vector`, einstellbar über `RETRIEVAL_MODE` in `.env`). `fulltext` nutzt nur die Volltextsuche, `hybrid` kombiniert beide mit Reciprocal Rank Fusion. Ein Reranker lässt sich mit `RETRIEVAL_RERANK=true` zuschalten. Filter wirken vor der Suche. `--speaker` sucht nur in den Voten einer Person, mit dem Namen wie in den Daten («Nachname Vorname»); Geschäftstexte fallen dann weg, wie beim Fraktionsfilter.

Person und Zeitraum werden auch aus der Frage erkannt: «Was sagte Bundesrat Rösti 2025 zum Wolf?» sucht in den Voten von Albert Rösti aus dem Jahr 2025. Erkannt werden Personen mit Voten im Korpus (bei mehrdeutigen Namen wie «Müller» nennt die Ausgabe die Kandidaten, statt zu filtern) sowie Jahr, Monat, Session und Bereiche wie «seit 2024» auf Deutsch und Französisch, ohne zusätzlichen LLM-Aufruf. Gesetzte Filter haben Vorrang; die Ausgabe nennt, was erkannt wurde. Findet die Suche zur erkannten Person keine passenden Voten, sucht sie ohne Personenfilter. `--no-detect` schaltet die Erkennung für einen Aufruf ab, `QUERY_DETECTION=false` in `.env` ganz. Jeder Treffer zeigt die Dokument-ID im Goldset-Format (`transcript:418982`), die Scores, Redner und Fraktion bzw. Geschäftsnummer, Rat, Datum, einen Ausschnitt und den Link auf parlament.ch.

### Fragen stellen

```bash
docker compose run --rm app parlrag ask "Was sagte Bundesrat Rösti zum Kühlwasser der Kernkraftwerke?"
docker compose run --rm app parlrag ask "Qu'a dit le Conseil fédéral sur la 13e rente AVS ?" --council SR
docker compose run --rm app parlrag ask "Was sagte Tamara Funiciello 2025?"   # Frage ohne Thema: Themenliste
uv run parlrag ask "Frage" --json        # lokal, z. B. mit LLM_BACKEND=claude-code (siehe «Zugang zum LLM»)
```

Die Antwort kommt in der Sprache der Frage. Jede Aussage ist mit [n] belegt, darunter stehen die zitierten Quellen mit Redner, Fraktion, Rat, Datum, Geschäftsnummer, Ausschnitt und Link auf parlament.ch. Die Filter sind dieselben wie bei `search`. Reichen die Quellen nicht, erscheint statt einer Antwort ein klarer Hinweis samt Grund (keine Treffer, Similarity unter `ANSWER_MIN_SIMILARITY` oder Einschätzung des Modells). Liegt der Zeitraum ganz ausserhalb der Daten («Was sagte Funiciello 2018?»), nennt der Hinweis den abgedeckten Zeitraum, ohne Suche und ohne LLM-Aufruf.

Nennt eine Frage eine Person, aber kein Thema («Was sagte Tamara Funiciello 2025?», «Qu'a dit Céline Amaudruz en 2024 ?»), antwortet `ask` mit den Themen, zu denen die Person im Zeitraum gesprochen hat: eine Tabelle mit Geschäftsnummer, Rat, Datum, Zahl der Voten und Titel in der Sprache der Frage, die häufigsten zuerst, höchstens 15 Themen. Die Liste kommt direkt aus der Datenbank, ohne Suche und ohne LLM-Aufruf. Ob eine Frage ein Thema hat, entscheiden Regeln: Bleibt nach Person, Funktion, Zeitangabe, Fragewörtern und Verben des Sagens kein inhaltliches Wort übrig, hat sie keines. «Was sagte Funiciello 2025 zum Stalking?» läuft wie bisher. Hat die Person im Zeitraum nicht gesprochen, nennt die Antwort den Zeitraum ihrer Voten im Korpus. Die letzten Zeilen zeigen Modell, Tokens, Kosten und die Zeiten für Suche und LLM. Im Container braucht `ask` einen `ANTHROPIC_API_KEY`.

### API

Die API läuft im Container auf `127.0.0.1:8000`. Die Dokumentation der Schnittstelle liegt unter `http://127.0.0.1:8000/docs`.

```bash
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json"   -d '{"question": "Was sagte Bundesrat Rösti zum Kühlwasser der Kernkraftwerke?", "filters": {"council": "NR"}}'
```

Die Antwort enthält `answer` mit den Belegen [n], `sources` (pro Nummer Dokument-ID, Redner, Fraktion, Kanton, Rat, Datum, Geschäftsnummern, Abschnitt, Ausschnitt und Link), `insufficient_context` mit Grund (`no_hits`, `low_similarity`, `model` oder `out_of_range`) und `usage` (Modell, Input- und Output-Tokens, Kosten in USD, Dauer der Anfrage). Dazu kommen `filters` (`applied`: die Filter der Suche, `detected`: welche davon aus der Frage erkannt wurden), `coverage` (erstes und letztes Datum der Voten, `partial`, wenn der Zeitraum darüber hinausgeht), `speaker_candidates` bei einem mehrdeutigen Namen und `retried_without` nach einer Suche ohne erkannte Person. Mit `"detect": false` in der Anfrage bleibt die Erkennung aus. Bei einer Frage ohne Thema ist `answer_type` gleich `topics` (sonst `answer`): `topics` enthält die Themen (`business_number`, `title`, `councils`, `first_date`, `last_date`, `votes`, `url` des neuesten Votums), dazu `total_topics`, `total_votes` und, falls die Person im Zeitraum nicht gesprochen hat, `speaker_span`; `answer` enthält dieselbe Liste als Text, damit ältere Clients weiter funktionieren. Die Filter sind dieselben wie bei `search`. Fehlt der API-Key oder ist das LLM nicht erreichbar, antwortet die API mit 503 und einer Meldung, bei einer ungültigen Antwort des Modells mit 502, bei einer Ablehnung durch das Modell mit 422. Jede Antwort trägt den Header `X-Request-ID`, jeder Fehler zusätzlich einen Code im Header `X-Error-Code` (`llm_unavailable`, `model_output`, `model_refused`, in der Demo `rate_limit`, `daily_budget` und `unavailable`); daraus formuliert die Web-UI die Meldung auf Deutsch oder Französisch. Pro Anfrage schreibt die API eine Logzeile `ask_request` mit Tokens, Kosten und Dauer, ohne den Wortlaut der Frage.

`GET /speakers` liefert alle Personen mit Voten (Name, jüngste Fraktion, Kanton und Rat, `federal_council`, Zahl der Voten), alphabetisch und mit `Cache-Control: max-age=600`. Der Name ist der Wert für den Filter `speaker` (`"filters": {"speaker": "Funiciello Tamara"}`).

### MCP-Server

Für Agenten bietet der Service `app` einen [MCP-Server](https://modelcontextprotocol.io) unter **http://127.0.0.1:8000/mcp** (Streamable HTTP). Alle Tools lesen nur und rufen kein LLM auf; sie liefern Quellen im Wortlaut statt fertiger Antworten. Genutzt wird er vom Multi-Agent-System Weibel, das daraus Briefings für Termine im Bundeshaus erstellt.

| Tool | Zweck |
|---|---|
| `search_debates` | Suche wie `parlrag search --no-detect`: `query` und die Filter `council`, `date_from`, `date_to`, `parl_group`, `speaker`, `limit` (1–30). Treffer mit Dokument-ID, Sprache, Redner, Fraktion, Rat, Datum, Geschäftsnummern, Ausschnitt und Link; dazu der abgedeckte Zeitraum und `out_of_range`. |
| `get_document` | Volltext und Metadaten zu einer Dokument-ID (`transcript:<id>` oder `business:<id>`), wahlweise in `de` oder `fr`. |
| `get_business` | Geschäft zu einer Nummer wie `25.3906`: Titel, Text, Debattendaten und Räte, dazu alle Voten zum Geschäft (ohne Text, je Votum eine Sprache). |

```bash
npx @modelcontextprotocol/inspector     # Transport "Streamable HTTP", URL http://127.0.0.1:8000/mcp
```

Aus einem anderen Container ist der Server über `http://host.docker.internal:8000/mcp` erreichbar. Zum Schutz vor DNS-Rebinding nimmt er nur die Hosts aus `MCP_ALLOWED_HOSTS` an (Standard: `127.0.0.1`, `localhost`, `[::1]` und `host.docker.internal`, jeweils mit beliebigem Port). `MCP_ENABLED=false` schaltet ihn ab; in der öffentlichen Demo ist er aus. Spec und Entscheide: [`specs/004-mcp-server/`](specs/004-mcp-server/spec.md).

### Web-UI

Die Oberfläche (http://127.0.0.1:8090) zeigt Frage mit Beispielen, aufklappbare Filter (Person, Rat, Fraktion, Zeitraum), die Antwort mit klickbaren Zitat-Marken und die Quellen mit Redner, Rat, Datum, Geschäftsnummer, Ausschnitt und Link auf parlament.ch, dazu Datenquelle und Lizenz.

- **Kopfzeile:** Logo, Knopf «So funktioniert's» (Datenquelle, Vorgehen, Grenzen, Datenschutz), Umschalter DE/FR und Darstellung (Hell, Dunkel, wie System). Beide Einstellungen bleiben im Browser gespeichert; ohne Wahl gelten Sprache und Farbschema des Systems.
- **Person und Zeitraum:** Was aus der Frage erkannt wurde, steht über der Antwort («Gesucht in: Voten von Rösti Albert · 2025») und lässt sich mit einem Klick entfernen; dann fragt die Seite ohne Erkennung neu. Bei einem mehrdeutigen Namen bietet sie die Personen zur Auswahl an. Liegt der Zeitraum ausserhalb der Daten, nennt sie den abgedeckten Zeitraum. Das Feld «Person» in den Filtern schlägt beim Tippen Personen mit Voten vor (per Tastatur bedienbar, Akzente egal).
- **Themen einer Person:** Nennt die Frage eine Person, aber kein Thema («Was sagte Tamara Funiciello 2025?»), zeigt die Seite statt einer Antwort die Themen, zu denen die Person im Zeitraum gesprochen hat, direkt aus der Datenbank und ohne KI. Ein Klick auf ein Thema fragt «Was sagte Tamara Funiciello zu «…»?» mit Person und Zeitraum als Filter; «Zurück zu den Themen» führt wieder zur Liste. Hat die Person im Zeitraum nicht gesprochen, nennt die Seite den Zeitraum ihrer Voten.
- **Sprache:** Die Oberfläche spricht Deutsch oder Französisch, auch die Meldungen der API (über den Fehlercode). Die Antwort kommt immer in der Sprache der Frage.
- **Erscheinungsbild:** Farben aus dem Logo, eigenständig und ohne Anlehnung an Behördenseiten; der Hinweis «Privates Projekt – keine amtliche Veröffentlichung» steht gleich unter der Kopfzeile. Schriften (Inter, Plus Jakarta Sans) liefert der Server selbst aus, ohne Anfragen an Dritte.
- **Barrierefreiheit:** Kontraste nach WCAG 2.2 AA in beiden Modi, vollständig per Tastatur bedienbar, Rücksicht auf «Bewegung reduzieren». Gemessen mit Lighthouse (mobil, hell und dunkel je 100 in allen vier Kategorien) und mit axe in den Tests.

Spec, Entwürfe und Entscheide zum Redesign: [`specs/002-redesign/`](specs/002-redesign/spec.md); zu Person und Zeitraum: [`specs/003-person-und-zeitraum/`](specs/003-person-und-zeitraum/spec.md); zu den Themen einer Person: [`specs/005-daten-ab-2019-und-themen/`](specs/005-daten-ab-2019-und-themen/spec.md).

## Evals

Das Goldset [`evals/datasets/golden.jsonl`](evals/datasets/golden.jsonl) enthält 65 Fragen mit den erwarteten Quellen (Goldset v2): 40 beantwortbare auf Deutsch, 10 auf Französisch, 10 unbeantwortbare und 5 wertende; davon 10 sprachübergreifend, 8 mit Filter und 23 auf dem Teilkorpus Herbstsession 2026. Die Smoke-Suite (15 Fragen) ist seit v1 unverändert, damit ihre Läufe vergleichbar bleiben. Claude hat die Fragen aus dem Korpus vorgeschlagen, Sandro hat jede Frage geprüft. Schema, Tags und Regeln stehen in [`evals/datasets/README.md`](evals/datasets/README.md).

Die Evals laufen nur lokal mit uv, nicht im Container. So steht der Git-SHA zur Verfügung. Die Datenbank läuft dabei im Container:

```bash
uv run parlrag eval --suite smoke                  # 15 Fragen, Standard-Suchart (vector)
uv run parlrag eval --suite full --mode fulltext   # alle Fragen, nur Volltext
uv run parlrag eval --suite full --compare evals/results/<lauf>.json
uv run parlrag eval --suite smoke --answers        # mit Antworten und Judge (LLM-Aufrufe)
uv run parlrag eval --suite full --tag teilkorpus --label c300   # nur ein Teilset, Variante im Dateinamen
```

Gemessen werden Recall@5, @10 und @20 sowie MRR@10, auf Dokumenten statt Chunks. Dazu kommt die Suchdauer p50/p95, jeweils insgesamt und pro Teilset (`de`, `fr`, `crosslingual`, `filter`, `teilkorpus`, `wertend`). Jeder Lauf schreibt `evals/results/<datum>_<sha>_<suite>-<modus>.json` mit Konfiguration und Korpus-Stand, dazu eine Markdown-Zusammenfassung; Tag, Reranker, Label und Antworten ergänzen den Namen (z. B. `…_smoke-vector-sonnet-medium-answers.json`). Die Ausgabe zeigt pro Metrik die Differenz zum letzten Lauf gleicher Art und listet die Fragen, deren erwartete Quellen nicht unter den Top 10 liegen. Dazu kommt die Wirkung der Schwelle für «keine ausreichende Grundlage» (`ANSWER_MIN_SIMILARITY`): wie viele unbeantwortbare Fragen sie ohne LLM abfängt und wie viele beantwortbare sie fälschlich abweist.

Mit `--answers` erzeugt der Lauf zusätzlich für jede Frage eine Antwort (wie `parlrag ask`) und lässt sie von einem Judge-Modell (`JUDGE_MODEL`, Standard Sonnet 5.5) bewerten. Ausgewiesen werden Zitiergenauigkeit, Faithfulness, Ablehnungsquote bei unbeantwortbaren Fragen, falsche Ablehnungen, Neutralität bei wertenden Fragen, Antwortsprache, Antwortzeit p50/p95 und Kosten pro Frage. Für Fragen ohne Thema (Tag `ohne-thema`) zählt, ob sie als Themenliste ohne LLM-Aufruf beantwortet werden und ob die erwarteten Geschäfte in der Liste stehen; sie laufen nicht durch das Retrieval und nicht durch den Judge (`uv run parlrag eval --suite full --tag ohne-thema --answers` kostet nichts). Bricht ein Lauf ab (z. B. am Limit des Abos), setzt `--resume <lauf>.json` ihn fort.

**Experiment-Datenbanken nachbauen** (Task 6.1b; Datenbank im Container, Evals lokal, Indexieren rund 1,5 bis 2 Stunden pro Variante auf der CPU):

```bash
scripts/experiment_db.sh parlrag_exp_base chunks      # Teilkorpus samt Chunks aus der Hauptdatenbank
scripts/experiment_db.sh parlrag_exp_c300             # nur die Dokumente, danach indexieren
docker compose run --rm -e POSTGRES_DB=parlrag_exp_c300 -e CHUNK_TARGET_TOKENS=300 app parlrag index
POSTGRES_DB=parlrag_exp_c300 CHUNK_TARGET_TOKENS=300 uv run parlrag eval --suite full --tag teilkorpus --label c300
```

## Öffentliche Demo betreiben

Die Demo läuft mit denselben Compose-Dateien wie lokal, ergänzt um [`docker-compose.prod.yml`](docker-compose.prod.yml). Caddy ist der einzige öffentliche Service und sorgt für HTTPS; die Antworten kommen von Claude Haiku 5.5 über einen API-Key. Sie läuft unter [frag-das-parlament.duckdns.org](https://frag-das-parlament.duckdns.org) auf einem VPS bei netcup (8 GB RAM); die Domain ist eine kostenlose Subdomain von DuckDNS. Zwei Grenzen schützen vor Missbrauch und Kosten:

- **Kostendeckel:** 5 USD pro Kalendermonat, verteilt auf die Tage. Jeden Tag steht der Rest des Monatsbudgets geteilt durch die verbleibenden Tage zur Verfügung, am Monatsanfang also rund 100 Fragen. Ist das Tagesbudget aufgebraucht, antwortet die API bis Mitternacht (UTC) mit 429 und einem Hinweis. Die Ausgaben stehen in der Tabelle `api_usage`.
- **Rate-Limit:** 10 Fragen pro Stunde und IP-Adresse. Die Adressen bleiben nur im Arbeitsspeicher.

Lokal sind beide Grenzen aus (`DEMO_MONTHLY_BUDGET_USD=0`, `RATE_LIMIT_PER_HOUR=0`). Die Datenbank kommt als Dump auf den Server (`scripts/db_transfer.sh`, rund 600 MB), statt dort rund 42 Stunden neu zu indexieren. Server, Konfiguration, Datenübertragung und Betrieb beschreibt [`docs/deployment.md`](docs/deployment.md).

## Lokale Entwicklung mit uv

Voraussetzung: [uv](https://docs.astral.sh/uv/). Python 3.12 installiert uv bei Bedarf selbst. Die Datenbank läuft auch dann im Container.

```bash
uv sync                           # Abhängigkeiten installieren
docker compose up -d db           # nur die Datenbank
uv run alembic upgrade head       # Schema migrieren
uv run pytest                     # Tests (DB-Tests nutzen eine eigene Datenbank parlrag_test)
uv run ruff check . && uv run ruff format --check .
uv run mypy src tests
uv run uvicorn parlrag.api.main:app --reload   # API lokal
```

Blockiert eine Windows-Richtlinie die Programmdateien in `.venv` (z. B. die intelligente App-Steuerung), laufen die Werkzeuge auch als Modul: `uv run python -m pytest`, `uv run python -m mypy src tests`.

### Zugang zum LLM

Für die Antworten nutzt die Anwendung Claude. Es gibt zwei Wege, gewählt über `LLM_BACKEND` in `.env`:

| `LLM_BACKEND` | Zugang | Wo | Kosten |
|---|---|---|---|
| `api` (Standard) | `ANTHROPIC_API_KEY` von [platform.claude.com](https://platform.claude.com) | überall, auch im Container und für die Demo | nach Verbrauch |
| `claude-code` | eigenes Claude-Abo über die installierte [Claude-Code-CLI](https://code.claude.com) (`claude` einmal starten und anmelden) | nur lokal mit uv | im Abo enthalten, mit dessen Limits |

`ANTHROPIC_MODEL` und `ANTHROPIC_EFFORT` gelten für beide Wege (Standard: `claude-sonnet-5-5` mit `medium`). Für günstige Versuche von Hand reicht `ANTHROPIC_MODEL=claude-haiku-5-5`.

Das Abo ist nur für die eigene Nutzung gedacht. Anthropic erlaubt nicht, andere Personen über ein Abo zu bedienen oder ein claude.ai-Login in einer eigenen Anwendung anzubieten. Eine öffentliche Demo läuft deshalb immer mit `api`. Beim Abo sind die ausgewiesenen Kosten eine Schätzung von Claude Code und werden nicht verrechnet. Die Latenz enthält zusätzlich den Start der CLI (rund 1,5 s).

### Web-UI (Entwicklung)

Voraussetzung: [Node.js](https://nodejs.org/) 24. Die API muss laufen (Container oder `uv run uvicorn parlrag.api.main:app`).

```bash
cd web
npm install
npm run dev          # http://127.0.0.1:5173, leitet /api an http://127.0.0.1:8000 weiter
npm test             # Vitest
npm run build        # Typprüfung und Build nach web/dist
```

Die Web-Tests prüfen neben den Funktionen auch Barrierefreiheit (axe in allen Zuständen, auf Deutsch und Französisch), die Kontraste der Farb-Tokens, die Tastaturreihenfolge und dass beide Wörterbücher dieselben Texte haben. Logo und Icons entstehen aus den Originalen in [`docs/design/`](docs/design/README.md).

Eine andere API-Adresse setzt `API_TARGET`, z. B. `API_TARGET=http://127.0.0.1:8011 npm run dev`. Im Container liefert der Service `web` die gebaute App über nginx aus (http://127.0.0.1:8090).

**Mit dem eigenen Claude-Abo testen** (nur lokal, ohne API-Key, AK-6.3): Die API läuft dann nicht im Container, sondern lokal und ruft das Modell über die Claude-Code-CLI auf (Haiku 5.5, `LLM_BACKEND=claude-code`). Voraussetzungen wie für die Evals: `uv sync`, `cd web; npm install`, Claude Code angemeldet. Ein Befehl erledigt alles:

```powershell
.\scripts\dev-up.ps1              # Datenbank an, Container app und web aus, API :8000 und Web-UI :5173
```

Es prüft zuerst Docker, Node.js, Claude Code, `.venv`, `web/node_modules` und den Port der Web-UI und bricht ab, bevor es etwas ändert. Ctrl+C beendet API und Web-UI; die Datenbank läuft weiter. Optionen: `-WebPort 5180`, `-Port 8011`, `-Model claude-sonnet-5-5`. Danach wieder mit API-Key im Container: `docker compose up -d`.

Dasselbe von Hand, in zwei Terminals:

```powershell
docker compose up -d db
docker compose stop app web       # Port 8000 freigeben
.\scripts\dev-api.ps1             # API mit Claude-Abo auf http://127.0.0.1:8000
cd web; npm run dev               # zweites Terminal: http://127.0.0.1:5173
```

Das Skript nimmt den Interpreter aus `.venv\pyvenv.cfg` statt `uv run`, damit es auch läuft, wenn Windows `.venv\Scripts\python.exe` sperrt. Ohne den Container zu stoppen geht es auf einem anderen Port: `.\scripts\dev-api.ps1 -Port 8011` und `$env:API_TARGET="http://127.0.0.1:8011"; npm run dev`. Ein anderes Modell wählt `-Model claude-sonnet-5-5`.

## Datenquelle und Lizenz

- Daten: Quelle Parlamentsdienste der Bundesversammlung, Bern. Open Data über den Webservice [ws.parlament.ch](https://ws.parlament.ch/odata.svc/) (Amtliches Bulletin, Curia Vista), Sessionen bis 2. Oktober 2026, heruntergeladen am 12. und 13. November 2026. Es gelten die [Nutzungsbedingungen der Parlamentsdienste](https://www.parlament.ch/de/%C3%BCber-das-parlament/fakten-und-zahlen/open-data-web-services): Quelle nennen, keinen Eindruck einer amtlichen Veröffentlichung erwecken, die Daten inhaltlich nicht verändern und das Datum des Downloads angeben. Dieses Projekt ist keine amtliche Veröffentlichung.
- Embedding-Modell: [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3), MIT-Lizenz.
- Code: [MIT-Lizenz](LICENSE).

## Arbeitsweise

Das Projekt folgt **Spec-driven Development**. Die Quelle der Wahrheit liegt in [`specs/001-frag-das-parlament/`](specs/001-frag-das-parlament/):

- [`spec.md`](specs/001-frag-das-parlament/spec.md): Was und Warum, User Stories mit Akzeptanzkriterien, Qualitätsziele, Nicht-Ziele, offene Fragen
- [`plan.md`](specs/001-frag-das-parlament/plan.md): Architektur, Stack, Datenmodell, Eval-Konzept und das Entscheidungsprotokoll
- [`tasks.md`](specs/001-frag-das-parlament/tasks.md): Umsetzungsschritte mit Checkboxen

Spec 001 beschreibt das MVP. Die zweite Etappe, das Redesign der Web-UI mit Dark Mode, französischer Oberfläche und Handy-Layout, steht in [`specs/002-redesign/`](specs/002-redesign/spec.md), samt drei Designentwürfen, aus denen Variante A gewählt wurde. Umgesetzt sind ausserdem [`specs/003-person-und-zeitraum/`](specs/003-person-und-zeitraum/spec.md) (Person und Zeitraum aus der Frage, Filter «Person», Hinweis ausserhalb des Datenbestands) und [`specs/004-mcp-server/`](specs/004-mcp-server/spec.md) (MCP-Server für Agenten). Ebenso [`specs/005-daten-ab-2019-und-themen/`](specs/005-daten-ab-2019-und-themen/spec.md): Daten ab der Wintersession 2019 und eine Liste der Themen, wenn eine Frage eine Person, aber kein Thema nennt.

Der Ablauf pro Task:

1. Den Task in `tasks.md` lesen, die betroffenen Akzeptanzkriterien zusammenfassen und einen Plan zur Freigabe vorlegen.
2. Auf einem eigenen Branch umsetzen, mit Tests für die Akzeptanzkriterien. Betrifft der Task Chunking, Retrieval, Prompts oder das Modell, gehört ein Eval-Lauf dazu.
3. Abweichungen vom Plan zuerst im Entscheidungsprotokoll festhalten, dann umsetzen. Ideen ausserhalb der Spec kommen unter «Offene Fragen».
4. Pull Request mit Beschreibung, Testergebnis und Eval-Ergebnis; gemergt wird erst nach grüner CI.

Der Ablauf ist als Befehl [`/next-task`](.claude/commands/next-task.md) für [Claude Code](https://code.claude.com) festgehalten, die Regeln für den Assistenten in [`CLAUDE.md`](CLAUDE.md). Code, Tests und Dokumentation sind mit Claude Code als Pair-Programmer entstanden. Sandro hat jeden Plan freigegeben, jede Frage des Goldsets geprüft, jeden Pull Request gereviewt und gemergt. Wo Claude selbst geprüft hat, etwa beim Judge, ist das als solches ausgewiesen.
