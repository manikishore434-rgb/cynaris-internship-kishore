# CLARIVEX — Offline AI Legal Contract Summariser (Week 3)

## 1. Project Overview & Problem Statement
Associates at Clarivex Legal Services spend **3–4 hours per contract** on initial review of **50–100 page** agreements. Because of strict client confidentiality, **no cloud AI APIs** are permitted.

## 2. Objectives
Build an offline Python 3.11 pipeline powered by a local LLM (**Ollama**) that reads contract PDFs, extracts text with page references, and outputs **six structured review sections** plus traceable evaluation metrics.

## 3. Offline Ollama Architecture
```text
Contract PDF (CLI main.py / Streamlit app.py)
  -> PDF Validation & Page-by-Page Extraction (PyMuPDF, modules/pdf_extractor.py)
  -> Text Cleaning & Top/Bottom 2-Line Margin Filter (modules/text_preprocessor.py)
  -> Overlapping Page-Tagged Chunking [Page X] (modules/text_chunker.py)
  -> Localhost-Only Ollama Inference (modules/ollama_client.py, llama3.2:3b)
  -> Six-Category Extraction & Risk Flagging (clause_extractor.py, risk_analyser.py)
  -> Markdown / A4 PDF Reports (modules/report_generator.py)
  -> Reproducible Week 3 Outputs & Metrics (outputs/week3/, evaluation/week3/)
```

## 4. Technologies Used
Python `3.11.9` · Ollama `0.40.25` (`llama3.2:3b`, `Q4_K_M`, CPU) · PyMuPDF (`pymupdf`) · Requests · Streamlit · `fpdf2` · `pandas` · `unittest` · `black`

## 5. Directory Structure
```text
clarivex_legal_summariser/
├── app.py, main.py, requirements.txt, README.md
├── modules/                      # 8 core pipeline modules
├── prompts/                      # 6 category prompt templates
├── outputs/week3/contract_01..04/# 6 .md sections + complete_summary.json each
├── evaluation/
│   ├── week3/                    # metrics.csv, metrics.json, heldout_manifest.csv, evaluation_report.md
│   ├── build_week3_package.py    # Deterministic packager & metric evaluator
│   ├── ground_truth.json         # Dev/held-out annotated key facts & absent labels
│   ├── DATASET_INSPECTION.md     # aiml_user_churn.csv mismatch audit
│   ├── actual_outputs/           # Preserved original raw MSA & synthetic runs
│   └── revision_evidence/        # Common Paper MNDA (CC BY 4.0) input, raw, verified, logs
├── reports/week3/FINAL_RESULTS_AND_LIMITATIONS.md
├── tests/                        # test_pipeline.py (8) + test_week3_outputs.py
├── WEEK_3_FINAL_SUBMISSION_REPORT.pdf
└── clarivex_week3_final_submission.zip
```

## 6. Installation & Ollama Setup (Windows PowerShell)
```powershell
cd <repo-root>\clarivex_legal_summariser
..\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Set model storage to D: if C: is low on space, then start Ollama locally:
$env:OLLAMA_MODELS = "D:\ollama_models"
ollama serve
ollama pull llama3.2:3b
```

## 7. Model Configuration & Execution Commands
Default endpoint is `http://127.0.0.1:11434` (configured model in runs: **`llama3.2:3b`**, `Q4_K_M`, `1,925.85 MB`, `num_ctx=4096`, `temperature=0.1`).
```powershell
python main.py --check-ollama
python main.py --pdf <contract.pdf> --model llama3.2:3b --output-dir outputs
streamlit run app.py
python evaluation/build_week3_package.py
python -m unittest discover -s tests -v
```

## 8. Six Summarisation Outputs (Committed in GitHub)
Saved per contract with `complete_summary.json` provenance metadata:
- [`outputs/week3/contract_01/`](outputs/week3/contract_01/) — `common_paper_mutual_nda.pdf` (`CC BY 4.0`, public validation)
- [`outputs/week3/contract_02/`](outputs/week3/contract_02/) — `representative_commercial_msa.pdf` (6p anonymized MSA)
- [`outputs/week3/contract_03/`](outputs/week3/contract_03/) — `synthetic_dev_msa.pdf` (`development` split)
- [`outputs/week3/contract_04/`](outputs/week3/contract_04/) — `synthetic_heldout_supply.pdf` (`held_out` split)

Each folder contains: `executive_summary.md` · `party_obligations.md` · `termination_clauses.md` · `penalty_clauses.md` · `renewal_terms.md` · `flagged_risk_clauses.md` *(clearly labelled automated review flags, not legal advice)* · `complete_summary.json`.

## 9. Evaluation Methodology, ROUGE & Human Evaluation Status
- **Document-level split ([`heldout_manifest.csv`](evaluation/week3/heldout_manifest.csv)):** Zero chunk overlap across `public_validation` (`contract_01`), `representative_validation` (`contract_02`), `development` (`contract_03`), and `held_out` (`contract_04`).
- **Metrics files:** [`metrics.csv`](evaluation/week3/metrics.csv) · [`metrics.json`](evaluation/week3/metrics.json) · [`evaluation_report.md`](evaluation/week3/evaluation_report.md) · [`ground_truth.json`](evaluation/ground_truth.json).
- **ROUGE status (`NOT EVALUATED`):** No independent human-written prose reference summaries exist (`ground_truth.json` holds short key-fact substrings and absent labels only). Reproducible evaluator & annotation workflow: [`evaluate_rouge.py`](evaluation/evaluate_rouge.py) · [`HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv`](evaluation/week3/HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv) · [`REFERENCE_ANNOTATION_GUIDELINES.md`](evaluation/week3/REFERENCE_ANNOTATION_GUIDELINES.md) · [`ROUGE_EVALUATION_REPORT.md`](evaluation/week3/ROUGE_EVALUATION_REPORT.md).
- **Human evaluation status (`PENDING HUMAN INPUT`):** Zero ratings collected yet (target: `>= 4.0 / 5.0` across 2 independent lawyers, scheduled Week 5). Template, rubric & results tracker: [`HUMAN_EVALUATION_TEMPLATE.csv`](evaluation/week3/HUMAN_EVALUATION_TEMPLATE.csv) · [`HUMAN_EVALUATION_GUIDELINES.md`](evaluation/week3/HUMAN_EVALUATION_GUIDELINES.md) · [`HUMAN_EVALUATION_RESULTS.md`](evaluation/week3/HUMAN_EVALUATION_RESULTS.md).
- **Independent automated source audit & readiness gate:** [`INDEPENDENT_QUALITY_AUDIT.md`](evaluation/week3/INDEPENDENT_QUALITY_AUDIT.md) (`0` unsupported `%` / `INR` tokens across all 4 PDFs) · [`SUBMISSION_READINESS.md`](evaluation/week3/SUBMISSION_READINESS.md) (`PARTIAL_READY_PENDING_HUMAN_INPUT`).
- **`aiml_user_churn.csv` mismatch:** Verified `50 × 11` SaaS customer churn CSV with zero legal text — excluded from summarisation and documented in [DATASET_INSPECTION.md](evaluation/DATASET_INSPECTION.md).

## 10. Actual Results & Metric Table (`evaluation/week3/metrics.csv`)
| Category | Metric | Measured Value | Denominator | Status |
| --- | --- | --- | --- | --- |
| Clause Presence (Strict exact-string) | Precision / Recall / F1 | `0.875 / 1.0 / 0.9333` | `TP=21, FP=3, TN=0, FN=0` | `MEASURED` |
| Clause Presence (Semantic absence) | Precision / Recall / F1 | `0.9545 / 1.0 / 0.9767` | `TP=21, FP=1, TN=2, FN=0` | `MEASURED` |
| Key-Fact Recall (`development`) | Substring vs `ground_truth.json` | `0.9412` | `16 / 17` | `MEASURED_SMALL_SET` |
| Key-Fact Recall (`held_out`) | Substring vs `ground_truth.json` | `0.9412` | `16 / 17` | `MEASURED_SMALL_SET` |
| Operational | Output / 6-section / PDF extraction | `1.0 / 1.0 / 1.0` | `28/28`, `24/24`, `4/4` | `MEASURED` |
| Operational | Ollama HTTP success / Truncation | `1.0 / 0.1042` | `48/48`, `5/48` calls | `MEASURED_WITH_LIMITATIONS` |
| Operational | Avg active chunk time (CPU) | `497.46 s/chunk` | `6` chunks | `MEASURED` |
| Source Traceability | Citation coverage / Valid `[Page X]` | `0.5833 / 0.9091` | `14/24`, `80/88` tags | `MEASURED_WITH_ERRORS` |
| Semantic Prose | ROUGE-1 / ROUGE-2 / ROUGE-L | `NOT_EVALUATED` | No human ref summaries | `NOT_EVALUATED_NO_REFERENCE` |
| Client Acceptance | 5 Clarivex contracts / 2-lawyer score | `NOT_EVALUATED` | `0/5` / target `>= 4.0` | `BLOCKED_PENDING_CLIENT_DATA` |

## 11. Known Limitations
- **3B model quality:** Misclassified Sections 4 & 6 as penalties on `contract_01`; emitted clause numbers inside `[Page 7.x]` on `contract_02`; off-by-one `[Page 4]` vs `[Page 3]` on `contract_04`; factual contradictions in `contract_03` Risk #8/#10; prose wrapped around `"Not Found"`.
- **Truncation & speed:** `5/48` calls truncated (`num_predict=384` / `640`); CPU inference averages `~8.3 min/chunk`.
- **Pending external dependencies:** 5 real Clarivex contracts (`50–100` pages), human reference summaries for ROUGE, OCR for scanned PDFs, and Week 5 two-lawyer evaluation.

## 12. Privacy & Offline Processing
`OllamaClient` strictly allows `127.0.0.1`, `localhost`, and `::1` only — external URLs raise `ValueError`. Zero cloud AI APIs are imported or called. Confidential client datasets stay local and gitignored.

**Full Reports:** [FINAL_RESULTS_AND_LIMITATIONS.md](reports/week3/FINAL_RESULTS_AND_LIMITATIONS.md) · [evaluation_report.md](evaluation/week3/evaluation_report.md) · [WEEK_3_FINAL_SUBMISSION_REPORT.pdf](WEEK_3_FINAL_SUBMISSION_REPORT.pdf)
