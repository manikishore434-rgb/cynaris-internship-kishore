"""Unit tests for Week 6 clause answer-key metrics, lawyer aggregator, and CLI."""

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVAL_W6 = PROJECT_ROOT / "evaluation" / "week6"
sys.path.insert(0, str(PROJECT_ROOT))
from evaluation.run_week6 import aggregate_lawyer_ratings


class Week6EvaluationTests(unittest.TestCase):
    """Verify Week 6 metrics, pending lawyer guard, and CLI smoke test."""

    def test_metrics_csv_and_json_match_and_no_fake_lawyer_scores(self) -> None:
        with (EVAL_W6 / "metrics.csv").open(encoding="utf-8") as h:
            csv_rows = list(csv.DictReader(h))
        payload = json.loads((EVAL_W6 / "metrics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(csv_rows), len(payload["summaries"]))
        self.assertEqual(payload["answer_key_rows"], 30)
        self.assertEqual(payload["lawyer_evaluation"]["status"], "PENDING_HUMAN_INPUT")
        self.assertIsNone(payload["lawyer_evaluation"]["combined_mean"])

    def test_lawyer_aggregator_computes_real_scores_when_complete(self) -> None:
        header = (
            "reviewer_id,reviewer_role,contract_id,output_category,evaluation_date,"
            "factual_correctness,summary_completeness,clause_extraction_accuracy,"
            "source_citation_correctness,risk_identification_quality,clarity_and_readability,comments\n"
        )
        with tempfile.TemporaryDirectory() as td:
            r1 = Path(td) / "r1.csv"
            r2 = Path(td) / "r2.csv"
            r1.write_text(
                header
                + "L1,qualified_lawyer,c1,Executive Summary,2026-12-30,4,4,4,4,4,4,ok\n",
                encoding="utf-8",
            )
            r2.write_text(
                header
                + "L2,qualified_lawyer,c1,Executive Summary,2026-12-30,5,5,5,5,5,5,great\n",
                encoding="utf-8",
            )
            out = aggregate_lawyer_ratings(r1, r2)
            self.assertEqual(out["status"], "MEASURED")
            self.assertEqual(out["combined_mean"], 4.5)
            self.assertTrue(out["meets_target_4_of_5"])

    def test_cli_help_and_check_ollama_flag_exist(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "main.py"), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("--pdf", proc.stdout)
        self.assertIn("--check-ollama", proc.stdout)


if __name__ == "__main__":
    unittest.main()
