# CLARIVEX – Offline AI Legal Contract Summariser (Week 3)

## 1. Objective
Build a strictly offline Python 3.11 pipeline that reads 50–100 page legal contracts via a local LLM (**Ollama**) and outputs six structured review sections to cut first-pass contract review time (3–4 hours baseline) with **zero cloud API calls**.

## 2. Architecture
```text
PDF Input (CLI main.py / Streamlit app.py)
  -> PDF Validation & Page-by-Page Extraction (PyMuPDF, pdf_extractor.py)
  -> Text Cleaning & Top/Bottom 2-Line Margin Stripping (text_preprocessor.py)
  -> Overlapping Page-Tagged Chunking [Page X] (text_chunker.py)
  -> Localhost-Only Ollama Inference (ollama_client.py, llama3.2:3b)
  -> Clause Extraction & Risk Flagging (clause_extractor.py, risk_analyser.py)
  -> Structured Markdown & A4 PDF Export (report_generator.py, fpdf2)
```
`OllamaClient` strictly allows `127.0.0.1`, `localhost`, and `::1` only (external URLs raise `ValueError`).

## 3. Dataset Inspection & Legal Inputs
- **`aiml_user_churn.csv` mismatch audit:** See [evaluation/DATASET_INSPECTION.md](evaluation/DATASET_INSPECTION.md). Direct inspection confirmed `aiml_user_churn.csv` is a `50 × 11` SaaS customer subscription churn table (`0` nulls, `0` duplicates, no legal text). It is **unrelated** to legal contract summarisation and is intentionally **not** fed into the Ollama pipeline.
- **Synthetic & representative legal test PDFs:**
  - `evaluation/create_synthetic_contracts.py` & `ground_truth.json` — two non-confidential 4-page digital PDFs (`synthetic_dev_msa.pdf`, absent `Penalty Clauses`; `synthetic_heldout_supply.pdf`, absent `Renewal Terms`).
  - `evaluation/run_representative_contract.py` — anonymized 6-page commercial MSA (`6,422` chars, `2` overlapping chunks: pages `1–3` & `3–6`).
- **Real Clarivex client contracts (`5 × 50–100 pages`):** Not yet delivered (kept excluded via `.gitignore`).

## 4. Local LLM & Six Required Outputs
- **Runtime:** Ollama `0.40.25` on `http://127.0.0.1:11434` | **Model:** `llama3.2:3b` (`3.2B`, `Q4_K_M`, `1,925.85 MB` under `D:\ollama_models`, CPU only, context `4096`).
- **Six outputs (`prompts/*.txt`):** (1) **Executive Summary**, (2) **Party-wise Obligations**, (3) **Termination Clauses**, (4) **Penalty Clauses**, (5) **Renewal Terms**, (6) **Flagged Risk Clauses** *(labelled `[AI-Generated Finding - Requires Professional Legal Review]`)*. Entirely absent categories return `"Not Found in the Contract."`

## 5. Actual Summarisation Outputs & Evaluation Results
**Verbatim raw outputs and the verified post-processed report are saved in [`evaluation/actual_outputs/`](evaluation/actual_outputs/):**
- **Original raw 6-page, 2-chunk output (unchanged):** [representative_commercial_msa_analysis.md](evaluation/actual_outputs/representative_commercial_msa_analysis.md) (`18/18` HTTP `200` calls, `exit 0`; active CPU `~18.8 min` across 17 non-sleep calls, wall `10,667.15s` due to laptop sleep; [metadata](evaluation/actual_outputs/representative_run_metadata.json) | [log](evaluation/actual_outputs/representative_run_execution.log))
- **Verified post-processed 6-page report:** [representative_commercial_msa_verified.md](evaluation/actual_outputs/representative_commercial_msa_verified.md) (`12` clause/page reference fixes, contradictory `Not Found` blocks removed, Page 6 Clauses `9.1–9.5` added as *Manual Source-Reference Review*, original `num_predict=384` truncation noted honestly)
- **Earlier 4-page synthetic runs:** [synthetic_dev_msa_analysis.md](evaluation/actual_outputs/synthetic_dev_msa_analysis.md) (`398.98s`, `16/17` facts, absent `Penalty` OK) | [synthetic_heldout_supply_analysis.md](evaluation/actual_outputs/synthetic_heldout_supply_analysis.md) (`335.35s`, `16/17` facts, absent `Renewal` OK)
- **Dataset inspection & metrics:** [DATASET_INSPECTION.md](evaluation/DATASET_INSPECTION.md) | [evaluation_metrics.csv](evaluation/evaluation_metrics.csv) | [actual_outputs/README.md](evaluation/actual_outputs/README.md)

### Summary Metric Table (Matches `evaluation/evaluation_metrics.csv`)
| ID | Metric | Category | Measured Value | Status |
| --- | --- | --- | --- | --- |
| M-01–M-03 | Imports, cloud scan, localhost URL block | Automated | `11/11`, `0` hits, `ValueError` | `MEASURED_PASS` |
| M-04–M-07 | 60-page PDF, margin clean, chunking, scan detect | Automated | All passed (bugs fixed) | `MEASURED_PASS` |
| M-08–M-09 | Mock end-to-end pipeline & MD/PDF export | Mock Only | `4/6` found, `2/6` Not Found | `MEASURED_PASS_MOCK_ONLY` |
| M-10 | Streamlit startup (`/_stcore/health`) | Automated | HTTP `200` (`ok`), `AppTest` 6 tabs | `MEASURED_PASS` |
| M-11 | Real Ollama local inference | Synthetic Dev + Held-Out | Pass (`~7.8 tok/s` probe; `~5.7–6.0 tok/s` run) | `MEASURED_PASS_SYNTHETIC` |
| M-13 | Synthetic key-fact recall | Synthetic Dev + Held-Out | Dev `16/17` \| Held-Out `16/17` | `MEASURED_SYNTHETIC_SMALL_SET` |
| M-15 | End-to-end runtime (4p CPU) | Synthetic Dev + Held-Out | Dev `399.01s` \| Held-Out `335.38s` | `MEASURED_SYNTHETIC_SMALL_SET` |
| M-16 | Missing-clause detection | Synthetic Dev + Held-Out | `2 / 2` detected | `MEASURED_SYNTHETIC_SMALL_SET` |
| M-17 | Page-reference accuracy | Synthetic Dev + Held-Out | Dev 5/5 \| Held-Out 1 off-by-one | `MEASURED_SYNTHETIC_WITH_ERRORS` |
| M-18 | Observed factual/consistency errors | Synthetic Dev + Held-Out | Dev `2` errors \| Held-Out `1` page error | `MEASURED_SYNTHETIC_WITH_ERRORS` |
| M-19 | Automated + mock unit suite (`tests/test_pipeline.py`) | Automated + Mock | `7 / 7` passed (`0.586s` CSV; `0.537s` rerun) | `MEASURED_PASS` |
| M-12 / M-20 | Real Clarivex contracts (5 × 50–100p) & precision/recall/F1 | Pending Real Client | `N/A` / `Not Evaluated` | `UNTESTED_PENDING_CONTRACTS` |
| M-14 | Two-lawyer rating (`>= 4.0 / 5.0` target) | Pending Real Client | `N/A` | `UNTESTED_PENDING_LAWYERS` |

## 6. What Worked & Known Limitations
- **Worked:** Offline-only Ollama execution (`0` cloud calls), fixed two genuine bugs via unit tests (`text_preprocessor.py` body-line deletion; `text_chunker.py` duplicate `[Page X]`), loud failure when model reload runs out of memory (HTTP `500`), Streamlit UI verified (`AppTest` + health check), actual Markdown outputs saved in repo.
- **Limitations:**
  - *3B model errors & token cap:* Dev Risk #8 misattributed Vendor SLA to `Client 2.2`; Dev Risk #10 contradicted the 45-day non-renewal notice; Held-Out Penalty cited `[Page 4]` vs `[Page 3]`; 6-page run saw `Termination` cite section numbers (`[Page 7.1]`–`[Page 7.4]`), `Penalty` append contradictory `Not Found` bullets, and `num_predict=384` truncate 4 section tails (cutting off Page 6 risks). Human lawyer review is mandatory.
  - *Hardware/disk:* `C:` stays tight (`~0.36 GB` free); closing Chrome raised free VM to `4.31 GB` enabling the 2-chunk run (`0.81 GB` free VM after warm run). Active CPU speed is `~25–80s` per call (`llama3.2:3b`).
  - *Pending client deliverables:* 5 Clarivex sample contracts (`M-12`, `M-20`) and Week 5 two-lawyer evaluation (`M-14`).

## 7. Quick Run (Windows PowerShell)
```powershell
cd <repo-root>\clarivex_legal_summariser
..\venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
python main.py --check-ollama
python main.py --pdf <contract.pdf> --model llama3.2:3b
streamlit run app.py
```
Details: [WEEK_3_FINAL_COMPLETION_REPORT.md](WEEK_3_FINAL_COMPLETION_REPORT.md) | [WEEK_3_FINAL_COMPLETION_REPORT.pdf](WEEK_3_FINAL_COMPLETION_REPORT.pdf) | [pipeline_demo.ipynb](notebooks/pipeline_demo.ipynb).
