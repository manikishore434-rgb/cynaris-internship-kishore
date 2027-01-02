"""Unit tests for the W1D4 student dataset generator."""

import unittest

import pandas as pd

from src.config import MISSING_PER_COLUMN, SCORE_COLUMNS, STUDENT_COUNT
from src.utils import create_student_data


class TestCreateStudentData(unittest.TestCase):
    """Tests for `create_student_data`."""

    def test_shape_and_columns(self) -> None:
        """Dataset has expected row count and columns."""
        students = create_student_data()
        expected_columns = [
            "student_id",
            "name",
            "age",
            "math",
            "python",
            "ml_score",
            "attended",
        ]
        self.assertEqual(len(students), STUDENT_COUNT)
        self.assertEqual(list(students.columns), expected_columns)

    def test_missing_value_counts(self) -> None:
        """Each score column has the configured missing value count."""
        students = create_student_data()
        for column in SCORE_COLUMNS:
            self.assertEqual(int(students[column].isna().sum()), MISSING_PER_COLUMN)

    def test_reproducibility(self) -> None:
        """Repeated calls with the default seed match identically."""
        first = create_student_data()
        second = create_student_data()
        pd.testing.assert_frame_equal(first, second)


if __name__ == "__main__":
    unittest.main()
