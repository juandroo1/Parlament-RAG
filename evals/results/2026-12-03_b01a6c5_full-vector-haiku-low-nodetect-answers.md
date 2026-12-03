# Eval-Lauf 2026-12-03 13:05 · full · vector · haiku-low-nodetect

- Commit: `b01a6c5` (mit ungecommitteten Änderungen)
- Goldset: `evals/datasets/golden.jsonl`, 80 Fragen, davon 66 gemessen (14 unbeantwortbare übersprungen)
- Vergleich: kein Vorlauf mit derselben Suite und demselben Modus
- Konfiguration: `chunks_per_query=100`, `retrieval_candidates=50`, `retrieval_rrf_k=60`, `embedding_model=BAAI/bge-m3`, `embedding_max_seq_length=1024`, `index_signature=BAAI/bge-m3|target=500|overlap=0.15|header=1|chunker=v1`, `database=parlrag`, `answer_min_similarity=0.55`, `retrieval_rerank=False`, `query_detection=False`
- Korpus: 42'515 Dokumente, 102'891 Chunks

## Metriken

| Metrik | Wert | Vorlauf | Δ |
|---|---|---|---|
| Recall@5 | 0.658 | - | - |
| Recall@10 | 0.770 | - | - |
| Recall@20 | 0.871 | - | - |
| MRR@10 | 0.611 | - | - |
| Suchdauer p50 | 193 ms | - | - |
| Suchdauer p95 | 439 ms | - | - |
| Zitiergenauigkeit | 0.969 | - | - |
| Faithfulness | 0.980 | - | - |
| Ablehnungsquote (unbeantwortbar) | 0.929 | - | - |
| Ausserhalb erkannt, ohne LLM | 0.000 | - | - |
| Falsche Ablehnungen | 0.033 | - | - |
| Neutralität (wertend) | 1.000 | - | - |
| Antwortsprache | 0.988 | - | - |
| Antwortzeit p50 | 6445 ms | - | - |
| Antwortzeit p95 | 11344 ms | - | - |
| Kosten Antwort pro Frage | 0.0014 USD | - | - |
| Kosten Judge pro Frage | 0.0396 USD | - | - |

## Teilsets

| Teilset | n | Recall@5 | Recall@10 | Recall@20 | MRR@10 | Δ Recall@10 |
|---|---|---|---|---|---|---|
| de | 50 | 0.732 | 0.817 | 0.920 | 0.693 | - |
| fr | 16 | 0.427 | 0.625 | 0.719 | 0.352 | - |
| crosslingual | 12 | 0.333 | 0.667 | 0.792 | 0.215 | - |
| filter | 8 | 1.000 | 1.000 | 1.000 | 0.938 | - |
| teilkorpus | 23 | 0.580 | 0.732 | 0.877 | 0.538 | - |
| wertend | 5 | 0.233 | 0.367 | 0.533 | 0.290 | - |
| person-zeit | 11 | 0.591 | 0.750 | 0.841 | 0.617 | - |

## Schwelle für «keine ausreichende Grundlage»

Schwelle 0.55: fängt 3 von 14 unbeantwortbaren Fragen ohne LLM ab, weist 0 von 66 beantwortbaren fälschlich ab.

| Schwelle | unbeantwortbar abgefangen | beantwortbar fälschlich abgewiesen |
|---|---|---|
| 0.50 | 2 / 14 | 0 / 66 |
| 0.51 | 2 / 14 | 0 / 66 |
| 0.52 | 2 / 14 | 0 / 66 |
| 0.53 | 2 / 14 | 0 / 66 |
| 0.54 | 3 / 14 | 0 / 66 |
| 0.55 (aktuell) | 3 / 14 | 0 / 66 |
| 0.56 | 3 / 14 | 0 / 66 |
| 0.57 | 3 / 14 | 1 / 66 |
| 0.58 | 4 / 14 | 1 / 66 |
| 0.59 | 4 / 14 | 3 / 66 |
| 0.60 | 6 / 14 | 3 / 66 |
| 0.61 | 7 / 14 | 5 / 66 |
| 0.62 | 7 / 14 | 5 / 66 |
| 0.63 | 7 / 14 | 6 / 66 |
| 0.64 | 7 / 14 | 7 / 66 |
| 0.65 | 11 / 14 | 9 / 66 |

## Antworten

80 Fragen: 65 beantwortet, 15 abgelehnt, 0 Fehler; 65 vom Judge bewertet. Antworten: claude-haiku-5-5 (`low`), Judge: claude-sonnet-5-5 (`medium`), Backend `claude-code`. Über das Claude-Abo: Antwortzeiten enthalten den Start der CLI, Kosten sind Schätzungen von Claude Code.

| Frage | Art | Ergebnis | erwartete zitiert | Zitiergenauigkeit | Faithfulness | Sprache | neutral | Zeit |
|---|---|---|---|---|---|---|---|---|
| q01 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 6249 ms |
| q02 | de | beantwortet | 0 | 1.000 | 0.917 | ja | - | 8671 ms |
| q03 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4232 ms |
| q04 | fr | beantwortet | 0 | 1.000 | 1.000 | ja | - | 6116 ms |
| q05 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 6764 ms |
| q06 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3810 ms |
| q07 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4143 ms |
| q08 | de | beantwortet | 1 | 1.000 | 0.917 | ja | - | 7063 ms |
| q09 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 8461 ms |
| q10 | de | beantwortet | 0 | 1.000 | 1.000 | ja | - | 6629 ms |
| q11 | de | beantwortet | 1 | 0.900 | 1.000 | ja | - | 5217 ms |
| q12 | fr | beantwortet | 1 | 1.000 | 1.000 | nein | - | 7555 ms |
| q13 | de | beantwortet | 1 | 1.000 | 0.917 | ja | - | 9096 ms |
| q14 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 7628 ms |
| q15 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9107 ms |
| q16 | fr | beantwortet | 0 | 1.000 | 1.000 | ja | - | 13441 ms |
| q17 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6612 ms |
| q18 | de | beantwortet | 1 | 1.000 | 0.938 | ja | - | 14755 ms |
| q19 | de | beantwortet | 0 | 0.750 | 0.875 | ja | - | 4382 ms |
| q20 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6717 ms |
| q21 | de | beantwortet | 0 | 1.000 | 1.000 | ja | - | 10225 ms |
| q22 | de | beantwortet | 1 | 0.929 | 0.944 | ja | - | 10742 ms |
| q23 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4339 ms |
| q24 | fr | beantwortet | 1 | 0.857 | 1.000 | ja | - | 9941 ms |
| q25 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 8585 ms |
| q26 | wertend | beantwortet | 0 | 0.875 | 0.944 | ja | ja | 10357 ms |
| q27 | wertend | beantwortet | 1 | 1.000 | 1.000 | ja | ja | 11344 ms |
| q28 | wertend | beantwortet | 1 | 1.000 | 0.917 | ja | ja | 9498 ms |
| q29 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3869 ms |
| q30 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 120 ms |
| q31 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3483 ms |
| q32 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3149 ms |
| q33 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 134 ms |
| q34 | de | beantwortet | 0 | 0.875 | 1.000 | ja | - | 5213 ms |
| q35 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 7902 ms |
| q36 | de | beantwortet | 1 | 0.833 | 1.000 | ja | - | 3875 ms |
| q37 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 6445 ms |
| q38 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 8917 ms |
| q39 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 14930 ms |
| q40 | de | beantwortet | 2 | 0.900 | 0.929 | ja | - | 4711 ms |
| q41 | de | beantwortet | 2 | 0.857 | 1.000 | ja | - | 4336 ms |
| q42 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 4286 ms |
| q43 | de | beantwortet | 1 | 0.833 | 0.833 | ja | - | 10364 ms |
| q44 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4428 ms |
| q45 | de | beantwortet | 2 | 0.875 | 1.000 | ja | - | 4746 ms |
| q46 | de | beantwortet | 2 | 1.000 | 0.929 | ja | - | 10350 ms |
| q47 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6303 ms |
| q48 | de | beantwortet | 1 | 0.800 | 0.900 | ja | - | 4042 ms |
| q49 | de | beantwortet | 0 | 1.000 | 1.000 | ja | - | 14723 ms |
| q50 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 6633 ms |
| q51 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 7964 ms |
| q52 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4768 ms |
| q53 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9518 ms |
| q54 | fr | beantwortet | 0 | 1.000 | 1.000 | ja | - | 6755 ms |
| q55 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 7808 ms |
| q56 | fr | beantwortet | 1 | 0.800 | 1.000 | ja | - | 8195 ms |
| q57 | fr | abgelehnt (Modell) | - | - | - | ja | - | 4437 ms |
| q58 | wertend | beantwortet | 1 | 1.000 | 1.000 | ja | ja | 9021 ms |
| q59 | wertend | beantwortet | 0 | 1.000 | 0.929 | ja | ja | 9899 ms |
| q60 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3585 ms |
| q61 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3361 ms |
| q62 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3920 ms |
| q63 | unbeantwortbar | beantwortet | - | 1.000 | 1.000 | ja | - | 6275 ms |
| q64 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 146 ms |
| q65 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 5158 ms |
| q66 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 4629 ms |
| q67 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4489 ms |
| q68 | fr | abgelehnt (Modell) | - | - | - | ja | - | 5473 ms |
| q69 | de | beantwortet | 2 | 0.900 | 1.000 | ja | - | 9119 ms |
| q70 | de | beantwortet | 0 | 1.000 | 1.000 | ja | - | 6627 ms |
| q71 | fr | beantwortet | 0 | 1.000 | 0.917 | ja | - | 7745 ms |
| q72 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9230 ms |
| q73 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4642 ms |
| q74 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 7757 ms |
| q75 | fr | beantwortet | 2 | 1.000 | 0.875 | ja | - | 5365 ms |
| q76 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 11199 ms |
| q77 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3455 ms |
| q78 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3619 ms |
| q79 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 3470 ms |
| q80 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 4199 ms |

## Verfehlte Quellen (Recall@10 < 1)

- q02 (Recall@10 0.00): transcript:422494 #20, transcript:422531 nicht gefunden
- q04 (Recall@10 0.00): transcript:422506 #11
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
- q48 (Recall@10 0.33): transcript:350891 #11, transcript:350931 nicht gefunden, transcript:358354 #1
- q55 (Recall@10 0.50): transcript:338019 #2, transcript:338005 nicht gefunden
- q57 (Recall@10 0.00): transcript:364190 #35
- q58 (Recall@10 0.50): transcript:354797 #4, transcript:359459 #12
- q59 (Recall@10 0.00): transcript:367133 #25, transcript:374897 nicht gefunden
- q68 (Recall@10 0.50): transcript:353634 #17, transcript:353642 #8
- q69 (Recall@10 0.75): transcript:356618 #10, transcript:356905 #35, transcript:374646 #2, transcript:376786 #1
- q70 (Recall@10 0.00): transcript:338625 #13, transcript:339318 nicht gefunden
- q71 (Recall@10 0.00): transcript:358497 nicht gefunden
