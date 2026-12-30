# CLARIVEX — Week 5: Tested on 5 Sample Contracts

## Objective
Verify the offline **Clarivex Local LLM Contract Summariser** (`Ollama` + `llama3.2:3b`, zero cloud APIs) end-to-end across **five distinct sample contracts**, including the required `p52_contract_5.md` input, with document-level held-out evaluation and all six required output categories.

## Five Sample Contracts Tested (`evaluation/week5/five_contract_manifest.csv`)
| ID | File | Type | Split | Pages / Chunks | HTTP Calls | Truncated | Active Time (s) | Key-Fact Recall | Provenance |
| --- | --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `contract_01` | `common_paper_mutual_nda.pdf` | `public_real_template` (`CC BY 4.0`) | `public_validation` | `3 / 2` | `18/18` | 1 | `1123.42` | `N/A` | `verified_week3_run` |
| `contract_02` | `representative_commercial_msa.pdf` | `anonymized_representative` | `representative_validation` | `6 / 2` | `18/18` | 4 | `1127.0` | `N/A` | `verified_week3_run` |
| `contract_03` | `synthetic_dev_msa.pdf` | `synthetic_fixture` | `development` | `4 / 1` | `6/6` | 0 | `398.98` | `16/17` | `verified_week3_run` |
| `contract_04` | `synthetic_heldout_supply.pdf` | `synthetic_fixture` | `held_out` | `4 / 1` | `6/6` | 0 | `335.35` | `16/17` | `verified_week3_run` |
| `contract_05` | `p52_contract_5.md` | `synthetic_fixture_p52` | `held_out` | `1 / 1` | `6/6` | 0 | `272.13` | `18/20` | `live_week5_run` |

## Six Summarisation Outputs (`outputs/week5/contract_01..05/`)
Each contract directory contains: `executive_summary.md`, `party_obligations.md`, `termination_clauses.md`, `penalty_clauses.md`, `renewal_terms.md`, `flagged_risk_clauses.md` *(labelled automated review flags, not legal advice)*, and `complete_summary.json`.

## Metric Table (`evaluation/week5/metrics.csv`)
| Category | Metric | Denominator | Measured Value | Status |
| --- | --- | --- | --- | --- |
| Operational | Sample contracts tested | `5 / 5` | `1.0` | `MEASURED` |
| Operational | PDF/text extraction success | `5 / 5` | `1.0` | `MEASURED` |
| Operational | Output files complete | `35 / 35` | `1.0` | `MEASURED` |
| Operational | Six-section completeness | `30 / 30` | `1.0` | `MEASURED` |
| Operational | Ollama HTTP success rate | `54 / 54` | `1.0` | `MEASURED` |
| Operational | Truncated LLM calls | `5 / 54` | `0.0926` | `MEASURED_WITH_LIMITATIONS` |
| Operational | Avg active time (contract / chunk) | `5` docs / `7` chunks | `651.38 s` / `465.27 s` | `MEASURED` |
| Clause Presence | Strict exact-string P / R / F1 | `TP=27 FP=3 TN=0 FN=0` | `0.9 / 1.0 / 0.9474` | `MEASURED` |
| Clause Presence | Semantic absence P / R / F1 | `TP=27 FP=1 TN=2 FN=0` | `0.9643 / 1.0 / 0.9818` | `MEASURED` |
| Key-Fact Grounding | `development` (`c03`) / `held_out` (`c04+c05`) | `16/17` / `34/37` | `0.9412` / `0.9189` | `MEASURED_SMALL_SET` |
| Key-Fact Grounding | All 3 annotated contracts | `50 / 54` | `0.9259` | `MEASURED_SMALL_SET` |
| Source Traceability | Citation coverage / Valid `[Page X]` | `17/30` / `93/110` | `0.5667` / `0.8455` | `MEASURED_WITH_ERRORS` |
| Semantic Prose | ROUGE-1 / ROUGE-2 / ROUGE-L | `N/A` | `NOT_EVALUATED` | `NOT_EVALUATED_NO_REFERENCE` |
| Human Assessment | Two-lawyer rating (`>= 4.0 / 5.0`) | `0` reviewers | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` |

## Limitations & Dataset Honesty
- Only `contract_01` (`CC BY 4.0`) is a public attorney-drafted template; `contract_02` is an anonymized fixture; `contract_03..05` (including `p52_contract_5.md`) are **synthetic**. Five real Clarivex client contracts (`50–100` pages) remain pending.
- `aiml_user_churn.csv` (`50 × 11` SaaS churn CSV) is **unrelated** and excluded from legal summarisation.
- ROUGE (no independent human reference prose) and two-lawyer scoring (no actual lawyer feedback yet) remain honestly marked `NOT_EVALUATED`.

## Reproduction Commands (Windows PowerShell)
```powershell
cd <repo-root>\clarivex_legal_summariser
..\venv\Scripts\Activate.ps1
python evaluation/run_week5.py
python evaluation/build_week5_notebook.py
jupyter nbconvert --to notebook --execute --inplace notebooks/week5_five_contract_evaluation.ipynb
python evaluation/build_week5_package.py
python -m unittest discover -s tests -q
```
