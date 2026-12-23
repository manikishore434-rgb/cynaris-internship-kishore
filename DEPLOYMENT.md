# Deployment

This is a local exploratory data analysis (EDA) repository with no hosted service or deployment URL.

## Local Execution (Windows PowerShell)
1. Activate the virtual environment:
   ```powershell
   venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   venv\Scripts\python -m pip install -r requirements.txt
   ```
3. Run unit tests:
   ```powershell
   venv\Scripts\python -m unittest discover -s tests
   ```
4. Execute the notebook headless and save cell outputs:
   ```powershell
   venv\Scripts\python -m jupyter nbconvert --to notebook --execute --inplace notebooks/w1d4_eda.ipynb
   ```
5. Or open interactively in Jupyter:
   ```powershell
   venv\Scripts\python -m jupyter notebook notebooks/w1d4_eda.ipynb
   ```
