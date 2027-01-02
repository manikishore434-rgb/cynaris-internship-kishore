# AI Usage Log (W1D1 NumPy)

1. **Asked:** Run a read-only pre-submission check on `feat/cynaris-clarivex-w1-plan-kishore` (files, `.gitignore`, required docs, 1-page PDF, commit format).
2. **Suggested / Done:** Verified branch tree, `.gitignore`, all 9 required files, PDF size/page count via `git show` to temp file, and commit log format without editing or checking out the branch.
3. **Asked:** Implement `src/numpy_ops.py` with broadcasting, vectorised ops (no loops or list comprehensions), and `np.matmul`, plus `src/numpy_stats.py` using NumPy `np.genfromtxt`, `np.mean`, `np.std`, and `np.corrcoef` with `pathlib.Path`.
4. **Suggested / Done:** Structured both modules with typed, documented functions under 30 lines, `logging` output instead of `print`, and short "why" comments, keeping `array_basics.py` and `data/` untouched.
5. **Changed:** Formatted `src/` with `black`, ran both scripts in the Python 3.11.9 `venv`, and staged only the exact deliverables for two Conventional Commits.
