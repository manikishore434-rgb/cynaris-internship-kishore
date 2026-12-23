# Dataset Suitability Report — `aiml_user_churn.csv`

This report documents the direct inspection of `aiml_user_churn.csv` referenced in the internship milestone brief and explains its suitability for the Clarivex Legal Services offline contract summarisation system.

> **Confidentiality:** Raw customer rows remain local-only under gitignored `data/raw/` and are never committed to this public repository.

## 1. Verified Schema & Metadata
- **File path (local):** `data/raw/aiml_user_churn.csv` (`2,077` bytes)
- **Dataset type:** Tabular CSV (numeric & categorical customer subscription records)
- **Dimensions:** **`50` rows × `11` columns**
- **Duplicate rows:** `0` | **Missing values:** `0`
- **Column names & dtypes:** `user_id` (`str`), `age` (`int64`), `gender` (`str`), `tenure_months` (`int64`), `monthly_charge` (`int64`), `total_spend` (`int64`), `login_frequency_monthly` (`int64`), `support_tickets_raised` (`int64`), `last_login_days_ago` (`int64`), `plan_type` (`str`: `basic` 26, `premium` 16, `enterprise` 8), `churned` (`int64`: `0` retained 34, `1` churned 16).

## 2. Contains Legal Contract Text?
**NO.** It contains zero PDFs, zero legal clauses, zero party agreements, and zero unstructured text.

## 3. Suitability Conclusion
- **Unsuitable as a legal summarisation input.**
- `aiml_user_churn.csv` is a general AI/ML customer-retention classification dataset shared across the internship programme — it cannot be parsed into Executive Summary, Party-wise Obligations, Termination, Penalties, Renewal Terms, or Flagged Risk Clauses.
- **No legal documents were fabricated from churn rows**, and **no false claim is made that `aiml_user_churn.csv` was processed as a legal contract**.
- **Action taken:** Preserved `aiml_user_churn.csv` untouched locally, and executed the real end-to-end local Ollama (`llama3.2:3b`) pipeline on an authentic, openly licensed legal contract instead (**Common Paper Mutual NDA v1.0, CC BY 4.0** — see `SOURCE_AND_LICENSE.md`).
