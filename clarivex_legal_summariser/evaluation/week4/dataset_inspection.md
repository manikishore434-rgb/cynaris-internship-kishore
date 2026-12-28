# Week 4 Dataset Inspection — Clarivex Synthetic Contracts

> **Synthetic Data Notice:** All five contracts and the answer key are **synthetic** (seeded fictional generator per `p52_data_dictionary.md`). Names, entities, and figures are fictional and do **not** represent real Clarivex client contracts.

## 1. Contract Inventory (`data/week4_raw/`)
| Contract ID | Title | Split | Sections | Chars | Encoding | SHA-256 (16) |
| --- | --- | --- | ---: | ---: | --- | --- |
| `p52_contract_1.md` | Software services agreement (fictional sample) | `development` | 12 | 1,882 | `utf-8` | `56dad924bbdbcd53` |
| `p52_contract_2.md` | Office lease agreement (fictional sample) | `development` | 12 | 1,870 | `utf-8` | `33f2cce0b7e3e4a7` |
| `p52_contract_3.md` | Distribution agreement (fictional sample) | `development` | 12 | 1,871 | `utf-8` | `971e2900798b8870` |
| `p52_contract_4.md` | Consulting agreement (fictional sample) | `development` | 12 | 1,869 | `utf-8` | `997ad0c75c7acf4b` |
| `p52_contract_5.md` | Equipment supply agreement (fictional sample) | `held_out` | 12 | 1,878 | `utf-8` | `630e93847985d0ca` |

## 2. Answer-Key Validation (`p52_clause_answer_key.csv`)
- **Total rows:** `30` (`5` contracts × `6` categories)
- **Columns:** `file, expected_text, clause_type`
- **Null / blank rows:** `0`
- **Duplicate rows:** `0`
- **Unknown files / categories:** `[]` / `[]`
- **Schema valid:** `True`

| Category | Label Count |
| --- | ---: |
| `obligations_provider` | 5 |
| `obligations_client` | 5 |
| `termination` | 5 |
| `penalty` | 5 |
| `renewal` | 5 |
| `risk_flag` | 5 |

## 3. Excluded Unrelated Datasets
- `aiml_user_churn.csv` (`50 × 11` SaaS customer churn metrics) — **EXCLUDED** (no legal text).
- `aiml_support_tickets.csv` (`30 × 10` support ticket metadata) — **EXCLUDED** (no legal text).
- `aiml_tech_tests.json` (`20` candidate assessment records) — **EXCLUDED** (no legal text).

## 4. Template Similarity Limitation
All five synthetic contracts share an identical 12-section Markdown structure (Sections 2, 4, 6, 8, 10, 12 contain the target clauses; odd sections are boilerplate General provisions). Scores on this dataset verify pipeline correctness, **not** generalisation to real 50–100 page Clarivex legal contracts.
