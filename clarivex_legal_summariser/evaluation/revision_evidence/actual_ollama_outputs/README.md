# Actual Local Ollama Summarisation Outputs (`llama3.2:3b`)

This directory stores **genuine, unedited local Ollama outputs** separately from **verified post-processed reports**. Zero cloud APIs and zero mock responses were used to produce any raw LLM file below.

## 1. Common Paper Mutual NDA v1.0 (`CC BY 4.0`, Real Public Legal Template)
- **Immutable Raw Model Output:** [common_paper_mnda_raw.md](common_paper_mnda_raw.md) (`3` pages, `9,069` chars, `2` overlapping chunks, `chunk_chars=6600`, `overlap_chars=400`, `num_predict=640`, `18/18` HTTP `200`, `17/18` `done=stop`, Call `#18` truncated at `done=length`, wall `1,123.42s` ≈ `18.7 min` CPU).
- **Execution Metadata & Log:** [common_paper_mnda_metadata.json](common_paper_mnda_metadata.json) | [common_paper_mnda_execution.log](common_paper_mnda_execution.log)
- **Separate Verified Report:** [common_paper_mnda_verified.md](common_paper_mnda_verified.md) — preserves raw LLM text and flags:
  - **Penalty Clauses misclassification:** True result is `Not Found in the Contract.`; `llama3.2:3b` erroneously listed Sections 4 & 6 (Page 2) under Penalty Clauses.
  - **Citation check:** Sections 1–5 lacked inline `[Page X]` tags; all complete `[Page X]` tags in Section 6 matched the verified 3-page PDF map (`0` mismatches).
  - **Call `#18` truncation:** `Flagged Risk Clauses` consolidation stopped at `num_predict=640` (`done_reason=length`) at final characters `[Page`.
  - **Empty trailing headings:** Removed empty `### Not Found in the Contract` headings left on Penalty Clauses and Renewal Terms in the raw output.

## 2. Six-Page, Two-Chunk Representative Commercial MSA
- **Original Raw Model Output (preserved unchanged):** [representative_commercial_msa_analysis.md](representative_commercial_msa_analysis.md) (`6` pages, `6,422` chars, `2` overlapping chunks, `18/18` HTTP `200`, `num_predict=384`).
- **Execution Metadata & Log:** [representative_run_metadata.json](representative_run_metadata.json) | [representative_run_execution.log](representative_run_execution.log) *(wall `10,667.15s` included `2h39m` laptop sleep; active CPU `~1,127s` across the other `17` calls)*.
- **Separate Verified Report:** [representative_commercial_msa_verified.md](representative_commercial_msa_verified.md) (`12` deterministic clause/page citation fixes, contradictory `Not Found` removal, truncation markers, and Page 6 Clauses `9.1–9.5` labelled *Manual Source-Reference Review*).

## 3. Earlier 4-Page Synthetic Dev & Held-Out Runs (Preserved Unchanged)
- [synthetic_dev_msa_analysis.md](synthetic_dev_msa_analysis.md) (`4` pages, `1` chunk, `398.98s`, key facts `16/17`, absent `Penalty Clauses` detected; Risk #8 SLA misattribution & Risk #10 contradiction documented).
- [synthetic_heldout_supply_analysis.md](synthetic_heldout_supply_analysis.md) (`4` pages, `1` chunk, `335.35s`, key facts `16/17`, absent `Renewal Terms` detected; Penalty `[Page 4]` vs `[Page 3]` off-by-one documented).

## 4. Related Audit & Metric Files
- Source & licence attribution: [../SOURCE_AND_LICENSE.md](../SOURCE_AND_LICENSE.md)
- Evaluation & source-reference audit: [../EVALUATION_AND_SOURCE_VERIFICATION.md](../EVALUATION_AND_SOURCE_VERIFICATION.md)
- Dataset mismatch audit (`aiml_user_churn.csv`): [../DATASET_SUITABILITY_REPORT.md](../DATASET_SUITABILITY_REPORT.md)
- Metrics table: [../../evaluation_metrics.csv](../../evaluation_metrics.csv)
