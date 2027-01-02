"""Compute column statistics and churn correlations using NumPy only."""

import logging
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "raw" / "aiml_user_churn.csv"
COLUMN_INDICES = (1, 3, 4, 5, 6, 7, 8, 10)
COLUMN_NAMES = (
    "age",
    "tenure_months",
    "monthly_charge",
    "total_spend",
    "login_frequency_monthly",
    "support_tickets_raised",
    "last_login_days_ago",
    "churned",
)

FloatArray = NDArray[np.float64]


def load_churn_numeric_data(csv_path: Path) -> FloatArray:
    """Load selected numeric columns from the churn CSV with np.genfromtxt."""
    # usecols skips text columns (user_id, gender, plan_type) so all values are float.
    return np.genfromtxt(
        csv_path,
        delimiter=",",
        skip_header=1,
        usecols=COLUMN_INDICES,
        dtype=np.float64,
    )


def compute_column_summary(
    data: FloatArray,
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Return per-column mean, standard deviation, and correlation with churned."""
    means = np.mean(data, axis=0)
    stds = np.std(data, axis=0)
    # rowvar=False treats each column as a variable; last column (-1) is churned.
    corr_matrix = np.corrcoef(data, rowvar=False)
    churn_corr = corr_matrix[:, -1]
    return means, stds, churn_corr


def log_summary_table(
    names: tuple[str, ...],
    means: FloatArray,
    stds: FloatArray,
    correlations: FloatArray,
) -> None:
    """Log a readable table of mean, std, and correlation with churned."""
    logger.info("%-24s %10s %10s %12s", "column", "mean", "std", "corr_churn")
    logger.info("-" * 60)
    for name, mean_val, std_val, corr_val in zip(names, means, stds, correlations):
        logger.info("%-24s %10.2f %10.2f %12.4f", name, mean_val, std_val, corr_val)


def main() -> None:
    """Load churn data, compute summary stats, and log the results table."""
    data = load_churn_numeric_data(DATA_FILE)
    logger.info(
        "Loaded %s rows x %s columns from %s",
        data.shape[0],
        data.shape[1],
        DATA_FILE.name,
    )
    means, stds, correlations = compute_column_summary(data)
    log_summary_table(COLUMN_NAMES, means, stds, correlations)


if __name__ == "__main__":
    main()
