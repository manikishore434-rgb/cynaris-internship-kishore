# Clarivex Legal Services — Contract Summariser (Week 1)

**Intern:** Kishore M, AI/ML Intern, Cynaris Solutions  
**Branch:** `feat/cynaris-clarivex-w1-plan-kishore`  
**Milestone:** Week 1 — Kick-off, Data Inventory, and Project Plan (no LLM pipeline built yet)

## Project Summary
Clarivex Legal Services (30-lawyer boutique firm in Mumbai) spends 3-4 hours per contract on first-pass review of 50-100 page agreements. Over an 8-week engagement, Cynaris Solutions will plan and build a **fully offline** local LLM tool (Ollama + LangChain PDF loaders) that outputs 6 structured sections: executive summary, key obligations per party, termination clauses, penalty clauses, renewal terms, and flagged risk clauses. Week 1 covers scope, data audit, planning, and success metrics only.

## Folder Structure
```text
.
├── .gitignore                        # Excludes venv/, __pycache__/, .env, and data/raw/
├── README.md                         # Project overview and Week 1 notes
├── requirements.txt                  # Python 3.11 packages used in Week 1 only
├── data/raw/                         # Local confidential data pack (gitignored, never committed)
├── docs/
│   ├── 01_brief_restated.md          # Client brief in plain English (under 250 words)
│   ├── 02_data_inventory.md          # Verified audit of the 3 files in data/raw/
│   ├── 03_project_plan.md            # Week-by-week plan, risks, and client questions
│   ├── 03_project_plan.pdf           # One-page A4 print-ready version of the plan
│   ├── 04_metric_table.md            # Success metrics mapped to weeks
│   └── AI_USAGE.md                   # Honest log of AI assistance in this session
└── notebooks/
    └── 01_data_inventory.ipynb       # Executed notebook reproducing all inventory numbers
```

## How to Run the Notebook (Windows PowerShell)
```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
# Place the confidential data pack files into data/raw/ (never commit them)
python -m jupyter nbconvert --to notebook --execute --inplace notebooks\01_data_inventory.ipynb
```

## Key Findings (Brief & Data)
- **Data pack is unrelated to legal contracts:** `aiml_user_churn.csv` (50x11, 0 nulls), `aiml_support_tickets.csv` (30x10, 4 nulls in `satisfaction_score`), and `aiml_tech_tests.json` (20 records, 6 nulls in `recommended_track`) contain zero duplicate rows, zero duplicate IDs, and **no legal contract data**.
- **Critical missing inputs:** 5 sample contracts (50-100 pages each), PDF scan status & language, written definitions for the 6 clause types, lawyer rating rubric, and target offline hardware specs.
- **Strict offline constraint:** Zero cloud API calls allowed due to client confidentiality; `data/raw/` is strictly gitignored because this repository is public.

## Assumptions
- **Phase boundaries** (Phase 1: W1-W2, Phase 2: W3-W5, Phase 3: W6-W8) are my reading of the engagement brief and need client/mentor confirmation.
- **Week 3 title** is not specified in the brief and is recorded as *"to confirm"*.
- **No OCR scope assumed yet:** Week 2 will check whether the 5 sample PDFs are digital text or scanned images.
- **Review time target:** The brief notes 3-4 hours spent today without giving a target reduction, so it is marked *"proposed, confirm with client"* in [04_metric_table.md](docs/04_metric_table.md).
- **Environment:** Python `3.11.9` is used (avoiding `3.12+`); `data/raw/` files were copied locally from `Downloads` only after adding `data/raw/` to `.gitignore`.
