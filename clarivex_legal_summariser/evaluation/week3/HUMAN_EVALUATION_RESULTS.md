# Human Evaluation Results — Clarivex Week 3

**Status:** **PENDING HUMAN INPUT** — Zero verified human reviews or lawyer ratings exist yet. No ratings, averages, reviewer identities, or lawyer approvals have been fabricated.

---

## 1. Summary Table (To Populate After Real Reviews Are Submitted)

| Metric | Measured Value | Status |
| --- | --- | --- |
| Verified reviewers (`reviewer_count`) | `0` | `PENDING_HUMAN_INPUT` |
| Qualified lawyer reviewers (`reviewer_role=lawyer`) | `0` | `PENDING_HUMAN_INPUT` |
| Completed contract × category reviews | `0 / 24` (per reviewer) | `PENDING_HUMAN_INPUT` |
| Factual correctness (mean 1–5) | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` |
| Summary completeness (mean 1–5) | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` |
| Clause extraction accuracy (mean 1–5) | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` |
| Source citation correctness (mean 1–5) | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` |
| Risk identification quality (mean 1–5) | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` |
| Clarity and readability (mean 1–5) | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` |
| **Overall average (Clarivex target `>= 4.0 / 5.0`)** | **`NOT_EVALUATED`** | **`PENDING_HUMAN_INPUT`** |
| Inter-reviewer agreement / spread | `NOT_EVALUATED` | `PENDING_HUMAN_INPUT` |

## 2. How to Complete This Assessment
1. Provide reviewers with the original source PDFs and the generated files under `outputs/week3/contract_XX/` (and the 5 Clarivex client contracts once delivered).
2. Each reviewer independently fills [`HUMAN_EVALUATION_TEMPLATE.csv`](HUMAN_EVALUATION_TEMPLATE.csv) following [`HUMAN_EVALUATION_GUIDELINES.md`](HUMAN_EVALUATION_GUIDELINES.md).
3. Record accurate `reviewer_role` (`lawyer`, `legal_associate`, or `technical_reviewer`). **Never** label a non-lawyer as a lawyer.
4. Once populated, compute per-criterion mean, per-output-type mean, overall mean, reviewer count, min/max spread (and exact agreement rate / MAD when `>= 2` reviewers rate the same rows), and include actual reviewer comments verbatim here.
