"""Validation tests for Clarivex Week 5 five-contract deliverables."""

import csv
import json
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_W5 = PROJECT_ROOT / "outputs" / "week5"
EVAL_W5 = PROJECT_ROOT / "evaluation" / "week5"

REQUIRED_FILES = (
    "executive_summary.md",
    "party_obligations.md",
    "termination_clauses.md",
    "penalty_clauses.md",
    "renewal_terms.md",
    "flagged_risk_clauses.md",
    "complete_summary.json",
)


class Week5FiveContractTests(unittest.TestCase):
    """Verify all 5 contract folders, 30 sections, manifest, and metrics."""

    def test_all_five_contract_folders_and_35_files_exist(self) -> None:
        dirs = sorted(p for p in OUT_W5.iterdir() if p.is_dir())
        self.assertEqual(
            [p.name for p in dirs],
            [f"contract_0{i}" for i in range(1, 6)],
        )
        filenames_seen: set[str] = set()
        for cdir in dirs:
            for fname in REQUIRED_FILES:
                fpath = cdir / fname
                self.assertTrue(fpath.exists(), f"Missing {fpath}")
                self.assertGreater(fpath.stat().st_size, 80, f"Too small: {fpath}")
            summary = json.loads(
                (cdir / "complete_summary.json").read_text(encoding="utf-8")
            )
            self.assertEqual(len(summary["sections"]), 6)
            filenames_seen.add(summary["filename"])
        self.assertEqual(len(filenames_seen), 5)
        self.assertIn("p52_contract_5.md", filenames_seen)

    def test_manifest_and_metrics_consistency(self) -> None:
        with (EVAL_W5 / "five_contract_manifest.csv").open(encoding="utf-8") as h:
            manifest = list(csv.DictReader(h))
        self.assertEqual(len(manifest), 5)
        self.assertEqual(len({r["filename"] for r in manifest}), 5)
        splits = {r["split"] for r in manifest}
        self.assertIn("development", splits)
        self.assertIn("held_out", splits)

        with (EVAL_W5 / "metrics.csv").open(encoding="utf-8") as h:
            csv_rows = list(csv.DictReader(h))
        payload = json.loads((EVAL_W5 / "metrics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(csv_rows), len(payload["rows"]))
        self.assertEqual(payload["aggregate"]["contracts_tested"], 5)
        self.assertEqual(payload["aggregate"]["six_section_completeness"], "30/30")
        # Confirm ROUGE & human ratings are honestly NOT_EVALUATED.
        rouge = [r for r in csv_rows if "ROUGE" in r["metric_name"]]
        human = [r for r in csv_rows if "Two-lawyer" in r["metric_name"]]
        self.assertEqual(rouge[0]["measured_value"], "NOT_EVALUATED")
        self.assertEqual(human[0]["measured_value"], "NOT_EVALUATED")


if __name__ == "__main__":
    unittest.main()
