# Week 6 Dataset Inspection — `p52_clause_answer_key.csv`

> **Synthetic Data Notice:** Per `p52_data_dictionary.md`, all five contracts (`p52_contract_1..5.md`) and `p52_clause_answer_key.csv` are **synthetic** (seeded fictional generator). Names, companies, and figures are fictional and do **not** represent real Clarivex client contracts.

## 1. Schema & Integrity Summary
- **File:** `data/week4_raw/p52_clause_answer_key.csv` (`4,243` bytes, local-only / gitignored)
- **Shape:** **`30` rows × `3` columns**
- **Exact Column Names:** `file`, `clause_type`, `expected_text`
- **Null / Blank Values:** **`0`** across all 3 columns
- **Duplicate Rows:** **`0`**
- **Contract Identifiers (`5`):** `p52_contract_1.md`, `p52_contract_2.md`, `p52_contract_3.md`, `p52_contract_4.md`, `p52_contract_5.md`
- **Document-Level Split:**
  - `development` (`4` contracts, `24` rows): `p52_contract_1.md` – `p52_contract_4.md`
  - `held_out` (`1` contract, `6` rows): `p52_contract_5.md`

## 2. Clause Category Distribution (`6` Required Types)
| `clause_type` | Row Count |
| --- | ---: |
| `obligations_provider` | 5 |
| `obligations_client` | 5 |
| `termination` | 5 |
| `penalty` | 5 |
| `renewal` | 5 |
| `risk_flag` | 5 |

## 3. Structural Findings & Suitability
- **Contains Q&A pairs?** No — the actual CSV stores `(file, clause_type, expected_text)` **verbatim target-clause extractions**, **not** free-form legal questions. Evaluation therefore tests **exact-normalized clause match, token-overlap match (`>= 0.85`), clause-identification presence, Precision, Recall, F1, Accuracy, and source-grounding**.
- **Reliability & Limitations:** Labels match the exact prose inside `p52_contract_1..5.md` cleanly (100% internally consistent). However, all 5 synthetic contracts share one seeded 12-section Markdown template and have **no PDF page numbers** (`source_section` traceability is checked instead of page numbers).
- **Excluded Unrelated Datasets:** `aiml_user_churn.csv` (`50 × 11`), `aiml_support_tickets.csv` (`30 × 10`), and `aiml_tech_tests.json` (`20` records) contain zero legal text and are excluded.
