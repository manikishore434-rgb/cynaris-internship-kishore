# Clarivex Legal Services — Week 1 Project Plan

**Client:** Clarivex Legal Services (Mumbai, 30 lawyers) | **Intern:** Kishore M, Cynaris Solutions | **Duration:** 8 weeks, 3 phases | **Phase Note:** Phase boundaries are my reading of the engagement brief (assumption); Week 3 title is **to confirm**.

## Acceptance Criteria Plan

| # | Criterion | Week(s) | Work | Evidence | Metric |
| --- | --- | --- | --- | --- | --- |
| 1 | Summariser pipeline using a local LLM (Ollama) | W2, W4, W5-W6 | W2: confirm PDF format, test LangChain PDF loading. W4: build baseline chunking + Ollama (Mistral/LLaMA3) pipeline. W5-W6: refine prompts and context handling for 50-100 page files. | Working offline scripts, config file, sample run logs with network off. | 0 cloud API calls; local end-to-end run |
| 2 | Extraction of all 6 clause types | W2, W4, W5 | W2: agree definitions for the 6 outputs. W4: implement structured prompt/schema for summary, obligations, termination, penalties, renewal, and risks. W5: tune recall and output format. | Structured JSON/Markdown output files showing all 6 sections. | 6 / 6 clause types covered |
| 3 | Tested on 5 sample contracts | W2, W5, W6 | W2: receive and inspect the 5 contracts locally (gitignored). W5: run full pipeline on all 5 contracts. W6: rerun after prompt/chunk fixes and record failures. | Per-contract test log and anonymised QA checklist. | 5 / 5 contracts tested |
| 4 | Accuracy rated by 2 lawyers | W5, W6 | W5: share rubric and outputs with 2 Clarivex lawyers for first scoring round. W6: address feedback and complete second rating pass if needed. | Completed rating sheets from both lawyers with mean score. | >= 4 / 5 average |
| 5 | CLI or simple UI | W5, W7-W8 | W5: wrap pipeline in a simple CLI (or lightweight local UI). W7-W8: package setup guide, run demo, hand over final presentation and deployment plan. | Runnable entry-point script, user guide, final demo deck. | Working CLI or simple UI |

*Timeline:* **Phase 1 — Foundation & Discovery:** W1 Kick-off & project plan (this milestone), W2 Problem Definition & Data Understanding. **Phase 2 — Build & Develop:** W3 *to confirm*, W4 Baseline Model & Feature Engineering, W5 Model Optimisation & Evaluation (full pipeline + lawyer rating). **Phase 3 — Refine & Deliver:** W6 Model Optimisation & Evaluation, W7-W8 Deployment Plan & Final Presentation.

## Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Sample contracts delayed past Week 2 | High — blocks PDF parsing and testing | Start prompt design on synthetic public dummy text while chasing sample delivery. |
| Scanned image PDFs instead of digital text | High — LangChain PDF loaders return empty text | Confirm scan status in W2; agree OCR scope (e.g., local Tesseract) or digital-only assumption. |
| Local laptop RAM/CPU limits on 100-page contracts | Medium — slow runs or OOM errors | Test quantised Mistral/LLaMA3 models and chunk contracts with overlap instead of full-doc prompts. |
| LLM hallucinations or missed risk clauses | High — lawyers lose trust, score below 4/5 | Ground outputs with page/clause citations and require lawyer review before reliance. |
| Confidential contracts accidentally pushed to Git | Critical — client breach on public repo | Keep `data/raw/` in `.gitignore`, verify `git status` before every commit, zero cloud calls. |
| Ambiguous clause definitions or no scoring rubric | Medium — mismatched evaluation in Week 5 | Lock written definitions and a 1-5 rating rubric with Clarivex before Week 4. |

## Questions for the Client

1. When will the **5 sample contracts** be shared, and how should they be transferred securely for offline testing?
2. Are the contracts **digital text PDFs, scanned images, or DOCX files**, and are they strictly in **English** (or mixed with Hindi/Marathi)?
3. Can you provide brief **definitions and examples** for each of the 6 clause types (especially what counts as a "flagged risk clause")?
4. What **rating rubric** should the 2 lawyers use for the 4/5 accuracy target (e.g., accuracy, completeness, clarity, missed risks)?
5. What **hardware** (CPU, RAM, GPU, OS) will Clarivex run the offline tool on during evaluation and after handover?
6. Is a **command-line interface (CLI)** acceptable for initial handover, or do associates expect a **simple browser/desktop UI**?
7. What is the **official Week 3 milestone title** and expected deliverable, and are the phase boundaries above aligned with Cynaris's plan?
