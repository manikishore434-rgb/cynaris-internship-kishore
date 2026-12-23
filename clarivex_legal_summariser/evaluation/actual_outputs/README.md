# Actual Local Ollama Summarisation Outputs (`llama3.2:3b`)

This folder separates **original raw model outputs** (preserved verbatim and unedited) from the **verified post-processed report**. Zero cloud APIs and zero mock responses were used to generate the model outputs.

## 1. Six-Page, Two-Chunk Representative Commercial MSA
- **Original Raw Model Output (preserved unchanged):** [representative_commercial_msa_analysis.md](representative_commercial_msa_analysis.md) (`6` pages, `6,422` chars, `2` overlapping chunks, `18/18` HTTP `200` calls, `num_predict=384`).
- **Execution Metadata & Log:** [representative_run_metadata.json](representative_run_metadata.json) | [representative_run_execution.log](representative_run_execution.log) *(wall `10,667.15s` included a `2h39m` laptop sleep; active CPU `~1,127s` across the other `17` calls)*.
- **Separate Verified Report (deterministic source-page fixes + manual Page 6 review):** [representative_commercial_msa_verified.md](representative_commercial_msa_verified.md)
  - Separated clause numbers from PDF page numbers using `evaluation/run_representative_verified.py` (**`12` reference corrections** logged; non-existent `Section 7.7` flagged `[Page unverified]`).
  - Removed contradictory trailing `### Not Found in the Contract` blocks from `Penalty Clauses` (retaining all 5 real provisions) and `Renewal Terms` (retaining all 7 items).
  - Clearly flagged the 4 raw `num_predict=384` truncation points (full `num_predict=1024` LLM rerun skipped per user instruction).
  - Appended **Page 6 Clauses `9.1–9.5`** strictly labelled as **Manual Source-Reference Review (NOT LLM-generated)**.

## 2. Earlier 4-Page Synthetic Dev & Held-Out Runs (Preserved Unchanged)
- [synthetic_dev_msa_analysis.md](synthetic_dev_msa_analysis.md) (`4` pages, `1` chunk, `398.98s`, key facts `16/17`, absent `Penalty Clauses` detected; Risk #8 SLA misattribution & Risk #10 contradiction documented).
- [synthetic_heldout_supply_analysis.md](synthetic_heldout_supply_analysis.md) (`4` pages, `1` chunk, `335.35s`, key facts `16/17`, absent `Renewal Terms` detected; Penalty `[Page 4]` vs `[Page 3]` off-by-one documented).

## 3. Dataset Inspection & Metrics
- Dataset mismatch audit: [../DATASET_INSPECTION.md](../DATASET_INSPECTION.md)
- Metrics table: [../evaluation_metrics.csv](../evaluation_metrics.csv)
