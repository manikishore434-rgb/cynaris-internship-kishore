# CLARIVEX — Week 6: Two-Lawyer Evaluation Workflow & CLI/UI

## 1. Objective
Complete the official Week 6 acceptance criterion: **"Accuracy rated by 2 lawyers (target: 4/5 average); CLI or simple UI"** — reusing the existing offline Ollama pipeline (`llama3.2:3b`, zero cloud APIs) and preserving Week 1–5 deliverables untouched.

## 2. Clause Answer-Key Dataset (`evaluation/week6/DATASET_INSPECTION.md`)
- **`p52_clause_answer_key.csv`:** `30` synthetic rows × `3` columns (`file`, `clause_type`, `expected_text`), `0` nulls, `0` duplicates, `5` contracts × `6` categories (`obligations_provider`, `obligations_client`, `termination`, `penalty`, `renewal`, `risk_flag`).
- **Document-level split:** `development` (`p52_contract_1..4.md`, `24` rows) | `held_out` (`p52_contract_5.md`, `6` rows).
- Contains verbatim target clauses (not free-form Q&A). Unrelated churn/ticket/test datasets remain excluded.

## 3. Local LLM Architecture
`PDF / Contract Input -> PyMuPDF Extraction -> Cleaning & Chunking -> Localhost Ollama (llama3.2:3b, 127.0.0.1:11434) -> 6 Structured Outputs -> Markdown / A4 PDF Export` (zero external APIs).

## 4. Verified CLI & Simple UI (Reused Existing Entry Points)
- **CLI (`main.py`):** Verified live with `--check-ollama` → `Ollama is running at http://127.0.0.1:11434. Models: ['llama3.2:3b']` and `--help`.
- **Streamlit UI (`app.py`):** Verified live headless launch → **`/_stcore/health` HTTP `200 (ok)`** (PDF upload, scan detection, local model picker, progress indicator, 6 output tabs, MD/PDF download).

```powershell
cd <repo-root>\clarivex_legal_summariser
..\venv\Scripts\Activate.ps1
python main.py --check-ollama
python main.py --pdf <contract.pdf> --model llama3.2:3b
streamlit run app.py
python evaluation/run_week6.py
python -m unittest tests/test_pipeline.py tests/test_week3_outputs.py tests/test_evaluation_workflow.py tests/test_week5_outputs.py tests/test_week6_evaluation.py -q
```

## 5. Clause Answer-Key Accuracy Metrics (`evaluation/week6/metrics.csv`)
| Model | Split | Docs | Pres. Acc. | Exact Acc. | Exact P / R / F1 | Overlap85 P / R / F1 | Section Citation Acc. | Ungrounded Rej. |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | ---: |
| `baseline_hybrid_rules` | `development` | 4 | `1.0` | `1.0` | `1.0 / 1.0 / 1.0` | `1.0 / 1.0 / 1.0` | `24/24` (`1.0`) | 0 |
| `baseline_hybrid_rules` | `held_out` | 1 | `1.0` | `1.0` | `1.0 / 1.0 / 1.0` | `1.0 / 1.0 / 1.0` | `6/6` (`1.0`) | 0 |
| `baseline_hybrid_rules` | `all_5` | 5 | `1.0` | `1.0` | `1.0 / 1.0 / 1.0` | `1.0 / 1.0 / 1.0` | `30/30` (`1.0`) | 0 |
| `ollama_llama3.2:3b_robust` | `development` | 4 | `1.0` | `0.875` | `0.6364 / 0.875 / 0.7368` | `0.697 / 0.9583 / 0.807` | `29/33` (`0.8788`) | 6 |
| `ollama_llama3.2:3b_robust` | `held_out` | 1 | `1.0` | `1.0` | `0.6 / 1.0 / 0.75` | `0.6 / 1.0 / 0.75` | `9/10` (`0.9`) | 1 |
| `ollama_llama3.2:3b_robust` | `all_5` | 5 | `1.0` | `0.9` | `0.6279 / 0.9 / 0.7397` | `0.6744 / 0.9667 / 0.7945` | `38/43` (`0.8837`) | 7 |

## 6. Two-Lawyer Independent Evaluation Status
**Status: `PENDING_HUMAN_INPUT` (`0/2` lawyers received; zero fabricated scores).**\
Prepared blinded evaluation package: [`LAWYER_EVALUATION_GUIDELINES.md`](evaluation/week6/LAWYER_EVALUATION_GUIDELINES.md), [`LAWYER_EVALUATION_TEMPLATE.csv`](evaluation/week6/LAWYER_EVALUATION_TEMPLATE.csv), [`LAWYER_EVALUATION_REVIEWER_1.csv`](evaluation/week6/LAWYER_EVALUATION_REVIEWER_1.csv), [`LAWYER_EVALUATION_REVIEWER_2.csv`](evaluation/week6/LAWYER_EVALUATION_REVIEWER_2.csv), and [`LAWYER_EVALUATION_RESULTS.md`](evaluation/week6/LAWYER_EVALUATION_RESULTS.md). Target `>= 4.0 / 5.0` will be computed via `python evaluation/run_week6.py --r1 ... --r2 ...` once two actual legal professionals complete their reviews.

## 7. Results & Limitations
- All 5 synthetic contracts achieved `100%` clause-presence accuracy under `ollama_llama3.2:3b_robust`, with `0.90` exact-match recall accuracy, `0.7945` overlap-85 F1, `88.37%` section-heading citation accuracy, and `7` ungrounded passages rejected.
- Limitations: synthetic identical 12-section Markdown template (`page_number: null`), no real Clarivex client contracts (`5 × 50–100p`) delivered yet, and official two-lawyer `>= 4.0 / 5.0` rating remains **`PENDING_HUMAN_INPUT`**.
