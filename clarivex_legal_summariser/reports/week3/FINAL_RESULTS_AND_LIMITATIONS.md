# Clarivex Week 3 — Final Results and Limitations Report

**Milestone:** Week 3 — Summarisation Pipeline Using a Local LLM (Ollama)  
**Model & Runtime:** `llama3.2:3b` (`Q4_K_M`, `1,925.85 MB`, CPU, `D:\ollama_models`) via Ollama `0.40.25` (`http://127.0.0.1:11434`, zero cloud APIs)  
**Evaluation Artifacts:** [`evaluation/week3/metrics.csv`](../../evaluation/week3/metrics.csv) | [`metrics.json`](../../evaluation/week3/metrics.json) | [`heldout_manifest.csv`](../../evaluation/week3/heldout_manifest.csv) | [`evaluation_report.md`](../../evaluation/week3/evaluation_report.md)

---

## 1. Status Matrix (Honest Classification)

| Item | Status | Evidence |
| --- | --- | --- |
| Offline Ollama pipeline (`modules/*.py`, `main.py`, `app.py`) | **Completed** | Localhost-only guard, PyMuPDF extraction, cleaning, overlapping chunking, MD/PDF export, Streamlit dashboard |
| Real local LLM execution (`llama3.2:3b`, 4 contracts) | **Completed** | `outputs/week3/contract_01..04/` (`28/28` files) + immutable raw reports + live probe (`9.34s`, `done_reason=stop`) |
| Structured 6-category outputs & JSON provenance | **Completed** | `6` `.md` section files + `complete_summary.json` per contract |
| Automated unit, mock, & deliverable tests | **Completed** | `tests/test_pipeline.py` (`8/8`) + `tests/test_week3_outputs.py` |
| Document-level held-out evaluation (`contract_04`) | **Partially Completed** | Real un-tuned held-out run (`16/17` key facts) completed; small sample (`n=1` annotated held-out synthetic fixture) |
| Clause-level presence & operational metrics | **Completed** | Recomputed deterministically via `evaluation/build_week3_package.py` |
| Semantic prose metrics (`ROUGE-1`, `ROUGE-2`, `ROUGE-L`) | **Not Evaluated** | No independent human-written reference prose summaries exist |
| Real Clarivex client contracts (`5 × 50–100` pages) | **Blocked by Missing Data** | Awaiting client delivery (excluded from public repo via `.gitignore`) |
| Two-lawyer accuracy rating (target `>= 4.0 / 5.0`) | **Blocked by Missing Data** | Scheduled for Week 5 pending rubric and real client contracts |
| `aiml_user_churn.csv` as legal contract input | **Excluded (Dataset Mismatch)** | Verified `50 × 11` SaaS customer churn CSV with zero legal text ([DATASET_INSPECTION.md](../../evaluation/DATASET_INSPECTION.md)) |

---

## 2. Work Completed & Real Summarisation Outputs

Four distinct, non-confidential legal PDFs were executed end-to-end through the real local `llama3.2:3b` Ollama pipeline (`0` cloud calls, `0` mock substitutions). Original raw evidence files remain unaltered; structured outputs are saved under `outputs/week3/`:

1. **`outputs/week3/contract_01/` — `common_paper_mutual_nda.pdf`** (*public real legal template, `CC BY 4.0`*, `3` pages, `2` chunks, `18/18` HTTP `200`, `1,123.42s`, `1` truncated call `#18`):
   - Note: upstream `Mutual-NDA-coverpage.md` states `Version 1.0`, while `Mutual-NDA.md` footer states `Version 1.1`.
   - Captured purpose, `1 year(s)` default term, unpopulated cover fields, IP retention (`Section 7`), irreparable harm (`Section 10`), termination on written notice (`Section 5`), and Renewal `Not specified` fields.
   - **Real error caught:** Misclassified Sections 4 & 6 (`Page 2`) under `Penalty Clauses` (true result: absent).
2. **`outputs/week3/contract_02/` — `representative_commercial_msa.pdf`** (*anonymized commercial MSA*, `6` pages, `2` chunks, `18/18` HTTP `200`, `~1,127s` active CPU; wall `10,667.15s` incl. laptop sleep):
   - Captured parties, `01 April 2026`, INR fees (`18,00,000`, `3,00,000`), `99.5%` SLA, 4 termination grounds, 5 penalty/credit/interest terms, and renewal terms (`24m`/`12m`/`60d`/`8%`/`90d`).
   - **Real errors caught:** `num_predict=384` truncated 4 tails; Termination emitted `[Page 7.1]`–`[Page 7.4]` and non-existent `[Page 7.7]`; Penalty & Renewal appended contradictory trailing `Not Found` blocks.
3. **`outputs/week3/contract_03/` — `synthetic_dev_msa.pdf`** (*`development` split*, `4` pages, `1` chunk, `398.98s`, `ground_truth.json` annotated):
   - `16/17` expected key facts matched (`0.9412`); absent `Penalty Clauses` semantically reported absent (wrapped in prose).
   - **Real errors caught:** Risk #8 misattributed Vendor SLA to `Client 2.2`; Risk #10 contradicted the 45-day non-renewal notice.
4. **`outputs/week3/contract_04/` — `synthetic_heldout_supply.pdf`** (*`held_out` split*, `4` pages, `1` chunk, `335.35s`, `ground_truth.json` annotated):
   - `16/17` expected key facts matched (`0.9412`); absent `Renewal Terms` semantically reported absent (wrapped in prose).
   - **Real error caught:** `Penalty Clauses` cited `[Page 4]` instead of `[Page 3]` (off-by-one).

---

## 3. Actual Metric Table (Matches `evaluation/week3/metrics.csv`)

| Category | Metric | Measured Value | Denominator | Status |
| --- | --- | --- | --- | --- |
| Clause Presence (Strict exact-string) | Precision / Recall / F1 | `0.875 / 1.0 / 0.9333` | `TP=21, FP=3, TN=0, FN=0` | `MEASURED` |
| Clause Presence (Semantic absence review) | Precision / Recall / F1 | `0.9545 / 1.0 / 0.9767` | `TP=21, FP=1, TN=2, FN=0` | `MEASURED` |
| Key-Fact Recall (`development`, `contract_03`) | Substring match | `0.9412` | `16 / 17` | `MEASURED_SMALL_SET` |
| Key-Fact Recall (`held_out`, `contract_04`) | Substring match | `0.9412` | `16 / 17` | `MEASURED_SMALL_SET` |
| Operational | Output completeness rate | `1.0` | `28 / 28` files | `MEASURED` |
| Operational | Six-section generation success | `1.0` | `24 / 24` sections | `MEASURED` |
| Operational | Document extraction success | `1.0` | `4 / 4` PDFs | `MEASURED` |
| Operational | Ollama HTTP success rate | `1.0` | `48 / 48` calls | `MEASURED` |
| Operational | Truncated call rate | `0.1042` | `5 / 48` calls | `MEASURED_WITH_LIMITATIONS` |
| Operational | Avg active chunk time (CPU) | `497.46 s/chunk` | `6` chunks | `MEASURED` |
| Source Traceability | Section citation coverage | `0.5833` | `14 / 24` sections | `MEASURED_WITH_GAPS` |
| Source Traceability | Valid integer `[Page X]` rate | `0.9091` | `80 / 88` tags | `MEASURED_WITH_ERRORS` |
| Semantic Prose Quality | ROUGE-1 / ROUGE-2 / ROUGE-L | `NOT_EVALUATED` | N/A | `NOT_EVALUATED_NO_REFERENCE` |
| Client Acceptance | Real client contracts (5 × 50–100p) | `NOT_EVALUATED` | `0 / 5` | `BLOCKED_PENDING_CLIENT_DATA` |
| Client Acceptance | Two-lawyer avg rating (`>= 4.0 / 5.0`) | `NOT_EVALUATED` | target `>= 4.0` | `BLOCKED_PENDING_LAWYERS` |

*Note on citation audit:* `contract_01` contained 1 literal prompt-echo `[Page X]` in the intro line of `Flagged Risk Clauses`; `contract_02` contained 7 clause-style `[Page 7.x]` / `[Page 6.2]` tags in `Termination Clauses`. Valid integer tags do **not** guarantee semantic page accuracy (e.g., `contract_04` Penalty cited `[Page 4]` vs actual `[Page 3]`).

---

## 4. Technical & Dataset Limitations

1. **Small local model (`llama3.2:3b`, CPU-only):** Exhibits false positives on absent clauses (`contract_01` Penalty), clause/page confusion (`contract_02` `[Page 7.x]`), off-by-one page errors (`contract_04`), occasional factual contradictions (`contract_03` Risk #8/#10), verbose prose around `"Not Found"`, and subjective over-flagging of standard boilerplate.
2. **Token cap truncation:** `num_predict=384` truncated 4 section tails in `contract_02`; `num_predict=640` still truncated 1 consolidation call (`#18`) in `contract_01`.
3. **Hardware & speed constraints:** CPU inference averages **`497.46 s/chunk`** (`~18.7 min` for a 3-page, 2-chunk NDA). Full `50–100` page contracts will require longer runtime, a larger GPU/host machine, or a stronger local model (`7B–8B+` quantized). Development `C:` drive has limited free space (`~0.60 GB`); Ollama models remain on `D:\ollama_models`.
4. **No OCR yet:** Scanned/image-only PDFs are safely detected and halted (`is_likely_scanned=True`), awaiting OCR support if client contracts are scanned.
5. **Dataset limitations:** Only `n=4` non-confidential legal PDFs (`3–6` pages) exist locally (`n=1` annotated held-out synthetic fixture); no human reference prose summaries exist for ROUGE; 5 real Clarivex contracts and 2-lawyer ratings remain pending.

---

## 5. Pending Evaluation Dependencies & Independent Workflow

- **COMPLETED:** Real offline `llama3.2:3b` pipeline & `28/28` structured outputs (`outputs/week3/`), document-level split manifest, automated metrics (`metrics.csv`), independent source-evidence audit (`INDEPENDENT_QUALITY_AUDIT.md`: **`0` unsupported `%` / `INR` tokens** across 4 PDFs), reproducible ROUGE evaluator (`evaluation/evaluate_rouge.py`), and submission readiness gate (`SUBMISSION_READINESS.md` → `PARTIAL_READY_PENDING_HUMAN_INPUT`).
- **NOT EVALUATED:** **ROUGE-1 / ROUGE-2 / ROUGE-L** (`rouge_metrics.csv`, `ROUGE_EVALUATION_REPORT.md`). Zero independent human-written prose references exist.
- **PENDING HUMAN INPUT:** Complete [`HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv`](../../evaluation/week3/HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv) per [`REFERENCE_ANNOTATION_GUIDELINES.md`](../../evaluation/week3/REFERENCE_ANNOTATION_GUIDELINES.md) (then run `python evaluation/evaluate_rouge.py --split held_out`), and collect independent 1–5 ratings in [`HUMAN_EVALUATION_TEMPLATE.csv`](../../evaluation/week3/HUMAN_EVALUATION_TEMPLATE.csv) per [`HUMAN_EVALUATION_GUIDELINES.md`](../../evaluation/week3/HUMAN_EVALUATION_GUIDELINES.md) (results tracker: [`HUMAN_EVALUATION_RESULTS.md`](../../evaluation/week3/HUMAN_EVALUATION_RESULTS.md)).
- **BLOCKED BY MISSING DATA:** Five real Clarivex sample contracts (`50–100` pages) and two-lawyer ratings targeting `>= 4.0 / 5.0` (scheduled Week 5).

## 6. Recommended Next Steps (Week 4–5)

- Test a stronger local model (e.g., `mistral:7b` or `llama3.1:8b` on higher-RAM hardware) with higher `num_predict` (`>= 1024`) to reduce truncation and misclassification.
- Enforce stricter structured JSON output (or Ollama `format` schema) to eliminate prose around `"Not Found in the Contract."` and keep clause numbers separate from `[Page X]`.
- Add deterministic post-extraction source-page validation against PyMuPDF page text before report export.
- Run full evaluation on Clarivex's 5 client contracts (`50–100` pages) and record two-lawyer rubric ratings (`evaluate_lawyer_ratings()` in `evaluation/evaluate_outputs.py`).
