# Week 4 Evidence Log — Clarivex Six-Category Clause Extraction

- **Date:** `2026-12-28` (IST)
- **Project:** Clarivex Legal Services — Week 4 (`Extraction of All 6 Clause Types`)
- **Branch:** `feat/cynaris-clarivex-w3-ollama-kishore` (base HEAD `6c982d67ab0ba2f7bd7d4db6a5285b1d73cb71b5`)
- **Runtime:** Python `3.11.9` · Ollama `0.40.25` · Model `llama3.2:3b` (`http://127.0.0.1:11434`, `0` cloud APIs)
- **Git actions:** **NONE** (no commit, no push performed)

---

## 1. Status Legend & Summary

| Item | Status | Evidence |
| --- | --- | --- |
| Supplied datasets located & copied untouched (`data/week4_raw/`) | `VERIFIED` | All 7 `p52_*` files copied from Downloads; SHA-256 baseline recorded |
| Answer-key schema check (`30` rows × `3` cols, `0` nulls, `0` dups) | `VERIFIED` | `evaluation/week4/dataset_inspection.md` |
| Unrelated datasets excluded (`churn`, `tickets`, `tech_tests`) | `VERIFIED` | Documented in `dataset_inspection.md` |
| Document-level split (`p52_contract_1..4` dev / `p52_contract_5` held-out) | `VERIFIED` | `evaluation/week4/split_manifest.csv` |
| Python hybrid baseline extraction (5 contracts × 6 categories) | `MEASURED` | `outputs/week4/baseline/*.json` (`F1=1.0000` on synthetic template) |
| Live local Ollama `llama3.2:3b` extraction (5 contracts × 6 categories) | `MEASURED` | `outputs/week4/ollama/*.json` (`759.65s`; `5/5` `renewal` `invalid_json`; `7` ungrounded rejected) |
| Combined Week 3 + Week 4 test suite (`24` tests) | `VERIFIED` | `python -m unittest discover -s tests -v` |
| Jupyter notebook executed top-to-bottom | `VERIFIED` | `notebooks/week4_clause_extraction.ipynb` |
| Real Clarivex client contracts (`5 × 50–100p`) | `BLOCKED` | External client delivery pending |
| Two-lawyer human evaluation (`>= 4.0/5.0`) | `NOT_EVALUATED` | Scheduled Week 5; no lawyer ratings exist |

## 2. Source Dataset SHA-256 Baselines (`data/week4_raw/`)
- `p52_clause_answer_key.csv`: `1621e62cbd2a96ca` (`4,243` B)
- `p52_contract_1.md`: `56dad924bbdbcd53` (`1,882` B)
- `p52_contract_2.md`: `33f2cce0b7e3e4a7` (`1,870` B)
- `p52_contract_3.md`: `971e2900798b8870` (`1,871` B)
- `p52_contract_4.md`: `997ad0c75c7acf4b` (`1,869` B)
- `p52_contract_5.md`: `630e93847985d0ca` (`1,878` B)
- `p52_data_dictionary.md`: `7401cc96c1898827` (`458` B)

## 3. Commands Executed & Bugs Caught/Fixed
1. Copied `p52_*` files into gitignored `data/week4_raw/` and recorded SHA-256 hashes.
2. Created isolated Week 4 prompts (`prompts/week4/*.txt`), modules (`modules/week4_extraction.py`, `modules/week4_evaluation.py`), and runner (`evaluation/run_week4.py`).
3. **Bug #1 caught on first run:** `.format(text=...)` raised `KeyError: '"clauses"'` on literal JSON braces inside `prompts/week4/*.txt` → fixed cleanly with `.replace("{text}", ...)`.
4. Executed `python -u evaluation/run_week4.py` → Exit `0` (`759.65s` wall time):
   - Baseline: `5/5` contracts extracted (`<0.01s`).
   - Ollama (`llama3.2:3b`): `5/5` contracts extracted (`170.53s`, `149.18s`, `157.84s`, `123.41s`, `157.90s`); `renewal` returned `invalid_json` on `5/5` calls; `7` ungrounded items rejected.
5. **Bug #2 caught by unit test (`test_overlap_matching_handles_minor_variance`):** `_norm_exact()` kept trailing `.` → fixed with `cleaned.rstrip(".")` and re-scored saved `baseline` + `ollama` JSON outputs identically without repeating Ollama inference.
6. Re-ran full `tests/` suite (`24` tests), `black`, `py_compile`, notebook execution, and dataset/Week 3 immutability checks.

## 4. Files Created (Isolated Week 4 Only)
- `modules/week4_extraction.py`, `modules/week4_evaluation.py`
- `prompts/week4/obligations_provider.txt`, `obligations_client.txt`, `termination.txt`, `penalty.txt`, `renewal.txt`, `risk_flag.txt`
- `evaluation/run_week4.py`, `evaluation/build_week4_notebook.py`
- `evaluation/week4/`: `dataset_inspection.md`, `split_manifest.csv`, `extraction_metrics.csv`, `extraction_metrics.json`, `evaluation_report.md`, `error_analysis.md`, `evidence_log.md`, `run_manifest.json`
- `outputs/week4/baseline/p52_contract_1..5.json`, `outputs/week4/ollama/p52_contract_1..5.json`
- `tests/test_week4_extraction.py`, `tests/test_week4_evaluation.py`
- `notebooks/week4_clause_extraction.ipynb`
- `reports/week4/WEEK_4_FINAL_REPORT.md`
- `README_WEEK4.md`

**Existing Week 1, Week 2, and Week 3 files modified:** **0**.
