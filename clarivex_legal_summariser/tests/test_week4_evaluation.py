"""Unit tests for Week 4 answer-key validation, metrics, and split hygiene."""

import unittest
from pathlib import Path

from modules.week4_evaluation import clauses_match, compute_prf, evaluate_predictions
from modules.week4_extraction import (
    DEFAULT_RAW_DIR,
    HELD_OUT_CONTRACT,
    SIX_CATEGORIES,
    load_and_validate_answer_key,
    load_contracts,
)


class Week4EvaluationTests(unittest.TestCase):
    """Verify metric math, zero denominators, schema checks, and held-out split."""

    def test_compute_prf_handles_zero_denominators(self) -> None:
        self.assertEqual(
            compute_prf(0, 0, 0), {"precision": 0.0, "recall": 0.0, "f1_score": 0.0}
        )
        self.assertEqual(
            compute_prf(0, 2, 3), {"precision": 0.0, "recall": 0.0, "f1_score": 0.0}
        )
        self.assertEqual(
            compute_prf(4, 1, 0), {"precision": 0.8, "recall": 1.0, "f1_score": 0.8889}
        )

    def test_answer_key_schema_and_held_out_separation(self) -> None:
        contracts = load_contracts(DEFAULT_RAW_DIR)
        cids = {c.contract_id for c in contracts}
        rows, report = load_and_validate_answer_key(
            DEFAULT_RAW_DIR / "p52_clause_answer_key.csv", cids
        )
        self.assertTrue(report["is_valid"])
        self.assertEqual(len(rows), 30)
        self.assertEqual(report["null_or_blank_rows"], 0)
        self.assertEqual(report["duplicate_rows"], 0)

        dev_ids = {c.contract_id for c in contracts if c.split == "development"}
        held_ids = {c.contract_id for c in contracts if c.split == "held_out"}
        self.assertEqual(len(dev_ids), 4)
        self.assertEqual(held_ids, {HELD_OUT_CONTRACT})
        self.assertTrue(dev_ids.isdisjoint(held_ids))

    def test_evaluate_predictions_counts_tp_fp_fn(self) -> None:
        answer_key = [
            {
                "file": "c1.md",
                "clause_type": "termination",
                "expected_text": "Either party may terminate with 30 days notice.",
            },
            {
                "file": "c1.md",
                "clause_type": "penalty",
                "expected_text": "Delay attracts 1% weekly penalty.",
            },
        ]
        preds = [
            {
                "contract_id": "c1.md",
                "extractions": {
                    cat: (
                        [{"text": "Either party may terminate with 30 days notice."}]
                        if cat == "termination"
                        else (
                            [{"text": "Wrong penalty sentence."}]
                            if cat == "penalty"
                            else []
                        )
                    )
                    for cat in SIX_CATEGORIES
                },
            }
        ]
        ev = evaluate_predictions(
            preds, answer_key, "test", "held_out", "exact_normalized"
        )
        self.assertEqual(ev["overall"]["tp"], 1)
        self.assertEqual(ev["overall"]["fp"], 1)
        self.assertEqual(ev["overall"]["fn"], 1)
        self.assertEqual(ev["overall"]["f1_score"], 0.5)

    def test_overlap_matching_handles_minor_variance(self) -> None:
        exp = "Delay attracts liquidated damages of 2% of the monthly fee per week."
        pred = "Delay attracts liquidated damages of 2% of the monthly fee per week"
        self.assertTrue(clauses_match(exp, pred, "exact_normalized"))
        self.assertTrue(clauses_match(exp, pred, "token_overlap_85"))


if __name__ == "__main__":
    unittest.main()
