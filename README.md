# cynaris-internship-kishore

## W1D4: Exploratory Data Analysis

Exploratory data analysis (EDA) of a reproducible 20-row sample student dataset: summary statistics, numeric distributions, correlation heatmap, top category counts, attendance group comparisons, and an analytical narrative.

## Features
- Reproducible 20-row synthetic student dataset with controlled missing scores (`src/utils.py`, `src/config.py`)
- Summary statistics (`describe`, `info`, missing-value counts) in `notebooks/w1d4_eda.ipynb`
- Histograms, correlation heatmap, and top-10 category bar charts using Matplotlib
- Attendance-grouped average score check, five key observations, and a ~200-word EDA narrative
- Unit tests validating dataset schema, missing counts, and seed reproducibility (`tests/test_utils.py`)

## Tech stack
- Python 3.14
- pandas
- NumPy
- Matplotlib
- Jupyter (`nbconvert`, `notebook`)
- `black[jupyter]` for code and notebook formatting
- `unittest` for automated testing

## Setup (Windows PowerShell)
```powershell
py -m venv venv
venv\Scripts\Activate.ps1
venv\Scripts\python -m pip install -r requirements.txt "black[jupyter]"
venv\Scripts\python -m unittest discover -s tests
venv\Scripts\python -m jupyter notebook notebooks/w1d4_eda.ipynb
```
Then choose **Run All** in Jupyter, or execute headless:
```powershell
venv\Scripts\python -m jupyter nbconvert --to notebook --execute --inplace notebooks/w1d4_eda.ipynb
```

## Deployment
This repository is a local data analysis project with no hosted service or deployment URL. See [DEPLOYMENT.md](DEPLOYMENT.md) for local run and verification instructions, and [ARCHITECTURE.md](ARCHITECTURE.md) for module structure.

## AI usage
- **Claude**: Asked to complete the W1D4 tasks; drafted the initial notebook (`notebooks/w1d4_eda.ipynb`), `requirements.txt`, setup notes, five observations, and the ~200-word EDA narrative.
- **Antigravity**: Asked to set up the branch and environment, refactor the notebook code to meet project standards, add tests and documentation, and execute and verify the outputs. Changes made: moved constants to `src/config.py`, moved `create_student_data` (with `_inject_missing_scores`) into `src/utils.py`, added `tests/test_utils.py`, added `ARCHITECTURE.md` and `DEPLOYMENT.md`, updated `README.md` and `.gitignore`, formatted all Python and notebook files with `black[jupyter]`, ran unit tests, and executed all notebook cells to verify the observations and narrative against real outputs.
