"""Utility functions for generating the W1D4 student dataset."""

import numpy as np
import pandas as pd

from src.config import (
    AGE_RANGE,
    ATTENDANCE_PROBS,
    MATH_SCORE_RANGE,
    MISSING_PER_COLUMN,
    ML_SCORE_RANGE,
    PYTHON_SCORE_RANGE,
    RANDOM_SEED,
    SCORE_COLUMNS,
    STUDENT_COUNT,
)


def create_student_data(
    seed: int = RANDOM_SEED,
    student_count: int = STUDENT_COUNT,
    missing_per_column: int = MISSING_PER_COLUMN,
) -> pd.DataFrame:
    """Build a reproducible sample student dataset with missing scores."""
    generator = np.random.default_rng(seed)
    students = pd.DataFrame(
        {
            "student_id": range(1, student_count + 1),
            "name": [f"Student_{i}" for i in range(1, student_count + 1)],
            "age": generator.integers(AGE_RANGE[0], AGE_RANGE[1], student_count),
            "math": generator.integers(
                MATH_SCORE_RANGE[0], MATH_SCORE_RANGE[1], student_count
            ),
            "python": generator.integers(
                PYTHON_SCORE_RANGE[0], PYTHON_SCORE_RANGE[1], student_count
            ),
            "ml_score": generator.integers(
                ML_SCORE_RANGE[0], ML_SCORE_RANGE[1], student_count
            ),
            "attended": generator.choice(
                [True, False], student_count, p=list(ATTENDANCE_PROBS)
            ),
        }
    )
    return _inject_missing_scores(students, generator, missing_per_column)


def _inject_missing_scores(
    students: pd.DataFrame,
    generator: np.random.Generator,
    missing_per_column: int,
) -> pd.DataFrame:
    """Set random entries in each score column to NaN."""
    result = students.copy()
    row_count = len(result)
    for column in SCORE_COLUMNS:
        rows = generator.choice(row_count, missing_per_column, replace=False)
        result[column] = result[column].astype(float)
        result.loc[rows, column] = np.nan
    return result
