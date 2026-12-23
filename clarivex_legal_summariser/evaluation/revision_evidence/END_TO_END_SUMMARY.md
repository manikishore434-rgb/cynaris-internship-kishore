# End-to-End Revision Summary — Week 3

## Objective
Address the Week 3 reviewer feedback requesting transparent `aiml_user_churn.csv` dataset suitability documentation, real/representative legal input text, actual local Ollama summarisation outputs, and verifiable end-to-end evidence — without modifying Week 1 / Week 2 deliverables or overwriting previous Week 3 raw evidence.

## Summary of Revision Evidence Included
1. **Open-source real legal input (`CC BY 4.0`):** Common Paper Mutual NDA v1.0 downloaded verbatim from `https://github.com/CommonPaper/Mutual-NDA` and rendered cleanly to `input/common_paper_mutual_nda.pdf` (`3` pages, `9,069` extracted chars, `0` empty pages, `3` overlapping chunks verified via PyMuPDF + `text_chunker.py`). *(Live Ollama inference on this newly added MNDA PDF was skipped by user instruction — no fabricated output is included.)*
2. **Dataset suitability audit (`DATASET_SUITABILITY_REPORT.md`):** Directly verified `aiml_user_churn.csv` (`50 × 11`, `0` nulls, `0` duplicates, SaaS customer churn records, zero legal text) and documented honestly why it is unsuitable for legal contract summarisation.
3. **Genuine local Ollama outputs preserved verbatim (`actual_ollama_outputs/`):**
   - `representative_commercial_msa_analysis.md` (6 pages, 2 overlapping chunks, `18/18` HTTP `200` calls to `llama3.2:3b`, `Q4_K_M`, `D:\ollama_models`)
   - `representative_commercial_msa_verified.md` (separate post-processed report with `12` deterministic citation fixes, contradictory `Not Found` removal, truncation markers, and manual Page 6 review)
   - `representative_run_metadata.json` & `representative_run_execution.log`
   - `synthetic_dev_msa_analysis.md` & `synthetic_heldout_supply_analysis.md`
4. **Evaluation & source verification (`EVALUATION_AND_SOURCE_VERIFICATION.md`):** Clearly separates automated tests, deterministic checks, genuine local LLM audits, and pending real Clarivex client / lawyer evaluation.
5. **Reproducible script (`../run_revision_evidence.py`):** Builds `common_paper_mutual_nda.pdf` via `fpdf2` (zero overflow) and runs the existing Clarivex pipeline against local Ollama whenever desired.

## Processing Configuration (Executed `llama3.2:3b` Runs)
- **Endpoint:** `http://127.0.0.1:11434` (localhost-only; `0` cloud API calls)
- **Ollama Version:** `0.40.25` | **Model:** `llama3.2:3b` (`3.2B`, `Q4_K_M`, CPU, `D:\ollama_models`)
- **6-page, 2-chunk config:** `chunk_chars=4200`, `overlap_chars=400`, `num_predict=384`, `temperature=0.1`
- **4-page, 1-chunk config:** `chunk_chars=6000`, `overlap_chars=600`, `temperature=0.1`
- **Common Paper MNDA ingestion config:** `chunk_chars=5200`, `overlap_chars=400` (`3` chunks, `num_predict=768` configured in runner)

## Remaining External Dependencies / Limitations
- Live `llama3.2:3b` inference on `common_paper_mutual_nda.pdf` was skipped by user instruction (can be executed anytime via `python evaluation/run_revision_evidence.py`).
- Five real Clarivex sample contracts (`50–100` pages) and two-lawyer rating (`>= 4.0 / 5.0` target, Week 5) remain pending.
- Development laptop `C:` drive has limited free space (`~0.14 GB`); models remain safely on `D:\ollama_models`.
