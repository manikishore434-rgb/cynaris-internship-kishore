# Data Inventory — Week 1

Every number below comes directly from running [01_data_inventory.ipynb](../notebooks/01_data_inventory.ipynb) under Python `3.11.9` (`pandas 3.1.2`). Raw files stay locally in `data/raw/` (gitignored, never committed).

## Summary Table

| File | Format | Size (bytes) | Rows / Records | Columns / Fields | Total Nulls | Duplicate Rows | Duplicate IDs | Relevant to Clarivex? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `aiml_user_churn.csv` | CSV | 2,077 | 50 | 11 | 0 | 0 | 0 | No |
| `aiml_support_tickets.csv` | CSV | 1,798 | 30 | 10 | 4 | 0 | 0 | No |
| `aiml_tech_tests.json` | JSON (array of objects) | 4,671 | 20 | 11 | 6 | 0 | 0 | No |

---

## 1. `aiml_user_churn.csv`

- **Format & Size:** CSV, `2,077` bytes, `50` rows x `11` columns.
- **Duplicates:** `0` duplicate rows; `0` duplicate `user_id` values.
- **Total Nulls:** `0`.
- **Columns, dtypes & null counts:**

| Column | Dtype | Null Count |
| --- | --- | --- |
| `user_id` | `str` | 0 |
| `age` | `int64` | 0 |
| `gender` | `str` | 0 |
| `tenure_months` | `int64` | 0 |
| `monthly_charge` | `int64` | 0 |
| `total_spend` | `int64` | 0 |
| `login_frequency_monthly` | `int64` | 0 |
| `support_tickets_raised` | `int64` | 0 |
| `last_login_days_ago` | `int64` | 0 |
| `plan_type` | `str` | 0 |
| `churned` | `int64` | 0 |

- **Key stats:**
  - `16` of `50` users churned (`32.0%` churn rate).
  - `tenure_months` ranges from `1` to `20`; mean `monthly_charge` is `1333.0`.
  - `plan_type` counts: `basic` `26`, `premium` `16`, `enterprise` `8` (`gender`: `M` `25`, `F` `25`).
- **What it contains:** Customer subscription, usage, billing, and churn label data.
- **Relevant to Clarivex contract summariser?** **No.** It describes software subscription churn and contains no legal agreements or clause text.

---

## 2. `aiml_support_tickets.csv`

- **Format & Size:** CSV, `1,798` bytes, `30` rows x `10` columns.
- **Duplicates:** `0` duplicate rows; `0` duplicate `ticket_id` values.
- **Total Nulls:** `4` (all in `satisfaction_score`, matching the `4` unresolved tickets stored as `NULL`).
- **Columns, dtypes & null counts:**

| Column | Dtype | Null Count |
| --- | --- | --- |
| `ticket_id` | `str` | 0 |
| `user_id` | `str` | 0 |
| `created_date` | `str` | 0 |
| `category` | `str` | 0 |
| `priority` | `str` | 0 |
| `resolution_time_hours` | `int64` | 0 |
| `resolved` | `str` | 0 |
| `satisfaction_score` | `float64` | 4 |
| `agent_id` | `str` | 0 |
| `channel` | `str` | 0 |

- **Key stats:**
  - `26` tickets resolved (`yes`), `4` unresolved (`no`), created from `2026-10-02` to `2026-12-06`.
  - `resolution_time_hours` mean is `33.4` hours (range `3` to `120`); non-null `satisfaction_score` mean is `3.19`.
  - `category` counts: `billing` `10`, `technical` `10`, `account` `8`, `feature_request` `2`. All `16` unique `user_id` values appear in `aiml_user_churn.csv`.
- **What it contains:** Customer support ticket logs linked to the churn table.
- **Relevant to Clarivex contract summariser?** **No.** It tracks support operations and contains no legal contracts or clause text.

---

## 3. `aiml_tech_tests.json`

- **Format & Size:** JSON (array of objects), `4,671` bytes, `20` records x `11` fields.
- **Duplicates:** `0` duplicate rows; `0` duplicate `candidate_id` values.
- **Total Nulls:** `6` (all in `recommended_track`, matching the `6` candidates where `pass` is `false`).
- **Columns, dtypes & null counts:**

| Column | Dtype | Null Count |
| --- | --- | --- |
| `candidate_id` | `str` | 0 |
| `name` | `str` | 0 |
| `date` | `str` | 0 |
| `python_score` | `int64` | 0 |
| `sql_score` | `int64` | 0 |
| `ml_fundamentals` | `int64` | 0 |
| `data_wrangling` | `int64` | 0 |
| `model_evaluation` | `int64` | 0 |
| `overall_percentile` | `int64` | 0 |
| `pass` | `bool` | 0 |
| `recommended_track` | `str` | 6 |

- **Key stats:**
  - `14` passed, `6` failed (`70.0%` pass rate), dated `2026-10-05` to `2026-10-14`.
  - `overall_percentile` mean is `72.35` (range `35` to `95`).
  - `recommended_track` counts: `ml_engineer` `8`, `data_analyst` `6`, null `6`.
- **What it contains:** Technical screening scores and recommended tracks for internship candidates.
- **Relevant to Clarivex contract summariser?** **No.** It contains hiring/assessment data unrelated to legal contract analysis.

---

## What Is Missing for This Project

None of the three files currently in `data/raw/` can be used to build or test the Clarivex contract summariser. The project still needs:

1. **5 sample legal contracts** (50-100 pages each) provided securely for offline testing.
2. **Contract file format & scan status** (digital text PDF, scanned image PDF, or DOCX).
3. **Contract language(s)** (English only, or mixed with regional languages).
4. **Definitions of the 6 clause types** (executive summary, key obligations per party, termination clauses, penalty clauses, renewal terms, and flagged risk clauses).
5. **Lawyer rating rubric** explaining how the 2 lawyers will score the `4/5` average accuracy target.
6. **Target hardware specs** (CPU, RAM, GPU, OS) for offline Ollama deployment.

*(Note: `aiml_user_churn.csv` and `aiml_support_tickets.csv` appear to be general sample datasets, and `aiml_tech_tests.json` is an assessment dataset. Keep all raw files local and confirm with Cynaris whether a separate contract folder will be delivered in Week 2.)*
