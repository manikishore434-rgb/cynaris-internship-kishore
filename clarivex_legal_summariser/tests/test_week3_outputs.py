"""Validation tests for Week 3 structured outputs, manifests, and metrics."""

import csv
import json
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_ROOT = PROJECT_ROOT / "outputs" / "week3"
EVAL_ROOT = PROJECT_ROOT / "evaluation" / "week3"

REQUIRED_OUTPUT_FILES = (
    "executive_summary.md",
    "party_obligations.md",
    "termination_clauses.md",
    "penalty_clauses.md",
    "renewal_terms.md",
    "flagged_risk_clauses.md",
    "complete_summary.json",
)


class Week3DeliverableValidationTests(unittest.TestCase):
    """Verify generated Week 3 output folders, CSV/JSON schemas, and split hygiene."""

    def test_all_contract_output_folders_complete(self) -> None:
        contract_dirs = sorted(p for p in OUTPUTS_ROOT.iterdir() if p.is_dir())
        self.assertEqual(
            [p.name for p in contract_dirs],
            ["contract_01", "contract_02", "contract_03", "contract_04"],
        )
        for cdir in contract_dirs:
            for fname in REQUIRED_OUTPUT_FILES:
                fpath = cdir / fname
                self.assertTrue(fpath.exists(), f"Missing {fpath}")
                self.assertGreater(fpath.stat().st_size, 100, f"Empty {fpath}")

            summary = json.loads(
                (cdir / "complete_summary.json").read_text(encoding="utf-8")
            )
            for key in (
                "contract_id",
                "filename",
                "split",
                "model",
                "source_pdf_sha256",
                "raw_report_path",
                "clause_presence_metrics",
                "citation_audit",
                "sections",
            ):
                self.assertIn(key, summary)
            self.assertEqual(len(summary["sections"]), 6)

    def test_manifest_splits_are_document_disjoint(self) -> None:
        manifest_path = EVAL_ROOT / "heldout_manifest.csv"
        with manifest_path.open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 4)
        filenames = [row["filename"] for row in rows]
        self.assertEqual(len(filenames), len(set(filenames)))
        splits = {row["split"] for row in rows}
        self.assertIn("development", splits)
        self.assertIn("held_out", splits)
        # Confirm no document is mislabelled as having ROUGE prose references.
        for row in rows:
            self.assertEqual(row["has_reference_summary_for_rouge"], "False")

    def test_metrics_csv_and_json_consistent(self) -> None:
        metrics_csv = EVAL_ROOT / "metrics.csv"
        metrics_json = EVAL_ROOT / "metrics.json"
        with metrics_csv.open(encoding="utf-8") as handle:
            csv_rows = list(csv.DictReader(handle))
        payload = json.loads(metrics_json.read_text(encoding="utf-8"))
        self.assertEqual(len(csv_rows), len(payload["rows"]))
        self.assertGreaterEqual(len(csv_rows), 40)

        # Ensure ROUGE and client metrics are honestly marked NOT_EVALUATED.
        rouge_rows = [
            r for r in csv_rows if r["metric_name"] == "rouge_1_rouge_2_rouge_l"
        ]
        self.assertEqual(len(rouge_rows), 1)
        self.assertEqual(rouge_rows[0]["value"], "NOT_EVALUATED")

        client_rows = [r for r in csv_rows if r["scope"] == "clarivex_client"]
        self.assertEqual(len(client_rows), 2)
        for row in client_rows:
            self.assertEqual(row["value"], "NOT_EVALUATED")


if __name__ == "__main__":
    unittest.main()
