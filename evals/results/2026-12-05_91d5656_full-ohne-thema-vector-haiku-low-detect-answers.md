# Eval-Lauf 2026-12-05 10:26 · full (ohne-thema) · vector · haiku-low-detect

- Commit: `91d5656`
- Goldset: `evals/datasets/golden.jsonl`, 7 Fragen, davon 0 gemessen (0 unbeantwortbare und 7 ohne Thema übersprungen)
- Vergleich: kein Vorlauf mit derselben Suite und demselben Modus
- Konfiguration: `chunks_per_query=100`, `retrieval_candidates=50`, `retrieval_rrf_k=60`, `embedding_model=BAAI/bge-m3`, `embedding_max_seq_length=1024`, `index_signature=BAAI/bge-m3|target=500|overlap=0.15|header=1|chunker=v1`, `database=parlrag`, `answer_min_similarity=0.55`, `retrieval_rerank=False`, `query_detection=True`
- Korpus: 97'407 Dokumente, 243'470 Chunks

## Metriken

| Metrik | Wert | Vorlauf | Δ |
|---|---|---|---|
| Recall@5 | - | - | - |
| Recall@10 | - | - | - |
| Recall@20 | - | - | - |
| MRR@10 | - | - | - |
| Suchdauer p50 | - | - | - |
| Suchdauer p95 | - | - | - |
| Antwortsprache | 1.000 | - | - |
| Themenliste ohne LLM (ohne Thema) | 1.000 | - | - |
| Erwartete Themen in der Liste | 1.000 | - | - |
| Antwortzeit p50 | 20 ms | - | - |
| Antwortzeit p95 | 209 ms | - | - |
| Kosten Antwort pro Frage | 0.0000 USD | - | - |

## Antworten

7 Fragen: 7 beantwortet, 0 abgelehnt, 0 Fehler, 7 Themenlisten ohne LLM; 0 vom Judge bewertet. Antworten: claude-haiku-5-5 (`low`), Judge: claude-sonnet-5-5 (`medium`), Backend `claude-code`. Über das Claude-Abo: Antwortzeiten enthalten den Start der CLI, Kosten sind Schätzungen von Claude Code.

| Frage | Art | Ergebnis | erwartete zitiert | Zitiergenauigkeit | Faithfulness | Sprache | neutral | Zeit |
|---|---|---|---|---|---|---|---|---|
| q95 | ohne Thema | Themenliste (10 Themen) | 0 | - | - | ja | - | 152 ms |
| q96 | ohne Thema | Themenliste (15 Themen) | 0 | - | - | ja | - | 7 ms |
| q97 | ohne Thema | Themenliste (8 Themen) | 0 | - | - | ja | - | 9 ms |
| q98 | ohne Thema | Themenliste (15 Themen) | 0 | - | - | ja | - | 209 ms |
| q99 | ohne Thema | Themenliste (15 Themen) | 0 | - | - | ja | - | 20 ms |
| q100 | ohne Thema | Themenliste (0 Themen) | 0 | - | - | ja | - | 34 ms |
| q101 | ohne Thema | Themenliste (15 Themen) | 0 | - | - | ja | - | 5 ms |

## Verfehlte Quellen (Recall@10 < 1)

Keine.
