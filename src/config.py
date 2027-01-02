"""Configuration constants for the W1D4 exploratory data analysis."""

RANDOM_SEED: int = 42
STUDENT_COUNT: int = 20
MISSING_PER_COLUMN: int = 3
SCORE_COLUMNS: list[str] = ["math", "python", "ml_score"]
NUMERIC_COLUMNS: list[str] = ["age", *SCORE_COLUMNS]
AGE_RANGE: tuple[int, int] = (20, 26)
MATH_SCORE_RANGE: tuple[int, int] = (50, 100)
PYTHON_SCORE_RANGE: tuple[int, int] = (45, 100)
ML_SCORE_RANGE: tuple[int, int] = (40, 100)
ATTENDANCE_PROBS: tuple[float, float] = (0.8, 0.2)
HISTOGRAM_BINS: int = 8
HISTOGRAM_FIGSIZE: tuple[int, int] = (10, 7)
HEATMAP_FIGSIZE: tuple[int, int] = (6, 5)
TOP_CATEGORY_LIMIT: int = 10
