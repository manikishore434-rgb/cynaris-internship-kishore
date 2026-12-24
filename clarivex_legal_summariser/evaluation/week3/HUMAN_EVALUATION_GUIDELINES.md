# Human Evaluation & ROUGE Reference Guidelines — Clarivex Week 3

**Status:** **PENDING** — No human lawyer ratings and no independent human-written reference prose summaries have been collected yet. Zero placeholder ratings or synthetic references are included anywhere in this repository.

---

## 1. Human Evaluation Protocol (Target: `>= 4.0 / 5.0` Average Across 2 Lawyers)

Use [`HUMAN_EVALUATION_TEMPLATE.csv`](HUMAN_EVALUATION_TEMPLATE.csv) to score each generated output under `outputs/week3/contract_XX/` (and later the 5 real Clarivex client contracts in Week 5).

### Independence & Blinding
- At least **two independent qualified legal reviewers** (e.g., `L1`, `L2`) must evaluate the same outputs **separately** without viewing each other's scores.
- Reviewers compare each Markdown output directly against the original source PDF.
- Leave absent clauses unpenalised **only** when the output honestly reports absence (`"Not Found in the Contract."` / `"Not found in the provided document."`).

### Required CSV Columns
`reviewer_id`, `reviewer_role` (`lawyer`, `legal_associate`, or `technical_reviewer` — **never** label a non-lawyer as a lawyer), `contract_id`, `output_type`, `evaluation_date` (`YYYY-MM-DD`), the **6 rating columns** (`1`–`5` integers), and `reviewer_comments`.

### Six Rating Criteria (1–5 Scale)

| Criterion | 1 — Poor | 3 — Acceptable | 5 — Excellent |
| --- | --- | --- | --- |
| **1. Factual correctness** | Fabricates parties, dates, fees, or clauses | Mostly accurate with minor slips or omissions | Every stated fact matches the source contract |
| **2. Summary completeness** | Misses core obligations or truncates major terms | Captures main points; minor details missing | Captures all material terms across the contract |
| **3. Clause extraction accuracy** | Wrong category or major false positive/negative | Right category with minor miscategorisation | Exact clause-type classification and honest absence |
| **4. Source citation correctness** | Missing, fake, or clause-number-as-page tags | Mostly valid pages with occasional off-by-one | Accurate `[Page X]` references for all key facts |
| **5. Risk identification quality** | Misses key risks or labels boilerplate dangerously | Identifies main risks with fair review disclaimer | Pinpoints genuine risks clearly; no overclaiming |
| **6. Clarity and readability** | Disorganised, truncated, or hard to review | Readable with minor duplication/verbosity | Concise, lawyer-ready structured briefing |

### Aggregation Rule (Once Completed)
Compute mean, min, max, and reviewer count per criterion and overall. Report inter-reviewer agreement alongside mean scores. The Clarivex acceptance target is **overall mean >= 4.0 / 5.0**.

---

## 2. ROUGE Reference-Summary Annotation Requirements

**Current ROUGE Status:** **NOT EVALUATED** (no independent human-written prose reference summaries exist; `evaluation/ground_truth.json` stores short key-fact substrings and absent labels only, **not** prose summaries).

To compute valid, reproducible **ROUGE-1 / ROUGE-2 / ROUGE-L** scores later:
1. Complete [`ROUGE_REFERENCE_TEMPLATE.csv`](ROUGE_REFERENCE_TEMPLATE.csv) using **independent human/lawyer-written concise prose summaries** for each `(contract_id, output_type)` — **do not** use LLM-generated summaries as ground truth.
2. Record `annotator_id` and `annotation_date` for provenance.
3. Once completed, run standard lowercase alphanumeric tokenization with Porter stemming enabled (`rouge-score` `use_stemmer=True`), report precision/recall/F1 for **ROUGE-1**, **ROUGE-2**, and **ROUGE-L** per contract and macro-averaged across documents, and save the results to `evaluation/week3/rouge_metrics.csv`.
