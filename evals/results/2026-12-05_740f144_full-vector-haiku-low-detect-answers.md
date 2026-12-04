# Eval-Lauf 2026-12-05 00:39 · full · vector · haiku-low-detect

- Commit: `740f144`
- Goldset: `evals/datasets/golden.jsonl`, 94 Fragen, davon 81 gemessen (13 unbeantwortbare übersprungen)
- Vergleich: `2026-12-03_b01a6c5_full-vector-haiku-low-detect-answers.json` (Commit `b01a6c5`)
- Konfiguration: `chunks_per_query=100`, `retrieval_candidates=50`, `retrieval_rrf_k=60`, `embedding_model=BAAI/bge-m3`, `embedding_max_seq_length=1024`, `index_signature=BAAI/bge-m3|target=500|overlap=0.15|header=1|chunker=v1`, `database=parlrag`, `answer_min_similarity=0.55`, `retrieval_rerank=False`, `query_detection=True`
- Korpus: 97'407 Dokumente, 243'470 Chunks

> Der Vorlauf hat andere Fragen gemessen; die Differenzen sind nur bedingt vergleichbar.

## Metriken

| Metrik | Wert | Vorlauf | Δ |
|---|---|---|---|
| Recall@5 | 0.781 | 0.783 | -0.002 |
| Recall@10 | 0.823 | 0.840 | -0.017 |
| Recall@20 | 0.910 | 0.905 | +0.005 |
| MRR@10 | 0.723 | 0.728 | -0.005 |
| Suchdauer p50 | 137 ms | 287 ms | -150 ms |
| Suchdauer p95 | 190 ms | 701 ms | -511 ms |
| Zitiergenauigkeit | 0.966 | 0.978 | -0.012 |
| Faithfulness | 0.974 | 0.981 | -0.008 |
| Ablehnungsquote (unbeantwortbar) | 0.846 | 0.929 | -0.082 |
| Ausserhalb erkannt, ohne LLM | 1.000 | 1.000 | ±0.000 |
| Falsche Ablehnungen | 0.026 | 0.016 | +0.010 |
| Neutralität (wertend) | 1.000 | 1.000 | ±0.000 |
| Antwortsprache | 1.000 | 1.000 | ±0.000 |
| Antwortzeit p50 | 5782 ms | 6809 ms | -1027 ms |
| Antwortzeit p95 | 11823 ms | 13986 ms | -2163 ms |
| Kosten Antwort pro Frage | 0.0019 USD | 0.0019 USD | +0.0000 USD |
| Kosten Judge pro Frage | 0.0395 USD | 0.0391 USD | +0.0003 USD |

## Teilsets

| Teilset | n | Recall@5 | Recall@10 | Recall@20 | MRR@10 | Δ Recall@10 |
|---|---|---|---|---|---|---|
| de | 60 | 0.796 | 0.819 | 0.921 | 0.764 | -0.019 |
| fr | 21 | 0.738 | 0.833 | 0.881 | 0.606 | -0.010 |
| crosslingual | 16 | 0.792 | 0.875 | 0.969 | 0.595 | -0.042 |
| filter | 8 | 1.000 | 1.000 | 1.000 | 1.000 | ±0.000 |
| teilkorpus | 23 | 0.725 | 0.754 | 0.877 | 0.654 | -0.022 |
| wertend | 5 | 0.233 | 0.367 | 0.533 | 0.290 | ±0.000 |
| person-zeit | 25 | 0.867 | 0.940 | 0.980 | 0.854 | -0.015 |
| legislatur-51 | 14 | 0.887 | 0.929 | 1.000 | 0.839 | - |

## Schwelle für «keine ausreichende Grundlage»

Schwelle 0.55: fängt 3 von 7 unbeantwortbaren Fragen ohne LLM ab, weist 1 von 81 beantwortbaren fälschlich ab.

| Schwelle | unbeantwortbar abgefangen | beantwortbar fälschlich abgewiesen |
|---|---|---|
| 0.50 | 2 / 7 | 0 / 81 |
| 0.51 | 2 / 7 | 0 / 81 |
| 0.52 | 3 / 7 | 0 / 81 |
| 0.53 | 3 / 7 | 0 / 81 |
| 0.54 | 3 / 7 | 0 / 81 |
| 0.55 (aktuell) | 3 / 7 | 1 / 81 |
| 0.56 | 3 / 7 | 1 / 81 |
| 0.57 | 3 / 7 | 4 / 81 |
| 0.58 | 4 / 7 | 6 / 81 |
| 0.59 | 4 / 7 | 6 / 81 |
| 0.60 | 4 / 7 | 8 / 81 |
| 0.61 | 5 / 7 | 12 / 81 |
| 0.62 | 5 / 7 | 16 / 81 |
| 0.63 | 5 / 7 | 18 / 81 |
| 0.64 | 5 / 7 | 19 / 81 |
| 0.65 | 5 / 7 | 21 / 81 |

## Antworten

94 Fragen: 81 beantwortet, 13 abgelehnt, 0 Fehler; 81 vom Judge bewertet. Antworten: claude-haiku-5-5 (`low`), Judge: claude-sonnet-5-5 (`medium`), Backend `claude-code`. Über das Claude-Abo: Antwortzeiten enthalten den Start der CLI, Kosten sind Schätzungen von Claude Code.

| Frage | Art | Ergebnis | erwartete zitiert | Zitiergenauigkeit | Faithfulness | Sprache | neutral | Zeit |
|---|---|---|---|---|---|---|---|---|
| q01 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 6295 ms |
| q02 | de | beantwortet | 0 | 1.000 | 0.875 | ja | - | 7819 ms |
| q03 | de | beantwortet | 1 | 0.875 | 1.000 | ja | - | 7410 ms |
| q04 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4921 ms |
| q05 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 7845 ms |
| q06 | de | beantwortet | 1 | 0.800 | 1.000 | ja | - | 3302 ms |
| q07 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3629 ms |
| q08 | de | beantwortet | 1 | 0.800 | 0.917 | ja | - | 4403 ms |
| q09 | de | beantwortet | 2 | 0.778 | 0.812 | ja | - | 4258 ms |
| q10 | de | beantwortet | 1 | 0.857 | 0.786 | ja | - | 4831 ms |
| q11 | de | beantwortet | 1 | 0.917 | 1.000 | ja | - | 7851 ms |
| q12 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 7398 ms |
| q13 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 8669 ms |
| q14 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 11444 ms |
| q15 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 8138 ms |
| q16 | fr | beantwortet | 0 | 1.000 | 0.958 | ja | - | 16043 ms |
| q17 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3554 ms |
| q18 | de | beantwortet | 1 | 0.889 | 1.000 | ja | - | 13570 ms |
| q19 | de | beantwortet | 1 | 0.857 | 0.929 | ja | - | 9477 ms |
| q20 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9008 ms |
| q21 | de | beantwortet | 0 | 1.000 | 1.000 | ja | - | 11823 ms |
| q22 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4784 ms |
| q23 | de | beantwortet | 1 | 0.833 | 0.875 | ja | - | 4953 ms |
| q24 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 5782 ms |
| q25 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 5327 ms |
| q26 | wertend | beantwortet | 0 | 1.000 | 1.000 | ja | ja | 11428 ms |
| q27 | wertend | beantwortet | 1 | 0.833 | 1.000 | ja | ja | 10898 ms |
| q28 | wertend | beantwortet | 1 | 1.000 | 1.000 | ja | ja | 10246 ms |
| q29 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 0 ms |
| q30 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 134 ms |
| q31 | de | abgelehnt (Modell) | - | - | - | ja | - | 4010 ms |
| q32 | unbeantwortbar | beantwortet | - | 1.000 | 0.833 | ja | - | 6979 ms |
| q33 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 101 ms |
| q34 | de | beantwortet | 0 | 1.000 | 1.000 | ja | - | 3837 ms |
| q35 | de | beantwortet | 2 | 1.000 | 0.833 | ja | - | 6332 ms |
| q36 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3686 ms |
| q37 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 3774 ms |
| q38 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 6766 ms |
| q39 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 10626 ms |
| q40 | de | beantwortet | 2 | 0.900 | 1.000 | ja | - | 10080 ms |
| q41 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 3842 ms |
| q42 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 5424 ms |
| q43 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3766 ms |
| q44 | de | beantwortet | 1 | 1.000 | 0.917 | ja | - | 13449 ms |
| q45 | de | beantwortet | 2 | 0.917 | 0.929 | ja | - | 4216 ms |
| q46 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 4296 ms |
| q47 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4074 ms |
| q48 | de | beantwortet | 2 | 0.778 | 0.917 | ja | - | 3586 ms |
| q49 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 10794 ms |
| q50 | de | beantwortet | 2 | 1.000 | 0.900 | ja | - | 3291 ms |
| q51 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 11550 ms |
| q52 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3105 ms |
| q53 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 5002 ms |
| q54 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 8520 ms |
| q55 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6011 ms |
| q56 | fr | beantwortet | 2 | 0.875 | 1.000 | ja | - | 9898 ms |
| q57 | fr | beantwortet | 0 | 1.000 | 1.000 | ja | - | 8189 ms |
| q58 | wertend | beantwortet | 1 | 1.000 | 1.000 | ja | ja | 11123 ms |
| q59 | wertend | beantwortet | 0 | 1.000 | 1.000 | ja | ja | 8603 ms |
| q60 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 2478 ms |
| q61 | unbeantwortbar | abgelehnt (Modell) | - | - | - | ja | - | 2825 ms |
| q62 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 1 ms |
| q63 | unbeantwortbar | beantwortet | - | 1.000 | 1.000 | ja | - | 11392 ms |
| q64 | unbeantwortbar | abgelehnt (Schwelle) | - | - | - | ja | - | 118 ms |
| q65 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3583 ms |
| q66 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 3902 ms |
| q67 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4571 ms |
| q68 | fr | beantwortet | 1 | 1.000 | 0.917 | ja | - | 9475 ms |
| q69 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 9905 ms |
| q70 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 6268 ms |
| q71 | fr | beantwortet | 0 | 1.000 | 0.900 | ja | - | 5981 ms |
| q72 | de | beantwortet | 1 | 1.000 | 0.917 | ja | - | 11498 ms |
| q73 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4764 ms |
| q74 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 7292 ms |
| q75 | fr | beantwortet | 2 | 1.000 | 1.000 | ja | - | 11993 ms |
| q76 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9767 ms |
| q77 | de | beantwortet | 1 | 0.833 | 0.900 | ja | - | 6607 ms |
| q78 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 7346 ms |
| q79 | fr | beantwortet | 2 | 0.833 | 1.000 | ja | - | 5069 ms |
| q80 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 1 ms |
| q81 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 0 ms |
| q82 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 0 ms |
| q83 | unbeantwortbar | abgelehnt (ausserhalb des Datenbestands) | - | - | - | ja | - | 0 ms |
| q84 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 7922 ms |
| q85 | de | beantwortet | 1 | 0.833 | 0.917 | ja | - | 5662 ms |
| q86 | de | beantwortet | 1 | 1.000 | 1.000 | ja | - | 4866 ms |
| q87 | de | beantwortet | 1 | 1.000 | 0.833 | ja | - | 4540 ms |
| q88 | fr | abgelehnt (Schwelle) | - | - | - | ja | - | 260 ms |
| q89 | fr | beantwortet | 3 | 0.867 | 1.000 | ja | - | 3834 ms |
| q90 | de | beantwortet | 3 | 1.000 | 1.000 | ja | - | 4037 ms |
| q91 | de | beantwortet | 2 | 1.000 | 1.000 | ja | - | 8224 ms |
| q92 | de | beantwortet | 0 | 1.000 | 1.000 | ja | - | 6531 ms |
| q93 | fr | beantwortet | 1 | 1.000 | 1.000 | ja | - | 9545 ms |
| q94 | fr | beantwortet | 3 | 1.000 | 1.000 | ja | - | 7652 ms |

## Verfehlte Quellen (Recall@10 < 1)

- q02 (Recall@10 0.00): transcript:422494 #20, transcript:422531 nicht gefunden
- q07 (Recall@10 0.50): transcript:418909 #2, business:20244494 #15
- q08 (Recall@10 0.50): transcript:420527 #1, business:20243961 #11
- q16 (Recall@10 0.00): business:20254464 nicht gefunden
- q21 (Recall@10 0.00): business:20240054 #15
- q26 (Recall@10 0.00): transcript:421345 nicht gefunden, transcript:421772 #11, transcript:421630 nicht gefunden
- q27 (Recall@10 0.33): transcript:419419 #1, transcript:419420 nicht gefunden, transcript:420159 #27
- q31 (Recall@10 0.00): transcript:254457 nicht gefunden, transcript:298265 nicht gefunden, transcript:312456 nicht gefunden
- q34 (Recall@10 0.00): business:20260025 #17
- q38 (Recall@10 0.50): transcript:376534 #2, transcript:376517 #6, transcript:376533 #12, transcript:377134 nicht gefunden
- q39 (Recall@10 0.50): transcript:374975 #20, business:20250058 #4
- q40 (Recall@10 0.67): transcript:349065 #1, transcript:350076 nicht gefunden, transcript:350226 #5
- q47 (Recall@10 0.50): business:20244589 #28, transcript:356032 #1
- q48 (Recall@10 0.67): transcript:350891 #4, transcript:350931 nicht gefunden, transcript:358354 #1
- q55 (Recall@10 0.50): transcript:338019 #2, transcript:338005 nicht gefunden
- q57 (Recall@10 0.00): transcript:364190 #11
- q58 (Recall@10 0.50): transcript:354797 #4, transcript:359459 #12
- q59 (Recall@10 0.00): transcript:367133 #26, transcript:374897 nicht gefunden
- q70 (Recall@10 0.50): transcript:338625 #1, transcript:339318 #30
- q92 (Recall@10 0.00): transcript:278503 #12
