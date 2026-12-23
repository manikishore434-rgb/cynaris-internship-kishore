# Week 3 Revision Evidence Package (`revision_evidence/`)

This directory preserves **non-destructive revision evidence** addressing Week 3 reviewer feedback without overwriting previous outputs in `../actual_outputs/`.

## Directory Contents
- **`SOURCE_AND_LICENSE.md`** — Attribution, URLs, and **CC BY 4.0** licence for Common Paper Mutual NDA v1.0.
- **`DATASET_SUITABILITY_REPORT.md`** — Verified inspection of `aiml_user_churn.csv` (`50 × 11`) explaining why customer churn records are unsuitable for legal summarisation.
- **`EVALUATION_AND_SOURCE_VERIFICATION.md`** — Automated, deterministic, and manual audit of real `llama3.2:3b` outputs across all six required categories.
- **`END_TO_END_SUMMARY.md`** — Concise end-to-end execution summary, configs, and honest limitations.
- **`input/`** — Unaltered Common Paper Mutual NDA v1.0 Markdown files (`Mutual-NDA-coverpage.md`, `Mutual-NDA.md`, `common_paper_source_README.md`) and rendered A4 PDF (`common_paper_mutual_nda.pdf`, `3` pages, `9,069` chars, `0` empty pages, `3` overlapping chunks).
- **`actual_ollama_outputs/`** — Copies of the genuine, already-executed `llama3.2:3b` reports, execution log, metadata JSON, and separate verified report.

## Reproducing the Common Paper MNDA Live Run
```powershell
cd <repo-root>\clarivex_legal_summariser
..\venv\Scripts\Activate.ps1
python evaluation/run_revision_evidence.py
```
*(Live Ollama inference on `common_paper_mutual_nda.pdf` was skipped in this revision per user instruction; no fabricated LLM summary is included for it.)*
