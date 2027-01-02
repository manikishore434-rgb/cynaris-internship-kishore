# Architecture

## Overview
This project performs reproducible exploratory data analysis (EDA) on a synthetic 20-row student dataset. Configuration constants and dataset generation logic are separated from notebook presentation and validated by unit tests.

## Directory Structure
- `src/config.py`: Holds constants for the random seed, dataset size, missing value count, column lists, numeric bounds, and plot dimensions.
- `src/utils.py`: Implements `create_student_data` and `_inject_missing_scores` to generate the deterministic `pandas.DataFrame` with missing score values.
- `notebooks/w1d4_eda.ipynb`: Loads `src.config` and `src.utils`, computes summary statistics, plots histograms, a correlation heatmap, and category bar charts, checks attendance-grouped score means, and documents observations and an EDA narrative.
- `tests/test_utils.py`: Unit tests verifying row count, column schema, missing value counts per score column, and seed reproducibility.

## Data Flow
1. `src.config` defines generation parameters and column schemas.
2. `src.utils.create_student_data()` builds a reproducible `DataFrame` using `numpy.random.default_rng(RANDOM_SEED)` and replaces `MISSING_PER_COLUMN` values with `NaN` in each score column.
3. `notebooks/w1d4_eda.ipynb` runs descriptive statistics, visualizations, and grouped checks on the generated `DataFrame`.
