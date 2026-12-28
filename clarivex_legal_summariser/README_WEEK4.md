# CLARIVEX — Week 4: Six-Category Legal Clause Extraction

## Objective
Extend the existing offline Week 3 Clarivex project (without modifying Week 1, Week 2, or Week 3 files) to extract and evaluate **all six clause types** across five synthetic contracts using both a **Python hybrid baseline** and local **Ollama (`llama3.2:3b`)**.

## Six Extraction Categories
`obligations_provider` · `obligations_client` · `termination` · `penalty` · `renewal` · `risk_flag` *(includes factual `why_flagged` rationale + legal-review notice; never invents page numbers)*.

## Architecture & Key Files
- **Core modules:** `modules/week4_extraction.py` (reuses Week 3 localhost-only `OllamaClient`) · `modules/week4_evaluation.py`
- **Category prompts:** `prompts/week4/*.txt` (6 strict JSON prompt templates)
- **Runner & notebook:** `evaluation/run_week4.py` · `notebooks/week4_clause_extraction.ipynb`
- **Outputs:** `outputs/week4/baseline/*.json` · `outputs/week4/ollama/*.json`
- **Evaluation & logs:** `evaluation/week4/` (`dataset_inspection.md`, `split_manifest.csv`, `extraction_metrics.csv`, `extraction_metrics.json`, `evaluation_report.md`, `error_analysis.md`, `evidence_log.md`, `run_manifest.json`)
- **Report:** `reports/week4/WEEK_4_FINAL_REPORT.md`
- **Tests:** `tests/test_week4_extraction.py` · `tests/test_week4_evaluation.py`

## Dataset (Synthetic)
- `data/week4_raw/` (gitignored): `p52_contract_1..5.md`, `p52_clause_answer_key.csv` (`30` rows, `0` nulls, `0` duplicates), `p52_data_dictionary.md`.
- **Document-level split:** `p52_contract_1..4.md` → `development` (`4`), `p52_contract_5.md` → `held_out` (`1`).
- **Excluded unrelated files:** `aiml_user_churn.csv`, `aiml_support_tickets.csv`, `aiml_tech_tests.json`.

## Execution Commands (Windows PowerShell)
```powershell
cd <repo-root>\clarivex_legal_summariser
..\venv\Scripts\Activate.ps1
python evaluation/run_week4.py
python -m unittest discover -s tests -v
```

## Actual Evaluation Results (`evaluation/week4/extraction_metrics.csv`)
| Model | Split | Match Mode | TP | FP | FN | Precision | Recall | F1 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline_hybrid_rules` | `held_out` (1) | `exact_normalized` | 6 | 0 | 0 | `1.0000` | `1.0000` | `1.0000` |
| `baseline_hybrid_rules` | `all_5` (5) | `exact_normalized` | 30 | 0 | 0 | `1.0000` | `1.0000` | `1.0000` |
| `ollama_llama3.2:3b` | `held_out` (1) | `exact_normalized` | 2 | 7 | 4 | `0.2222` | `0.3333` | `0.2667` |
| `ollama_llama3.2:3b` | `held_out` (1) | `token_overlap_85` | 5 | 4 | 1 | `0.5556` | `0.8333` | `0.6667` |
| `ollama_llama3.2:3b` | `all_5` (5) | `exact_normalized` | 10 | 28 | 20 | `0.2632` | `0.3333` | `0.2941` |
| `ollama_llama3.2:3b` | `all_5` (5) | `token_overlap_85` | 24 | 14 | 6 | `0.6316` | `0.8000` | `0.7059` |

*(Live Ollama rejected **`7` ungrounded passages** and caught **`5/5` `renewal` `invalid_json` responses** safely.)*

## Limitations & Privacy
- All 5 supplied contracts are synthetic and share an identical 12-section template; results do **not** prove production readiness on real 50–100 page Clarivex contracts.
- Strictly offline localhost inference (`http://127.0.0.1:11434`, `0` cloud APIs). Original raw datasets remain untouched and gitignored.
