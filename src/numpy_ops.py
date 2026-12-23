"""Demonstrate NumPy broadcasting, vectorised ops, and matrix multiplication."""

import logging

import numpy as np
from numpy.typing import NDArray

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

FloatArray = NDArray[np.float64]


def add_row_vector(matrix: FloatArray, row_vector: FloatArray) -> FloatArray:
    """Add a 1D row vector to every row of a 2D array using broadcasting."""
    # NumPy stretches row_vector across axis 0 without copying data.
    result = matrix + row_vector
    logger.info("Broadcast add (matrix + row_vector):\n%s", result)
    return result


def scale_columns(matrix: FloatArray, column_factors: FloatArray) -> FloatArray:
    """Multiply each column of a 2D array by its factor using broadcasting."""
    result = matrix * column_factors
    logger.info("Broadcast scale (matrix * column_factors):\n%s", result)
    return result


def apply_vectorised_ops(
    first: FloatArray, second: FloatArray
) -> dict[str, FloatArray]:
    """Apply square, add, multiply, and a linear-quadratic formula element-wise."""
    # Vectorised ops run in C instead of slow Python loops.
    squared = np.square(first)
    added = np.add(first, second)
    multiplied = np.multiply(first, second)
    formula = 2.0 * squared + 3.0 * second - 1.0
    results = {
        "squared": squared,
        "added": added,
        "multiplied": multiplied,
        "formula": formula,
    }
    logger.info("Vectorised ops:\n%s", results)
    return results


def multiply_matrices(left: FloatArray, right: FloatArray) -> FloatArray:
    """Compute the matrix product of two compatible 2D arrays with np.matmul."""
    # Shapes (m, k) and (k, n) must agree on the inner dimension k.
    product = np.matmul(left, right)
    logger.info("Matrix multiplication (np.matmul):\n%s", product)
    return product


def main() -> None:
    """Run sample inputs through each NumPy operation."""
    matrix = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    row_vector = np.array([10.0, 20.0, 30.0])
    column_factors = np.array([0.5, 2.0, 10.0])
    first = np.array([1.0, 2.0, 3.0, 4.0])
    second = np.array([5.0, 6.0, 7.0, 8.0])
    right = np.array([[1.0, 0.0], [0.0, 1.0], [2.0, 3.0]])

    add_row_vector(matrix, row_vector)
    scale_columns(matrix, column_factors)
    apply_vectorised_ops(first, second)
    multiply_matrices(matrix, right)


if __name__ == "__main__":
    main()
