# Human Reference-Summary Annotation Guidelines — Clarivex Week 3

**Status:** **PENDING HUMAN INPUT** — Zero independent human-written reference summaries exist yet. Do **not** populate `HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv` using Ollama, ChatGPT, Gemini, or by copying generated outputs under `outputs/week3/`.

---

## 1. Source Document Availability

| Contract ID | Source Document | Split | Availability |
| --- | --- | --- | --- |
| `contract_01` | `common_paper_mutual_nda.pdf` (`CC BY 4.0`, 3 pages) | `public_validation` | Stored in repo at `evaluation/revision_evidence/input/common_paper_mutual_nda.pdf` |
| `contract_02` | `representative_commercial_msa.pdf` (anonymized, 6 pages) | `representative_validation` | Local-only test fixture (not committed; regenerate or inspect from local test folder) |
| `contract_03` | `synthetic_dev_msa.pdf` (synthetic, 4 pages) | `development` | Local-only fixture (reproducible via `evaluation/create_synthetic_contracts.py`) |
| `contract_04` | `synthetic_heldout_supply.pdf` (synthetic, 4 pages) | `held_out` | Local-only fixture (reproducible via `evaluation/create_synthetic_contracts.py`) |
| *Pending* | 5 Clarivex client contracts (`50–100` pages) | `real_client_pending` | **Missing — awaiting client delivery** (never upload to cloud tools) |

## 2. Independence Rules (Mandatory)
1. Read the **original source PDF** first — **do not** look at or copy `outputs/week3/contract_XX/*.md`.
2. Write concise, factual, self-contained prose covering only terms actually present in the PDF.
3. For an absent clause category (e.g., `Penalty Clauses` in `contract_01` or `Renewal Terms` in `contract_04`), write **exact text**: `Not found in the provided document.` and leave `relevant_page_references` as `None`.
4. Never use an LLM to draft or paraphrase reference summaries.
5. Prefer independent double-annotation on the `held_out` split when a second reviewer is available.

## 3. Column Schema (`HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv`)

| Column | Required Format / Example |
| --- | --- |
| `contract_id` | `contract_01` .. `contract_04` (must match `heldout_manifest.csv`) |
| `source_document` | Exact PDF filename |
| `output_category` | One of the 6 exact titles (`Executive Summary`, `Party-wise Obligations`, `Termination Clauses`, `Penalty Clauses`, `Renewal Terms`, `Flagged Risk Clauses`) |
| `reference_summary_text` | Independent human-written concise prose summary (or `Not found in the provided document.`) |
| `relevant_page_references` | Actual PDF page numbers (e.g., `Page 2; Page 3`, or `None` if absent) |
| `annotator_id` | Pseudonymous reviewer ID (e.g., `A1`, `L1` — avoid personal data in public repos) |
| `annotation_date` | ISO date `YYYY-MM-DD` |
| `verification_status` | `PENDING_HUMAN_INPUT` until done, then `ANNOTATED_VERIFIED` after independent check |

## 4. Category-Specific Expectations
1. **Executive Summary:** Purpose, parties, effective/signing dates, duration, core commercial terms, major obligations (80–150 words).
2. **Party-wise Obligations:** Responsibilities, payment terms, delivery standards, and deadlines split by party.
3. **Termination Clauses:** Grounds, notice/cure periods, early exit conditions, and post-termination duties.
4. **Penalty Clauses:** Liquidated damages, late fees, service credits, or breach compensation (never invent amounts).
5. **Renewal Terms:** Initial term, auto-renewal triggers, non-renewal notice, expiry, and price-escalation terms.
6. **Flagged Risk Clauses:** Genuine material ambiguities, imbalances, missing fields, or unusual liabilities with page refs.

## 5. Running Reproducible ROUGE After Annotation
Once completed, run from `clarivex_legal_summariser/`:
```powershell
python evaluation/evaluate_rouge.py --references evaluation/week3/HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv --split held_out
```
*(Or omit `--split` to report per-split and macro-average ROUGE across all annotated documents.)*
The script rejects empty, placeholder, duplicate, and LLM-identical references and saves `rouge_metrics.csv`, `rouge_metrics.json`, and `ROUGE_EVALUATION_REPORT.md`.
