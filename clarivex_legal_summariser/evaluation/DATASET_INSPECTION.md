# Dataset Inspection — `aiml_user_churn.csv`

This document records the direct inspection of the `aiml_user_churn.csv` dataset referenced in the internship milestone instructions, verifies its schema and contents, and honestly documents its mismatch with the Clarivex Legal Services contract summarisation task.

> **Confidentiality note:** Raw dataset rows remain local-only under gitignored `data/raw/` and are **not** committed to this public repository. Only aggregate schema metadata and summary counts are documented here.

## 1. File Verification & Schema Summary
- **File exists locally:** Yes (`data/raw/aiml_user_churn.csv`, `2,077` bytes — excluded from Git via root `.gitignore`).
- **Format:** CSV (tabular numerical and categorical records).
- **Shape:** `50` rows × `11` columns.
- **Duplicate rows:** `0`.
- **Total missing values:** `0` across all 11 columns.

| Column | pandas Dtype | Null Count | Description |
| --- | --- | --- | --- |
| `user_id` | `str` | 0 | Unique customer identifier (`U001`–`U050`) |
| `age` | `int64` | 0 | Customer age (years) |
| `gender` | `str` | 0 | Customer gender category |
| `tenure_months` | `int64` | 0 | Subscription tenure in months |
| `monthly_charge` | `int64` | 0 | Monthly subscription fee |
| `total_spend` | `int64` | 0 | Cumulative customer spend |
| `login_frequency_monthly` | `int64` | 0 | Monthly login count |
| `support_tickets_raised` | `int64` | 0 | Support tickets opened |
| `last_login_days_ago` | `int64` | 0 | Days since last login |
| `plan_type` | `str` | 0 | Subscription tier (`basic`: `26`, `premium`: `16`, `enterprise`: `8`) |
| `churned` | `int64` | 0 | Binary churn label (`0` retained: `34`, `1` churned: `16`) |

## 2. What the Dataset Represents
`aiml_user_churn.csv` is a small **SaaS customer subscription churn dataset** designed for binary classification or exploratory data analysis (EDA) of user retention. It contains numeric usage/billing metrics and **zero free-text legal documents, PDF files, contract clauses, or page structures**.

## 3. Relevance to Legal Contract Summarisation
- **Relevant to Clarivex contract summariser?** **No.**
- **Why it is NOT fed into the Ollama summarisation pipeline:**
  - Feeding tabular churn integers into a legal clause-extraction LLM would be meaningless and would fabricate an artificial link between unrelated internship datasets.
  - None of the six required legal outputs (Executive Summary, Party-wise Obligations, Termination Clauses, Penalty Clauses, Renewal Terms, Flagged Risk Clauses) exist in `aiml_user_churn.csv`.
- **How this mismatch is handled honestly:**
  - Original `aiml_user_churn.csv` is preserved untouched locally (`data/raw/`).
  - It is **not** forced into the summariser pipeline and **no** claim is made that it was used for legal summarisation.
  - Instead, the end-to-end local Ollama (`llama3.2:3b`) pipeline is executed and verified on non-confidential, clearly labelled **representative legal contract PDFs** (both synthetic single-chunk dev/held-out fixtures and a multi-chunk anonymized commercial services agreement), with actual generated outputs saved in `evaluation/actual_outputs/`.
  - Real Clarivex client contracts (`5 × 50–100 pages`) remain an external dependency not yet delivered.
