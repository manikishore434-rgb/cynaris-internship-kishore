# Week 3 Reproducible Evaluation Report — Clarivex Legal Summariser

## 1. Document-Level Split & Evaluation Scope
All splits are strictly **document-level** (zero overlapping chunks shared across splits). Every summary evaluated below comes from a **real local `llama3.2:3b` Ollama run** (zero cloud APIs, zero mocks). Original raw Markdown reports were left untouched.

| Contract ID | File | Split | Type | Pages | Chunks | Runtime | Truncated Calls |
| --- | --- | --- | --- | ---: | ---: | --- | ---: |
| `contract_01` | `common_paper_mutual_nda.pdf` | `public_validation` | `public_real_template` | 3 | 2 | 1123.42s active CPU (no laptop sleep) | 1 |
| `contract_02` | `representative_commercial_msa.pdf` | `representative_validation` | `anonymized_representative` | 6 | 2 | ~1127s active CPU across 17 non-sleep calls (wall includes ~2h39m laptop sleep) | 4 |
| `contract_03` | `synthetic_dev_msa.pdf` | `development` | `synthetic_fixture` | 4 | 1 | 398.98s active CPU | 0 |
| `contract_04` | `synthetic_heldout_supply.pdf` | `held_out` | `synthetic_fixture` | 4 | 1 | 335.35s active CPU | 0 |

## 2. Aggregate Metrics Summary (Matches `metrics.csv` & `metrics.json`)
| Metric Category | Metric | Measured Value | Status |
| --- | --- | --- | --- |
| Clause Presence (Strict exact-string, 24 labels) | TP / FP / TN / FN | `21 / 3 / 0 / 0` | `MEASURED` |
| Clause Presence (Strict exact-string) | Precision / Recall / F1 | `0.875 / 1.0 / 0.9333` | `MEASURED` |
| Clause Presence (Semantic absence review, 24 labels) | TP / FP / TN / FN | `21 / 1 / 2 / 0` | `MEASURED` |
| Clause Presence (Semantic absence review) | Precision / Recall / F1 | `0.9545 / 1.0 / 0.9767` | `MEASURED` |
| Key-Fact Recall (`development`, `contract_03`) | Substring match vs `ground_truth.json` | `16 / 17` (`0.9412`) | `MEASURED_SMALL_SET` |
| Key-Fact Recall (`held_out`, `contract_04`) | Substring match vs `ground_truth.json` | `16 / 17` (`0.9412`) | `MEASURED_SMALL_SET` |
| Operational | Output completeness rate (`28/28` files) | `1.0` | `MEASURED` |
| Operational | Six-section generation success rate | `1.0` | `MEASURED` |
| Operational | Document extraction success rate | `1.0` | `MEASURED` |
| Operational | Ollama HTTP success rate | `48 / 48` (`1.0`) | `MEASURED` |
| Operational | Truncated call rate | `5 / 48` (`0.1042`) | `MEASURED_WITH_LIMITATIONS` |
| Source Traceability | Section citation coverage (sections w/ `[Page X]`) | `14 / 24` (`0.5833`) | `MEASURED_WITH_GAPS` |
| Source Traceability | Valid integer `[Page X]` tag rate | `80 / 88` (`0.9091`) | `MEASURED_WITH_ERRORS` |
| Operational | Average chunk processing time (active CPU, excl. sleep) | `497.46 s/chunk` | `MEASURED` |
| Semantic Prose Quality | ROUGE-1 / ROUGE-2 / ROUGE-L | `Not Evaluated` | `NOT_EVALUATED_NO_REFERENCE` |
| Client Acceptance | 5 real Clarivex contracts (50-100p) | `Not Evaluated` | `BLOCKED_PENDING_CLIENT_DATA` |
| Client Acceptance | 2-lawyer average rating (>= 4.0 / 5.0) | `Not Evaluated` | `BLOCKED_PENDING_LAWYERS` |

## 3. Per-Contract Citation & Error Breakdown
### `contract_01` — `common_paper_mutual_nda.pdf` (`public_validation`)
- **Clause Presence:** TP=5, FP=1, TN=0, FN=0 (P=0.8333, R=1.0, F1=0.9091)
- **Citations:** `8/9` valid integer `[Page X]` tags; sections with citation: `1/6`
- **Malformed tags:** Flagged Risk Clauses: [Page X]
- **Audit Notes:** Penalty Clauses false positive (misclassified Sections 4 & 6 as penalties; true result is absent). Call #18 (Flagged Risk Clauses consolidation) truncated at num_predict=640. Sections 1-5 lacked inline [Page X] tags; complete tags in Section 6 matched PDF map.

### `contract_02` — `representative_commercial_msa.pdf` (`representative_validation`)
- **Clause Presence:** TP=6, FP=0, TN=0, FN=0 (P=1.0, R=1.0, F1=1.0)
- **Citations:** `16/23` valid integer `[Page X]` tags; sections with citation: `4/6`
- **Malformed tags:** Termination Clauses: [Page 7.1], Termination Clauses: [Page 7.2], Termination Clauses: [Page 7.3], Termination Clauses: [Page 7.4], Termination Clauses: [Page 6.2], Termination Clauses: [Page 7.3], Termination Clauses: [Page 7.7]
- **Audit Notes:** num_predict=384 truncated 4 section tails (Exec Summary, Obligations, Termination, Flagged Risks). Termination placed clause numbers inside [Page 7.1]-[Page 7.4] and non-existent [Page 7.7]. Penalty and Renewal appended contradictory trailing Not Found blocks after valid items.

### `contract_03` — `synthetic_dev_msa.pdf` (`development`)
- **Clause Presence:** TP=5, FP=1, TN=0, FN=0 (P=0.8333, R=1.0, F1=0.9091)
- **Citations:** `38/38` valid integer `[Page X]` tags; sections with citation: `5/6`
- **Key-Fact Recall:** `16/17` (`0.9412`)
- **Missed facts:** Flagged Risk Clauses: 'unilaterally'
- **Audit Notes:** Absent Penalty Clauses correctly detected. Known model errors: Risk #8 misattributed Vendor SLA to Client 2.2; Risk #10 contradicted the 45-day non-renewal notice.

### `contract_04` — `synthetic_heldout_supply.pdf` (`held_out`)
- **Clause Presence:** TP=5, FP=1, TN=0, FN=0 (P=0.8333, R=1.0, F1=0.9091)
- **Citations:** `18/18` valid integer `[Page X]` tags; sections with citation: `4/6`
- **Key-Fact Recall:** `16/17` (`0.9412`)
- **Missed facts:** Flagged Risk Clauses: 'mutually convenient court'
- **Audit Notes:** Absent Renewal Terms correctly detected. Known citation error: Penalty Clauses cited [Page 4] instead of [Page 3] (off-by-one).

## 4. Why ROUGE and Client Metrics Are Marked Not Evaluated
- **ROUGE-1 / ROUGE-2 / ROUGE-L:** No independent human-written, lawyer-approved reference prose summaries exist for these four documents. Computing ROUGE against self-generated text would violate independent evaluation principles.
- **Clarivex Client Metrics:** The 5 real client contracts (50-100 pages) and 2-lawyer ratings (target >= 4.0 / 5.0, Week 5) remain external client dependencies.
- **Small Held-Out Sample (`n = 1` annotated held-out contract):** `synthetic_heldout_supply.pdf` demonstrates an un-tuned document-level held-out check, NOT statistical generalisation across 50-100 page legal contracts.

## 5. Independent Workflow Status & Readiness Gate
- **COMPLETED:** Automated source-evidence audit ([`INDEPENDENT_QUALITY_AUDIT.md`](INDEPENDENT_QUALITY_AUDIT.md) — `0` unsupported `%` / `INR` tokens across all 4 PDFs), reproducible ROUGE evaluator (`evaluation/evaluate_rouge.py`), and submission readiness gate ([`SUBMISSION_READINESS.md`](SUBMISSION_READINESS.md) → `PARTIAL_READY_PENDING_HUMAN_INPUT`).
- **NOT EVALUATED:** ROUGE-1 / ROUGE-2 / ROUGE-L ([`ROUGE_EVALUATION_REPORT.md`](ROUGE_EVALUATION_REPORT.md), [`rouge_metrics.csv`](rouge_metrics.csv)).
- **PENDING HUMAN INPUT:** [`HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv`](HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv) (`0/24`), [`HUMAN_EVALUATION_TEMPLATE.csv`](HUMAN_EVALUATION_TEMPLATE.csv) (`0/24`), [`HUMAN_EVALUATION_RESULTS.md`](HUMAN_EVALUATION_RESULTS.md).
- **BLOCKED BY MISSING DATA:** 5 real Clarivex client contracts (`50–100` pages) and 2-lawyer ratings (`>= 4.0 / 5.0`).

## 6. Dataset Mismatch Notice (`aiml_user_churn.csv`)
`data/raw/aiml_user_churn.csv` (`50 x 11`, SaaS churn integers/categories, 0 legal text) is **excluded** from legal summarisation and evaluation. See `evaluation/DATASET_INSPECTION.md`.
