"""Create 1D, 2D and 3D NumPy arrays and verify their shapes."""

import logging

import numpy as np

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


def show_shapes() -> None:
    """Create three arrays and log their shapes."""
    one_d = np.arange(6)
    two_d = one_d.reshape(2, 3)
    three_d = np.arange(12).reshape(2, 2, 3)
    logger.info("1D shape: %s", one_d.shape)
    logger.info("2D shape: %s", two_d.shape)
    logger.info("3D shape: %s", three_d.shape)


if __name__ == "__main__":
    show_shapes()
    