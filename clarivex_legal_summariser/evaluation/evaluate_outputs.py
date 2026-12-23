"""Pandas evaluation helper for lawyer ratings and clause-coverage checks."""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

TARGET_AVG_RATING = 4.0
REQUIRED_CLAUSES = (
    "Executive Summary",
    "Party-wise Obligations",
    "Termination Clauses",
    "Penalty Clauses",
    "Renewal Terms",
    "Flagged Risk Clauses",
)


def evaluate_lawyer_ratings(ratings_csv: Path) -> pd.DataFrame:
    """Summarise 1-5 scores from two lawyers against the >= 4.0 target.

    Expected CSV columns: contract_id, lawyer_id, category, score.
    """
    df = pd.read_csv(ratings_csv)
    required_cols = {"contract_id", "lawyer_id", "category", "score"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Ratings CSV missing required columns: {sorted(missing)}")

    summary = (
        df.groupby("category", as_index=False)["score"]
        .agg(mean_score="mean", min_score="min", max_score="max", n_ratings="count")
        .round(2)
    )
    overall_mean = float(df["score"].mean())
    summary["meets_target_4_of_5"] = summary["mean_score"] >= TARGET_AVG_RATING
    logger.info(
        "Overall average rating: %.2f / 5.0 (target >= %.1f, met=%s)",
        overall_mean,
        TARGET_AVG_RATING,
        overall_mean >= TARGET_AVG_RATING,
    )
    return summary


def check_clause_coverage(sections: dict[str, str]) -> pd.DataFrame:
    """Build a checklist showing which of the 6 required categories are populated."""
    rows = []
    for clause in REQUIRED_CLAUSES:
        text = sections.get(clause, "").strip()
        is_missing = not text or text.lower().rstrip(".") == "not found in the contract"
        rows.append(
            {
                "category": clause,
                "found_in_contract": not is_missing,
                "char_count": len(text),
            }
        )
    return pd.DataFrame(rows)
