# End-to-End Revision Summary — Week 3

## Objective
Address the Week 3 reviewer feedback requesting transparent `aiml_user_churn.csv` dataset suitability documentation, real/representative legal input text, actual local Ollama summarisation outputs, and verifiable end-to-end evidence — without modifying Week 1 / Week 2 deliverables or overwriting previous Week 3 raw evidence.

## Summary of Revision Evidence Included
1. **Open-source real legal input & LIVE Ollama execution (`CC BY 4.0`):** Common Paper Mutual NDA v1.0 downloaded verbatim from `https://github.com/CommonPaper/Mutual-NDA`, rendered cleanly to `input/common_paper_mutual_nda.pdf` (`3` pages, `9,069` chars, `0` empty pages, `2` overlapping chunks), and processed end-to-end via **actual local `llama3.2:3b`** (`18/18` HTTP `200`, `0` retries, `17/18` `done=stop`, Call `#18` truncated at `num_predict=640`, wall `1,123.42s` ≈ `18.7 min` CPU). Outputs: `actual_ollama_outputs/common_paper_mnda_raw.md` (immutable), `common_paper_mnda_verified.md` (separate audit report), `common_paper_mnda_metadata.json`, and `common_paper_mnda_execution.log`.
2. **Dataset suitability audit (`DATASET_SUITABILITY_REPORT.md`):** Directly verified `aiml_user_churn.csv` (`50 × 11`, `0` nulls, `0` duplicates, SaaS customer churn records, zero legal text) and documented honestly why it is unsuitable for legal contract summarisation.
3. **Additional genuine local Ollama outputs preserved verbatim (`actual_ollama_outputs/`):**
   - `representative_commercial_msa_analysis.md` (6 pages, 2 overlapping chunks, `18/18` HTTP `200` calls to `llama3.2:3b`, `Q4_K_M`, `D:\ollama_models`)
   - `representative_commercial_msa_verified.md` (separate post-processed report with `12` deterministic citation fixes, contradictory `Not Found` removal, truncation markers, and manual Page 6 review)
   - `representative_run_metadata.json` & `representative_run_execution.log`
   - `synthetic_dev_msa_analysis.md` & `synthetic_heldout_supply_analysis.md`
4. **Evaluation & source verification (`EVALUATION_AND_SOURCE_VERIFICATION.md`):** Clearly separates automated tests, deterministic checks, genuine local LLM audits (including real 3B errors on the MNDA), and pending real Clarivex client / lawyer evaluation.
5. **Reproducible script (`../run_revision_evidence.py`):** Builds `common_paper_mutual_nda.pdf` via `fpdf2` (zero overflow) and runs the existing Clarivex pipeline end-to-end against local Ollama.

## Processing Configuration (Executed `llama3.2:3b` Runs)
- **Endpoint:** `http://127.0.0.1:11434` (localhost-only; `0` cloud API calls)
- **Ollama Version:** `0.40.25` | **Model:** `llama3.2:3b` (`3.2B`, `Q4_K_M`, CPU, `D:\ollama_models`)
- **Common Paper MNDA (3p, 2-chunk LIVE run):** `chunk_chars=6600`, `overlap_chars=400`, `num_predict=640`, `timeout_seconds=360`, `temperature=0.1`, `calls=18`, `truncated=[18]`, `wall=1123.42s`
- **6-page, 2-chunk MSA config:** `chunk_chars=4200`, `overlap_chars=400`, `num_predict=384`, `temperature=0.1`
- **4-page, 1-chunk synthetic config:** `chunk_chars=6000`, `overlap_chars=600`, `temperature=0.1`

## Remaining External Dependencies / Limitations
- **3B model quality limits (observed on Common Paper MNDA):** Misclassified Sections 4 & 6 (Page 2) under `Penalty Clauses` (true answer: `Not Found in the Contract.`); omitted inline `[Page X]` tags in Sections 1–5; hit `num_predict=640` truncation on Call `#18` (`Flagged Risk Clauses`); left empty trailing `### Not Found` headings on Penalty & Renewal; subjective over-flagging of boilerplate. Human legal review remains mandatory.
- Five real Clarivex sample contracts (`50–100` pages) and two-lawyer rating (`>= 4.0 / 5.0` target, Week 5) remain pending.
- Development laptop `C:` drive has critically low free space (`~0.14 GB`); models remain safely on `D:\ollama_models`.
