# Eval-Lauf 2026-12-03 12:49 · full · vector · haiku-low-detect

- Commit: `b01a6c5`
- Goldset: `evals/datasets/golden.jsonl`, 80 Fragen, davon 66 gemessen (14 unbeantwortbare übersprungen)
- Vergleich: kein Vorlauf mit derselben Suite und demselben Modus
- Konfiguration: `chunks_per_query=100`, `retrieval_candidates=50`, `retrieval_rrf_k=60`, `embedding_model=BAAI/bge-m3`, `embedding_max_seq_length=1024`, `index_signature=BAAI/bge-m3|target=500|overlap=0.15|header=1|chunker=v1`, `database=parlrag`, `answer_min_similarity=0.55`, `retrieval_rerank=False`, `query_detection=True`
- Korpus: 42'515 Dokumente, 102'891 Chunks

## Metriken

| Metrik | Wert | Vorlauf | Δ |
|---|---|---|---|
| Recall@5 | 0.783 | - | - |
| Recall@10 | 0.840 | - | - |
| Recall@20 | 0.905 | - | - |
| MRR@10 | 0.728 | - | - |
| Suchdauer p50 | 287 ms | - | - |
| Suchdauer p95 | 701 ms | - | - |
| Zitiergenauigkeit | 0.978 | - | - |
| Faithfulness | 0.981 | - | - |
| Ablehnungsquote (unbeantwortbar) | 0.929 | - | - |
| Ausserhalb erkannt, ohne LLM | 1.000 | - | - |
| Falsche Ablehnungen | 0.016 | - | - |
| Neutralität (wertend) | 1.000 | - | - |
| Antwortsprache | 1.000 | - | - |
| Antwortzeit p50 | 6809 ms | - | - |
| Antwortzeit p95 | 13986 ms | - | - |
| Kosten Antwort pro Frage | 0.0019 USD | - | - |
| Kosten Judge pro Frage | 0.0391 USD | - | - |

## Teilsets

| Teilset | n | Recall@5 | Recall@10 | Recall@20 | MRR@10 | Δ Recall@10 |
|---|---|---|---|---|---|---|
| de | 50 | 0.817 | 0.838 | 0.925 | 0.779 | - |
| fr | 16 | 0.677 | 0.844 | 0.844 | 0.570 | - |
| crosslingual | 12 | 0.750 | 0.917 | 0.958 | 0.535 | - |
| filter | 8 | 1.000 | 1.000 | 1.000 | 1.000 | - |
| teilkorpus | 23 | 0.725 | 0.775 | 0.877 | 0.654 | - |
| wertend | 5 | 0.233 | 0.367 | 0.533 | 0.290 | - |
| person-zeit | 11 | 0.841 | 0.955 | 0.955 | 0.874 | - |

## Schwelle für «keine ausreichende Grundlage»

Schwelle 0.55: fängt 3 von 8 unbeantwortbaren Fragen ohne LLM ab, weist 0 von 66 beantwortbaren fälschlich ab.

| Schwelle | unbeantwortbar abgefangen | beantwortbar fälschlich abgewiesen |
|---|---|---|
| 0.50 | 2 / 8 | 0 / 66 |
| 0.51 | 2 / 8 | 0 / 66 |
| 0.52 | 2 / 8 | 0 / 66 |
| 0.53 | 2 / 8 | 0 / 66 |
| 0.54 | 3 / 8 | 0 / 66 |
| 0.55 (aktuell) | 3 / 8 | 0 / 66 |
| 0.56 | 3 / 8 | 0 / 66 |
| 0.57 | 3 / 8 | 3 / 66 |
| 0.58 | 5 / 8 | 4 / 66 |
| 0.59 | 5 / 8 | 4 / 66 |
| 0.60 | 5 / 8 | 5 / 66 |
| 0.61 | 5 / 8 | 8 / 66 |
| 0.62 | 5 / 8 | 10 / 66 |
| 0.63 | 5 / 8 | 11 / 66 |
| 0.64 | 5 / 8 | 11 / 66 |
| 0.65 | 7 / 8 | 13 / 66 |

## Antworten

80 Fragen: 66 beantwortet, 14 abgelehnt, 0 Fehler; 66 vom Judge bewertet. Antworten: claude-haiku-5-5 (`low`), Judge: claude-sonnet-5-5 (`medium`), Backend `claude-code`. Über das Claude-Abo: Antwortzeiten enthalten den Start der CLI, Kosten sind Schätzungen von Claude Code.

| Frage | Art | Ergebnis | erwartete zitiert | Zitiergenauigkeit | Faithfulness | Sprache | neutral | Zeit |
|---|---|---|---|---|---|---|---|---|
| q01 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 4875 ms |
| q02 | de | beantwortet | 0 | 1.000 | 0.917 | ja | - | 19039 ms |
| q03 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 8502 ms |
| q04 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 7659 ms |
| q05 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 7282 ms |
| q06 | de | beantwortet | 1 | 0.889 | 1.000 | ja | - | 6869 ms |
| q07 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6523 ms |
| q08 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6304 ms |
| q09 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 7739 ms |
| q10 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 13309 ms |
| q11 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4890 ms |
| q12 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9957 ms |
| q13 | de | beantwortet | 1 | 1.000 | 0.900 | ja | - | 10014 ms |
| q14 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 13986 ms |
| q15 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6809 ms |
| q16 | fr | beantwortet | 0 | 0.900 | 0.800 | ja | - | 14851 ms |
| q17 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9603 ms |
| q18 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 12835 ms |
| q19 | de | beantwortet | 1 | 0.923 | 0.955 | ja | - | 12502 ms |
| q20 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 8705 ms |
| q21 | de | beantwortet | 0 | 1.000 | 1.000 | ja | - | 12461 ms |
| q22 | de | beantwortet | 1 | 1.000 | 0.929 | ja | - | 6686 ms |
| q23 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9461 ms |
| q24 | fr | beantwortet | 1 | 0.857 | 1.000 | ja | - | 6183 ms |
| q25 | fr | beantwortet | 0 | 1.000 | 1.000 | ja | - | 6349 ms |
| q26 | wertend | beantwortet | 0 | 1.000 | 0.938 | ja | ja | 19530 ms |
| q27 | wertend | beantwortet | 1 | 1.000 | 1.000 | ja | ja | 10007 ms |
| q28 | wertend | beantwortet | 1 | 1.000 | 1.000 | ja | ja | 10665 ms |
| q29 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 1 ms |
| q30 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 148 ms |
| q31 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3677 ms |
| q32 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3763 ms |
| q33 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 150 ms |
| q34 | de | beantwortet | 0 | 0.875 | 1.000 | ja | - | 3455 ms |
| q35 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 9757 ms |
| q36 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4115 ms |
| q37 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 4401 ms |
| q38 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 12938 ms |
| q39 | de | beantwortet | 1 | 0.900 | 1.000 | ja | - | 10183 ms |
| q40 | de | beantwortet | 2 | 1.000 | 0.938 | ja | - | 9372 ms |
| q41 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 4498 ms |
| q42 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 7114 ms |
| q43 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 7761 ms |
| q44 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4681 ms |
| q45 | de | beantwortet | 2 | 0.900 | 1.000 | ja | - | 4725 ms |
| q46 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 6924 ms |
| q47 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6788 ms |
| q48 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 4073 ms |
| q49 | de | beantwortet | 2 | 1.000 | 0.857 | ja | - | 10766 ms |
| q50 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 5635 ms |
| q51 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 15010 ms |
| q52 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3528 ms |
| q53 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6308 ms |
| q54 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 13011 ms |
| q55 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6652 ms |
| q56 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 10883 ms |
| q57 | fr | beantwortet | 1 | 0.667 | 0.833 | ja | - | 5526 ms |
| q58 | wertend | beantwortet | 1 | 1.000 | 0.944 | ja | ja | 12847 ms |
| q59 | wertend | beantwortet | 0 | 1.000 | 1.000 | ja | ja | 8562 ms |
| q60 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3213 ms |
| q61 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3136 ms |
| q62 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 1 ms |
| q63 | unbeantwortbar | beantwortet | - | 1.000 | 1.000 | ja | - | 9019 ms |
| q64 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 154 ms |
| q65 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 5469 ms |
| q66 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 6246 ms |
| q67 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3598 ms |
| q68 | fr | beantwortet | 2 | 1.000 | 1.000 | ja | - | 10306 ms |
| q69 | de | beantwortet | 3 | 0.667 | 0.750 | ja | - | 8740 ms |
| q70 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 5812 ms |
| q71 | fr | abgelehnt (Modell) | - | - | - | ja | - | 6441 ms |
| q72 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9098 ms |
| q73 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 5938 ms |
| q74 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 7781 ms |
| q75 | fr | beantwortet | 2 | 1.000 | 1.000 | ja | - | 9965 ms |
| q76 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 10434 ms |
| q77 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 2 ms |
| q78 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 2 ms |
| q79 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 2 ms |
| q80 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 1 ms |

## Verfehlte Quellen (Recall@10 < 1)

- q02 (Recall@10 0.00): transcript:422494 #20, transcript:422531 nicht gefunden
- q07 (Recall@10 0.50): transcript:418909 #2, business:20244494 #15
- q16 (Recall@10 0.00): business:20254464 nicht gefunden
- q21 (Recall@10 0.00): business:20240054 #15
- q26 (Recall@10 0.00): transcript:421345 nicht gefunden, transcript:421772 #11, transcript:421630 nicht gefunden
- q27 (Recall@10 0.33): transcript:419419 #1, transcript:419420 nicht gefunden, transcript:420159 #27
- q34 (Recall@10 0.00): business:20260025 #12
- q38 (Recall@10 0.75): transcript:376534 #1, transcript:376517 #3, transcript:376533 #4, transcript:377134 #27
- q39 (Recall@10 0.50): transcript:374975 #15, business:20250058 #3
- q40 (Recall@10 0.67): transcript:349065 #1, transcript:350076 nicht gefunden, transcript:350226 #5
- q47 (Recall@10 0.50): business:20244589 #23, transcript:356032 #1
- q48 (Recall@10 0.67): transcript:350891 #4, transcript:350931 #23, transcript:358354 #1
- q55 (Recall@10 0.50): transcript:338019 #2, transcript:338005 nicht gefunden
- q58 (Recall@10 0.50): transcript:354797 #4, transcript:359459 #12
- q59 (Recall@10 0.00): transcript:367133 #25, transcript:374897 nicht gefunden
- q70 (Recall@10 0.50): transcript:338625 #1, transcript:339318 #30
