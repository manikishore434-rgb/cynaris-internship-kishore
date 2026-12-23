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

## 3. Data Preparation & PDF Processing
- **No confidential client contracts committed:** Real Clarivex PDFs (5 x 50–100 pages) have not yet been delivered.
- **Synthetic test set (`evaluation/create_synthetic_contracts.py` & `ground_truth.json`):** Two clearly labelled, non-confidential 4-page digital PDFs with separate facts, entities, and deliberately absent clauses:
  - *Development:* `synthetic_dev_msa.pdf` (absent clause: **Penalty Clauses**)
  - *Held-Out:* `synthetic_heldout_supply.pdf` (absent clause: **Renewal Terms**)
- **Extraction, cleaning & chunking:** PyMuPDF extracts text page-by-page (tracking empty and likely scanned PDFs). Preprocessor repairs broken line-break hyphens and strips repeated headers/footers only from the top/bottom 2 margin lines. Chunker groups/splits pages into ordered overlapping chunks (`chunk_chars=6000`, `overlap_chars=600`) carrying exact `[Page X]` tags.

## 4. Local LLM & Six Required Outputs
- **Runtime:** Ollama `0.40.25` on `http://127.0.0.1:11434` | **Model:** `llama3.2:3b` (`3.2B`, `Q4_K_M`, `1,925.85 MB` stored under `D:\ollama_models`, CPU only, default context `4096`).
- **Six outputs (`prompts/*.txt`):** (1) **Executive Summary**, (2) **Party-wise Obligations**, (3) **Termination Clauses**, (4) **Penalty Clauses**, (5) **Renewal Terms**, (6) **Flagged Risk Clauses** *(prefixed with `[AI-Generated Finding - Requires Professional Legal Review]`)*. Entirely absent categories return `"Not Found in the Contract."`

## 5. Actual Evaluation Results (`evaluation/evaluation_metrics.csv`)

### Real Local LLM Runs (`llama3.2:3b`, CPU — Pre-Prompt-Edit Evidence)
| Split | Contract | Pages / Chunks | Runtime | Key Fact Recall | Deliberately Absent Clause | Page Citations | Observed Errors |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Synthetic Dev** | `synthetic_dev_msa.pdf` | 4 / 1 | `399.01s` | `16 / 17` | Penalty → detected absent | 5/5 right pages (2 alt fmt) | Risk #8 SLA misattributed (`2.2` vs `2.1`); Risk #10 contradicted 45-day notice |
| **Synthetic Held-Out** | `synthetic_heldout_supply.pdf` | 4 / 1 | `335.38s` | `16 / 17` | Renewal → detected absent | 1 off-by-one (`[Page 4]` vs `[Page 3]`) | Off-by-one page tag; subjective "unbalanced" risk flag |

### Summary Metric Table (Matches `evaluation/evaluation_metrics.csv`)
| ID | Metric | Category | Measured Value | Status |
| --- | --- | --- | --- | --- |
| M-01 | Module imports (11 targets) | Automated | `11 / 11` | `MEASURED_PASS` |
| M-02 | Cloud API dependency scan | Automated | `0` hits | `MEASURED_PASS` |
| M-03 | Non-local Ollama URL blocking | Automated | Rejected (`ValueError`) | `MEASURED_PASS` |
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

## 6. What Worked
- Strictly offline Ollama integration (`llama3.2:3b` on `D:\ollama_models`, `0` cloud API calls).
- Caught and fixed two real bugs via unit tests: full-page margin filter deleting body text (`text_preprocessor.py`) and duplicate `[Page X]` prefix on oversized pages (`text_chunker.py`).
- Added missing-model pre-check (`summariser.py`) and partial/total chunk failure handling (`clause_extractor.py`, `risk_analyser.py`).
- Verified Streamlit dashboard startup (`HTTP 200 ok`) and all 6 tabs via `AppTest`, plus Markdown and A4 PDF report exports.

## 7. Known Errors & Limitations
- **3B model reasoning limits:** Off-by-one page citation (`[Page 4]` vs `[Page 3]`), SLA misattribution (`Client 2.2` vs `Vendor 2.1`), and self-contradiction on the 45-day non-renewal notice. Human lawyer review is mandatory.
- **Prompt wording refined (not yet re-run live):** Updated all 6 prompts to cite the immediately preceding `[Page X]` tag and output `"Not Found in the Contract."` only when an entire category is absent.
- **Hardware & disk constraints:** `~5.6–6.6 min` per 4-page contract on CPU (`15.65 GB` RAM, `1.10 GB` free while warm); `C:` had `0.09 GB` free during final QA (free space before larger runs; 50–100 page real LLM runtime not yet benchmarked).
- **Small evaluation set:** `n=2` synthetic 4-page PDFs cannot support generalisable precision/recall/F1 claims.

## 8. Pending Real Contract & Lawyer Evaluation
- Delivery of the **5 Clarivex sample contracts** (50–100 pages each) and confirmation of scan/OCR scope and clause definitions (`M-12`, `M-20`).
- **Two-lawyer evaluation** against the `>= 4.0 / 5.0` target (planned Week 5, `M-14`).
- No real client contract evaluation or lawyer validation has been completed yet.

## 9. Quick Run (Windows PowerShell)
```powershell
cd <repo-root>\clarivex_legal_summariser
..\venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
python main.py --check-ollama
python main.py --pdf <contract.pdf> --model llama3.2:3b
streamlit run app.py
```
Details: [WEEK_3_FINAL_COMPLETION_REPORT.md](WEEK_3_FINAL_COMPLETION_REPORT.md) | [WEEK_3_FINAL_COMPLETION_REPORT.pdf](WEEK_3_FINAL_COMPLETION_REPORT.pdf) | [pipeline_demo.ipynb](notebooks/pipeline_demo.ipynb).
*(Keep client PDFs, outputs, and confidential CSVs out of Git via `.gitignore`.)*
