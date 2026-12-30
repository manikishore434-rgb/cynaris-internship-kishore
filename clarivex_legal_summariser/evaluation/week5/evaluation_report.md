# Week 5 Evaluation Report — Tested on 5 Sample Contracts

**Model:** `llama3.2:3b` (offline Ollama `http://127.0.0.1:11434`, `0` cloud APIs)\
**Acceptance Criterion:** `"Tested on 5 sample contracts"`

## 1. Five Distinct Contracts Tested (Document-Level Split)
| ID | File | Type | Split | Pages | Chunks | HTTP OK | Truncated | Active Time (s) | Key-Fact Recall | Provenance |
| --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| `contract_01` | `common_paper_mutual_nda.pdf` | `public_real_template` | `public_validation` | 3 | 2 | `18/18` | 1 | 1123.42 | `N/A` | `verified_week3_run` |
| `contract_02` | `representative_commercial_msa.pdf` | `anonymized_representative` | `representative_validation` | 6 | 2 | `18/18` | 4 | 1127.0 | `N/A` | `verified_week3_run` |
| `contract_03` | `synthetic_dev_msa.pdf` | `synthetic_fixture` | `development` | 4 | 1 | `6/6` | 0 | 398.98 | `16/17` | `verified_week3_run` |
| `contract_04` | `synthetic_heldout_supply.pdf` | `synthetic_fixture` | `held_out` | 4 | 1 | `6/6` | 0 | 335.35 | `16/17` | `verified_week3_run` |
| `contract_05` | `p52_contract_5.md` | `synthetic_fixture_p52` | `held_out` | 1 | 1 | `6/6` | 0 | 272.13 | `18/20` | `live_week5_run` |

## 2. Aggregate Metric Table (Matches `evaluation/week5/metrics.csv`)
| Category | Metric | Denominator | Measured Value | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| Operational | Sample contracts tested | `5 / 5` | `1.0` | `MEASURED` | 1 public + 1 anonymized + 3 synthetic (incl. p52_contract_5.md) |
| Operational | Successful PDF/text extraction | `5 / 5` | `1.0` | `MEASURED` | 0 empty pages; digital text PDFs |
| Operational | Output files complete | `35 / 35` | `1.0` | `MEASURED` | 6 .md sections + complete_summary.json per contract |
| Operational | Six-section output completeness | `30 / 30` | `1.0` | `MEASURED` | All 6 categories populated across 5 contracts |
| Operational | Ollama HTTP success rate | `54/54` | `1.0` | `MEASURED` | Localhost-only llama3.2:3b (0 cloud calls) |
| Operational | Truncated LLM calls | `5/54` | `0.0926` | `MEASURED_WITH_LIMITATIONS` | c01: 1 (640), c02: 4 (384), c05: logged live |
| Operational | Avg active time per contract | `651.38 s` | `651.38` | `MEASURED` | CPU inference excluding laptop sleep |
| Operational | Avg active time per chunk | `465.27 s` | `465.27` | `MEASURED` | 7 total overlapping chunks |
| Clause Presence | Strict exact-string P / R / F1 | `TP=27 FP=3 TN=0 FN=0` | `0.9 / 1.0 / 0.9474` | `MEASURED` | Penalises prose around 'Not Found' |
| Clause Presence | Semantic absence P / R / F1 | `TP=27 FP=1 TN=2 FN=0` | `0.9643 / 1.0 / 0.9818` | `MEASURED` | c01 Penalty is genuine FP |
| Key-Fact Grounding | Key-fact recall (development, c03) | `16 / 17` | `0.9412` | `MEASURED_SMALL_SET` | ground_truth.json |
| Key-Fact Grounding | Key-fact recall (held_out, c04+c05) | `34 / 37` | `0.9189` | `MEASURED_SMALL_SET` | ground_truth.json + p52_clause_answer_key.csv |
| Key-Fact Grounding | Key-fact recall (all 3 annotated) | `50 / 54` | `0.9259` | `MEASURED_SMALL_SET` | Substring match across c03, c04, c05 |
| Source Traceability | Section citation coverage | `17/30` | `0.5667` | `MEASURED_WITH_GAPS` | Sections with >=1 [Page X] tag |
| Source Traceability | Valid integer [Page X] tag rate | `93/110` | `0.8455` | `MEASURED_WITH_ERRORS` | Rejects clause-style [Page 7.x] tags |
| Semantic Prose | ROUGE-1 / ROUGE-2 / ROUGE-L | `N/A` | `NOT_EVALUATED` | `NOT_EVALUATED_NO_REFERENCE` | No independent human-written reference prose summaries |
| Human Assessment | Two-lawyer rating (target >=4.0/5.0) | `0 reviewers` | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` | No actual lawyer feedback collected yet |

## 3. Contract 05 (`p52_contract_5.md`) Live Key-Fact Audit
- **Matched:** `18 / 20` (`0.9`)
- **Missed facts:** Flagged Risk Clauses: '1 month', Flagged Risk Clauses: 'unlimited'
- **Citations:** `13 / 22` valid integer `[Page X]` tags; coverage `3/6`
- **Truncated calls:** `[]`

## 4. Limitations & Dataset Honesty
- Only `contract_01` (`CC BY 4.0`) is a public attorney-drafted template; `contract_02` is an anonymized test fixture; `contract_03..05` (incl. `p52_contract_5.md`) are **synthetic**. Real 50–100 page Clarivex client contracts have not yet been delivered.
- `aiml_user_churn.csv` (`50 × 11` SaaS churn CSV) is **unrelated** and excluded from legal summarisation.
- **ROUGE** and **two-lawyer ratings** remain honestly marked `NOT_EVALUATED` / `PENDING_HUMAN_INPUT`.
