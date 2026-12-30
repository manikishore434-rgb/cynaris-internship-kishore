# Week 6 Evaluation Report — Clause Answer-Key Accuracy & Lawyer Review

**Dataset:** `p52_clause_answer_key.csv` (`30` synthetic rows, `5` contracts × `6` categories)\
**Split:** Document-level (`development`: `p52_contract_1..4.md` | `held_out`: `p52_contract_5.md`)\
**Local LLM:** `llama3.2:3b` (Ollama `format='json'` robust outputs, `0` cloud APIs)

## 1. Clause Answer-Key Accuracy Table (`evaluation/week6/metrics.csv`)
| Model | Split | Docs | Rows | Presence Acc. | Exact Acc. | Exact P / R / F1 | Overlap85 P / R / F1 | Section Citation Acc. | Ungrounded Rej. |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- | ---: |
| `baseline_hybrid_rules` | `development` | 4 | 24 | 1.0 | 1.0 | 1.0 / 1.0 / **1.0** | 1.0 / 1.0 / **1.0** | `24/24` (1.0) | 0 |
| `baseline_hybrid_rules` | `held_out` | 1 | 6 | 1.0 | 1.0 | 1.0 / 1.0 / **1.0** | 1.0 / 1.0 / **1.0** | `6/6` (1.0) | 0 |
| `baseline_hybrid_rules` | `all_5` | 5 | 30 | 1.0 | 1.0 | 1.0 / 1.0 / **1.0** | 1.0 / 1.0 / **1.0** | `30/30` (1.0) | 0 |
| `ollama_llama3.2:3b_robust` | `development` | 4 | 24 | 1.0 | 0.875 | 0.6364 / 0.875 / **0.7368** | 0.697 / 0.9583 / **0.807** | `29/33` (0.8788) | 6 |
| `ollama_llama3.2:3b_robust` | `held_out` | 1 | 6 | 1.0 | 1.0 | 0.6 / 1.0 / **0.75** | 0.6 / 1.0 / **0.75** | `9/10` (0.9) | 1 |
| `ollama_llama3.2:3b_robust` | `all_5` | 5 | 30 | 1.0 | 0.9 | 0.6279 / 0.9 / **0.7397** | 0.6744 / 0.9667 / **0.7945** | `38/43` (0.8837) | 7 |

## 2. Two-Lawyer Independent Evaluation Status
- **Status:** **`PENDING_HUMAN_INPUT`**
- **Combined mean (target `>= 4.0 / 5.0`):** `None`
- No lawyer names, ratings, or signatures were fabricated. See [`LAWYER_EVALUATION_RESULTS.md`](LAWYER_EVALUATION_RESULTS.md).

## 3. Limitations
- `p52_clause_answer_key.csv` contains synthetic verbatim target clauses (not free-form Q&A and not real Clarivex client contracts).
- All 5 contracts share an identical 12-section Markdown template (`page_number: null`).
- Official target (`>= 4.0 / 5.0` from 2 genuine independent lawyers) remains **`PENDING_HUMAN_INPUT`**.
