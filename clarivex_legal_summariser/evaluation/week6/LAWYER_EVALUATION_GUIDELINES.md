# Week 6 Two-Lawyer Independent Evaluation Guidelines

**Status:** **`PENDING_HUMAN_INPUT`** — No actual lawyers have completed ratings yet. Do **not** fabricate names, scores, signatures, or approvals.

**Acceptance Target:** Combined independent average **`>= 4.0 / 5.0`** across **two genuine legal professionals**.

---

## 1. Independence & Blinding Protocol
1. Provide **Reviewer 1** (`LAWYER_EVALUATION_REVIEWER_1.csv`) and **Reviewer 2** (`LAWYER_EVALUATION_REVIEWER_2.csv`) with:
   - The original contract file(s) (`p52_contract_5.md` for synthetic dry-run, plus the 5 real Clarivex client contracts once delivered).
   - The corresponding AI-generated outputs (`outputs/week5/contract_XX/` or `outputs/week4_v2/ollama_robust/`).
   - Relevant source clause passages and page/section references.
2. Reviewers **must score independently** and must **not** view each other's CSV before submitting.
3. Record exact `reviewer_role` (`qualified_lawyer`, `advocate`, `in_house_counsel`, etc.). **Never** label a peer reviewer or AI tool as a lawyer.

## 2. Six Evaluation Criteria (1–5 Integer Scale)
| Criterion | 1 — Poor | 3 — Acceptable | 5 — Excellent |
| --- | --- | --- | --- |
| **1. Factual Correctness** | Hallucinates parties, dates, fees, or terms | Mostly accurate; minor slips | Every fact matches the source contract |
| **2. Summary Completeness** | Misses core obligations or truncates major terms | Main points present; minor omissions | Captures all material terms |
| **3. Clause Extraction Accuracy** | Wrong clause type or major FP/FN | Correct type with minor noise | Exact classification and honest absence |
| **4. Source Citation Correctness** | Missing, invented, or section-as-page tags | Mostly valid references | Accurate page/section reference for all key claims |
| **5. Risk Identification Quality** | Misses material risk or overstates boilerplate | Flags main risks with disclaimer | Accurately flags real risks; requires no heavy rework |
| **6. Clarity and Readability** | Disorganised or hard to scan | Readable with minor verbosity | Concise, lawyer-ready structured briefing |

## 3. Computing Official Results Once Returned
Run the Week 6 aggregator script after both lawyers return their completed CSVs:
```powershell
python evaluation/run_week6.py --r1 evaluation/week6/LAWYER_EVALUATION_REVIEWER_1.csv --r2 evaluation/week6/LAWYER_EVALUATION_REVIEWER_2.csv
```
It computes Reviewer 1 mean, Reviewer 2 mean, combined mean, per-criterion means, per-category means, and checks the **`>= 4.0 / 5.0`** target strictly from completed real rows.
