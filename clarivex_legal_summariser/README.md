# CLARIVEX – AI Legal Contract Analyser (Week 3)

Offline AI-powered contract summarisation pipeline built with **Python 3.11**, **PyMuPDF**, **Ollama** (localhost-only REST API), **Pandas**, **fpdf2**, and **Streamlit**. Zero cloud APIs are used.

## Pipeline
```text
PDF Upload -> PDF Validation -> Page-by-Page Text Extraction (PyMuPDF)
-> Text Cleaning -> Overlapping Chunking -> Local LLM Processing (Ollama)
-> Six Structured Sections -> Markdown & A4 PDF Report Export
```

## Required Six Output Categories
1. **Executive Summary**
2. **Party-wise Obligations**
3. **Termination Clauses**
4. **Penalty Clauses**
5. **Renewal Terms**
6. **Flagged Risk Clauses** *(labelled as AI-generated findings requiring professional legal review)*

Missing clauses return `"Not Found in the Contract."` Original PDF page references (`[Page X]`) are preserved throughout chunking and synthesis.

## Local Hardware Note
Detected development machine: **15.7 GB RAM**, **Intel Core 5 120U**, integrated **Intel Graphics**, **~7.7 GB free disk on `C:`**.
- Free disk space before pulling a model should comfortably exceed **10 GB**.
- Recommended lightweight local model once disk space allows: **`llama3.2:3b`** (~2 GB) or **`mistral:7b-instruct-q4_K_M`** (~4.4 GB).
- **Ollama is not yet installed on this machine**, so live LLM inference has not been run yet.

## Setup (Windows PowerShell)
If using the parent repository's existing Python 3.11 virtual environment:
```powershell
cd <repo-root>\clarivex_legal_summariser
..\venv\Scripts\Activate.ps1
```
Or, for a standalone environment inside `clarivex_legal_summariser`:
```powershell
cd clarivex_legal_summariser
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Install Ollama locally from https://ollama.com/download, then pull one model:
```powershell
ollama serve
ollama pull llama3.2:3b   # or: ollama pull mistral
```

## Usage
```powershell
# Check local Ollama connection
python main.py --check-ollama

# Run full pipeline via CLI (writes Markdown + PDF reports to outputs/)
python main.py --pdf data/sample_contract.pdf --model llama3.2:3b

# Launch Streamlit dashboard
streamlit run app.py

# Open or execute the demo notebook
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/pipeline_demo.ipynb
```

## Evaluation & Reporting
- `evaluation/evaluate_outputs.py` — Pandas helpers for checking 6-clause coverage and aggregating independent 1–5 ratings from two lawyers (target: >= 4.0 / 5.0).
- `evaluation/evaluation_metrics.csv` — Tracks verified engineering checks (`MEASURED_PASS` / `MEASURED_PASS_MOCK_ONLY`) separately from unrun metrics (`UNTESTED_PENDING_OLLAMA`, `UNTESTED_PENDING_CONTRACTS`, `UNTESTED_PENDING_LAWYERS`).
- `WEEK_3_IMPLEMENTATION_AND_TESTING_REPORT.md` — Full Week 3 code review, testing summary, and pre-submission actions.

*(Note: `.gitignore` ignores `*.csv` by default to prevent accidental commit of confidential lawyer rating sheets. Track `evaluation/evaluation_metrics.csv` explicitly only after confirming it contains zero client data.)*

## Confidentiality
`OllamaClient` strictly refuses non-localhost URLs (`127.0.0.1` / `localhost` / `::1` only). Keep client PDFs, uploaded files, and generated reports out of Git (`.gitignore` excludes `data/`, `uploads/`, `outputs/`, `*.pdf`, and `*.csv`).
