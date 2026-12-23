# Week 3 Final Completion Report — Clarivex Legal Services

**Project:** Offline AI-Powered Contract Summarisation System  
**Client:** Clarivex Legal Services (Mumbai, 30 lawyers)  
**Intern:** Kishore M, AI/ML Intern, Cynaris Solutions  
**Milestone:** Week 3 — Summariser Pipeline Using a Local LLM (Ollama)  
**Project Folder:** `clarivex_legal_summariser/`  
**Date:** 23 December 2026  
**Overall Status:** **PARTIALLY COMPLETE** *(technical pipeline, offline Ollama integration, automated/mock regression suite, Streamlit UI verification, and real `llama3.2:3b` synthetic tests are complete; real 50–100 page Clarivex contract evaluation and two-lawyer scoring remain blocked pending client inputs).*

> **Integrity Statement:** Every metric, test result, latency measurement, and error observation below comes directly from actual executions on this machine. No accuracy percentages, F1 scores, client contract results, or lawyer ratings have been fabricated.

---

## 1. Project Overview

Clarivex Legal Services' associates spend 3–4 hours on first-pass review of 50–100 page agreements. Week 3 delivers a **strictly offline** Python 3.11 contract summarisation pipeline using **Ollama** on localhost (`http://127.0.0.1:11434`), PyMuPDF PDF extraction, overlapping context-safe chunking, structured extraction across six required legal categories, Markdown/PDF report export, and a Streamlit dashboard titled **CLARIVEX – AI LEGAL CONTRACT ANALYSER**.

---

## 2. System Architecture

```text
PDF Input (CLI main.py / Streamlit app.py)
  -> PDF Validation & Page-by-Page Extraction (modules/pdf_extractor.py, PyMuPDF)
     [empty page tracking + scanned/image-only PDF detection]
  -> Text Cleaning & Margin Header/Footer Removal (modules/text_preprocessor.py)
  -> Overlapping Page-Tagged Chunking (modules/text_chunker.py)
     [preserves [Page X] markers; target 6,000 chars, overlap 600 chars]
  -> Localhost-Only Ollama Inference (modules/ollama_client.py, llama3.2:3b)
     [blocks non-local URLs; timeout, connection, JSON & empty-output guards]
  -> Clause Extraction & Risk Analysis (clause_extractor.py, risk_analyser.py)
     [partial chunk failure warning; loud error if all chunks fail]
  -> Pipeline Orchestration (modules/summariser.py)
  -> Structured Markdown & A4 PDF Export (modules/report_generator.py, fpdf2)
```

---

## 3. Ollama & Environment Configuration

- **OS / CPU / GPU:** Windows 11, `Intel(R) Core(TM) 5 120U`, integrated `Intel(R) Graphics` (CPU inference only, `size_vram: 0`).
- **RAM:** `15.65 GB` total (`3.20 GB` free during final QA; `1.10 GB` free after warm model inference).
- **Disk Space:** `C:` **`0.11 GB` free** *(critical — pagefile pressure during loaded inference)*; `D:` **`141.06 GB` free**; `E:` **`119.69 GB` free**.
- **Ollama Version:** `0.40.25`, API endpoint `http://127.0.0.1:11434`.
- **Model Storage:** User env var `OLLAMA_MODELS=D:\ollama_models` (`10` files, `1,925.85 MB` on `D:`; **`0` files** in `%USERPROFILE%\.ollama\models`).
- **Installed Model:** `llama3.2:3b` (`3.2B` params, `Q4_K_M`, runtime footprint `2.39 GiB`, default context `4096`).

---

## 4. Implementation Details & Six Output Categories

| Module / File | Role |
| --- | --- |
| `app.py` | Streamlit dashboard (`CLARIVEX – AI LEGAL CONTRACT ANALYSER`) with upload, metadata metrics, Ollama status, model selector, chunk sliders, progress bar, 6 tabs, and MD/PDF downloads. |
| `main.py` | CLI entry point supporting `--check-ollama`, `--pdf`, `--model`, `--output-dir`, `--chunk-chars`, and `--overlap-chars`. |
| `modules/pdf_extractor.py` | Validates `.pdf` header/non-empty/unencrypted files; extracts text page-by-page; detects empty and likely scanned PDFs. |
| `modules/text_preprocessor.py` | Removes null bytes, repairs line-break hyphens, normalises whitespace, strips repeated top/bottom 2 margin lines only. |
| `modules/text_chunker.py` | Groups/splits pages into ordered overlapping chunks preserving `[Page X]` markers for 50–100 page documents. |
| `modules/ollama_client.py` | Strict localhost-only REST client (`127.0.0.1`, `localhost`, `::1`); handles timeouts, refused connections, bad JSON, empty responses. |
| `modules/clause_extractor.py` | Loads templates from `prompts/`; extracts categories 1–5; handles partial chunk failures; consolidates multi-chunk output. |
| `modules/risk_analyser.py` | Extracts category 6 with mandatory `DISCLAIMER:` and `[AI-Generated Finding - Requires Professional Legal Review]` labels. |
| `modules/summariser.py` | Orchestrates full flow, blocks scanned PDFs, verifies Ollama availability and requested model installation before running. |
| `modules/report_generator.py` | Generates UTF-8 Markdown and Latin-1-safe A4 PDF reports with metadata and all 6 sections. |
| `evaluation/evaluate_outputs.py` | Pandas helpers for 6-clause coverage checklists and 2-lawyer rating aggregation (`>= 4.0 / 5.0` target). |

**Six Required Output Categories (`prompts/*.txt`):**
1. **Executive Summary** (`executive_summary.txt`)
2. **Party-wise Obligations** (`obligations.txt`)
3. **Termination Clauses** (`termination.txt`)
4. **Penalty Clauses** (`penalties.txt`)
5. **Renewal Terms** (`renewal.txt`)
6. **Flagged Risk Clauses** (`risk_analysis.txt`)

*(Missing entire categories must return `"Not Found in the Contract."`)*

---

## 5. Bugs Fixed & Known Model Error Investigation

### Code Bugs Fixed
1. **Body-line deletion bug (`modules/text_preprocessor.py`):** Full-page repeated-line filtering previously stripped 84% of a 60-page test PDF (`45,412` → `7,062` chars). Fixed by limiting detection/removal to the top 2 and bottom 2 margin lines (`MARGIN_LINE_WINDOW = 2`).
2. **Duplicate `[Page X]` tag (`modules/text_chunker.py`):** Splitting an oversized single page previously prepended `[Page X]` twice. Fixed by splitting `page.text` and prepending `[Page X]\n` once.
3. **Missing-model pre-check (`modules/summariser.py`):** Added upfront validation against `client.list_models()`.
4. **Partial chunk failure handling (`clause_extractor.py`, `risk_analyser.py`):** Skips transient failed chunks with a `[Partial Processing Warning]`; raises `OllamaError` if all chunks fail.
5. **CSV quoting (`evaluation/evaluation_metrics.csv` line 18):** Quoted comma inside `M-17` notes so `pandas.read_csv` parses all 20 rows cleanly.

*Minor non-blocking code observation:* `_is_not_found()` helper is duplicated in `clause_extractor.py` and `risk_analyser.py`; left intact to avoid unnecessary refactoring.

### Investigation of the 4 Documented `llama3.2:3b` Errors
| Observed Error | Root Cause Classification | Action Taken |
| --- | --- | --- |
| Vendor 99.5% SLA attributed to `Client 2.2` (Dev Risk #8) | **3B model reasoning limitation** (source correctly says `2.1 Vendor Obligations`) | Documented honestly; added instruction in `risk_analysis.txt` to double-check party & section number. |
| Contradictory 45-day non-renewal notice (Dev Risk #10 vs Section 5) | **3B model self-contradiction** (source clearly states 45 days on Page 4) | Documented honestly; underscores mandatory human lawyer review. |
| Penalty Clauses cited `[Page 4]` instead of `[Page 3]` (Held-Out) | **3B model citation error** (chunker placed `[Page 3]` directly above clause 4) | Updated all 6 prompts to cite the *exact immediately preceding `[Page X]` marker*; not yet re-run due to `0.11 GB` free `C:`. |
| Trailing `"Not Found in the Contract."` inside populated sections | **Prompt wording ambiguity** | Surgically clarified all 6 prompts: output `"Not Found in the Contract."` *only* when the entire category is absent; use `"Not specified"` for missing sub-items. *(Not yet re-run on live LLM.)* |

---

## 6. Test & Verification Results

### A. Automated Regression Tests (`tests/test_pipeline.py` — 4/4 PASS, `0.537s` total suite)
- `test_invalid_and_empty_pdf_rejected`: **PASS**
- `test_scanned_pdf_detected_and_large_pdf_chunked` (60 pages, empty page 10, repeated margin header, hyphen repair, chunk ordering): **PASS**
- `test_oversized_single_page_has_no_duplicate_page_tag`: **PASS**
- `test_ollama_client_rejects_cloud_urls_and_handles_errors` (cloud URL, timeout, connection refused, malformed JSON, empty response): **PASS**
- Additional automated checks: `black --check` **`14/14` clean**, `6/6` prompt placeholders valid, **`0` cloud API or secret hits**, `evaluation_metrics.csv` parsed cleanly (`20` rows × `9` cols).

### B. Mock-Based Integration Tests (`tests/test_pipeline.py` — 3/3 PASS)
- `test_unavailable_ollama_and_missing_model_fail_cleanly`: **PASS**
- `test_partial_chunk_failure_handled_and_all_failed_raises`: **PASS**
- `test_mock_end_to_end_pipeline_and_reports` (all 6 categories, `[Page X]`, `"Not Found in the Contract."`, MD/PDF export + PyMuPDF re-read, coverage & rating helpers): **PASS**

*(Mock tests verify orchestration only — NOT real LLM accuracy.)*

### C. Streamlit Verification (`app.py` — PASS)
- Headless server (`127.0.0.1:8510`): `/_stcore/health` returned **`HTTP 200 ok`**.
- `streamlit.testing.v1.AppTest`:
  - Initial render: **0 exceptions**, detected live model `llama3.2:3b`, showed `"Ollama connected (localhost)"`, sliders (`6000` / `600`), and upload section.
  - Populated render (loaded with real saved `synthetic_dev_msa.pdf` output): **0 exceptions**, rendered **all 6 tabs** (`Executive Summary`, `Party-wise Obligations`, `Termination Clauses`, `Penalty Clauses`, `Renewal Terms`, `Flagged Risk Clauses`), completion banner, legal-review warning, and download controls.

### D. Real Local LLM Evaluation Results (`llama3.2:3b`, `Q4_K_M`, CPU, Pre-Prompt-Edit Evidence Preserved)
| Contract (Split) | Pages / Chunks | Wall Time | Key Fact Recall | Deliberately Absent Clause | Page Citation Check | Observed Errors |
| --- | --- | --- | --- | --- | --- | --- |
| `synthetic_dev_msa.pdf` (development) | `4` / `1` | **`399.01s`** (~6.65 min) | `16 / 17` | `Penalty Clauses` → detected absent | 5/5 right pages (2 alt `[Page X, Y.Z]`) | Risk #8 misattribution; Risk #10 contradiction |
| `synthetic_heldout_supply.pdf` (held-out) | `4` / `1` | **`335.38s`** (~5.59 min) | `16 / 17` | `Renewal Terms` → detected absent | **1 off-by-one:** Penalty cited `[Page 4]` vs `[Page 3]` | Off-by-one page tag; subjective "unbalanced" flag |

- Basic cold-start probe: **`11.48s`** (`6.85s` load, `30` tokens in `3.86s`, **`~7.8 tok/s`**).
- Pipeline generation throughput: **`~5.7–6.0 tok/s`** on CPU (`prompt processing ~46.2 tok/s`).
- Preserved outputs in local secondary-drive test directory (`<local-D-drive-test-outputs>\`): `real_eval_results.json`, `synthetic_dev_msa_analysis.{md,pdf}` (`4p`), `synthetic_heldout_supply_analysis.{md,pdf}` (`3p`).

### E. Client Evaluation Status (`aiml_user_churn.csv` & Sample Contracts)
- **`aiml_user_churn.csv`:** Week 1 confirmed this `50 × 11` customer churn file is unrelated to legal contracts; excluded from the pipeline.
- **5 Clarivex sample contracts (50–100 pages):** **BLOCKED** — not yet delivered.
- **Two-lawyer rating (`>= 4.0 / 5.0` target):** **BLOCKED** — scheduled for Week 5.

---

## 7. Known Limitations & External Dependencies

1. **`C:` drive critically low (`0.11 GB` free):** Must free space on `C:` before heavy workloads, model upgrades, or re-running live LLM evaluation. Keep temporary/output files on `D:` (`141.06 GB` free).
2. **RAM & CPU latency:** Only `1.10 GB` free RAM remained after warm inference; ~`5.6–6.6 min` per 4-page contract on CPU implies multi-chunk 50–100 page agreements will be slow without GPU or higher RAM.
3. **3B model reasoning quality:** Small quantised models (`llama3.2:3b`) produce occasional citation drift and misattributions; `mistral:7b` or `llama3:8b` should be evaluated on stronger hardware with mandatory lawyer review.
4. **Prompt refinement not yet re-tested live:** Updated `prompts/*.txt` files were validated for placeholders and syntax; re-running live `llama3.2:3b` evaluation waits until `C:` has safe disk headroom.
5. **Small sample size (`n=2` synthetic 4-page PDFs):** Insufficient for reliable precision/recall/F1 generalisation claims.
6. **External client dependencies:** Delivery of the 5 Clarivex sample contracts, scan status / OCR decision, written clause definitions, and lawyer 1–5 scoring rubric.

---

## 8. Final Repository Audit & Milestone Assessment

- **Week 1 & Week 2 deliverables:** Confirmed **untouched** via `git status`.
- **Secrets / cloud APIs:** **0 hits** across all `.py` and `prompts/*.txt` files.
- **Git status:** **No commits, pushes, or PRs created.**
- **Final Week 3 Assessment:** **`PARTIALLY COMPLETE`** — The offline pipeline, Ollama integration, error handling, prompt grounding refinements, regression suite (`7/7` pass), Streamlit UI (`AppTest` + health check pass), and real `llama3.2:3b` synthetic runs are complete and verified. Real 50–100 page Clarivex contract evaluation, prompt re-test under healthier `C:` disk space, and Week 5 lawyer scoring remain open external dependencies.
