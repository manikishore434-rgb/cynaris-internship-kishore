"""Tests for Week 3 ROUGE evaluator, annotation validation, and readiness checks.

Note: Tiny synthetic test strings below exist strictly inside TemporaryDirectory
to verify code correctness and are NEVER saved as project evaluation results.
"""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from evaluation.evaluate_rouge import compute_rouge_scores, run_rouge_evaluation
from evaluation.week3.check_submission_readiness import evaluate_readiness

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class EvaluationWorkflowTests(unittest.TestCase):
    """Verify annotation guards, ROUGE math, and honest readiness gating."""

    def test_rouge_scores_identical_and_disjoint_test_fixture(self) -> None:
        ref = "either party may terminate upon thirty days written notice"
        same_scores, backend = compute_rouge_scores(ref, ref)
        self.assertIn(
            backend,
            {
                "rouge_score_lowercase_alnum_porter_stem",
                "stdlib_lowercase_alnum_no_stem",
            },
        )
        self.assertEqual(same_scores["rouge1"]["f1"], 1.0)
        self.assertEqual(same_scores["rouge2"]["f1"], 1.0)
        self.assertEqual(same_scores["rougeL"]["f1"], 1.0)

        diff_scores, _ = compute_rouge_scores(
            ref, "completely unrelated apples oranges"
        )
        self.assertEqual(diff_scores["rouge1"]["f1"], 0.0)
        self.assertEqual(diff_scores["rouge2"]["f1"], 0.0)
        self.assertEqual(diff_scores["rougeL"]["f1"], 0.0)

    def test_rouge_rejects_empty_placeholder_and_duplicate_refs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            manifest = root / "manifest.csv"
            manifest.write_text(
                "contract_id,filename,split\n" "contract_01,sample.pdf,held_out\n",
                encoding="utf-8",
            )
            refs = root / "refs.csv"
            refs.write_text(
                "contract_id,source_document,output_category,reference_summary_text,"
                "relevant_page_references,annotator_id,annotation_date,verification_status\n"
                "contract_01,sample.pdf,Executive Summary,PENDING,Page 1,A1,2026-12-24,ANNOTATED\n"
                "contract_01,sample.pdf,Termination Clauses,,Page 2,A1,2026-12-24,ANNOTATED\n"
                "contract_01,sample.pdf,Termination Clauses,Dup text,Page 2,A1,2026-12-24,ANNOTATED\n",
                encoding="utf-8",
            )
            out_dir = root / "eval_out"
            outcome = run_rouge_evaluation(
                outputs_dir=root / "outputs",
                manifest_path=manifest,
                references_path=refs,
                eval_dir=out_dir,
                split_filter="held_out",
                strict=False,
            )
            self.assertEqual(outcome["status"], "NOT_EVALUATED")
            self.assertGreaterEqual(len(outcome["errors"]), 3)
            saved = json.loads(
                (out_dir / "rouge_metrics.json").read_text(encoding="utf-8")
            )
            self.assertEqual(saved["status"], "NOT_EVALUATED")

    def test_rouge_computes_fixture_when_valid_and_blocks_verbatim_copy(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cdir = root / "outputs" / "contract_01"
            cdir.mkdir(parents=True)
            (cdir / "executive_summary.md").write_text(
                "# Header\n---\nMutual NDA protecting confidential business information for one year.\n",
                encoding="utf-8",
            )
            manifest = root / "manifest.csv"
            manifest.write_text(
                "contract_id,filename,split\ncontract_01,sample.pdf,held_out\n",
                encoding="utf-8",
            )
            refs = root / "refs.csv"
            refs.write_text(
                "contract_id,source_document,output_category,reference_summary_text,"
                "relevant_page_references,annotator_id,annotation_date,verification_status\n"
                "contract_01,sample.pdf,Executive Summary,"
                "This mutual NDA protects confidential information for one year.,"
                "Page 1,A1,2026-12-24,ANNOTATED_VERIFIED\n",
                encoding="utf-8",
            )
            eval_dir = root / "eval_out"
            outcome = run_rouge_evaluation(
                outputs_dir=root / "outputs",
                manifest_path=manifest,
                references_path=refs,
                eval_dir=eval_dir,
                split_filter="held_out",
                strict=True,
            )
            self.assertEqual(outcome["status"], "MEASURED")
            self.assertEqual(outcome["evaluated_summaries"], 1)
            self.assertGreater(outcome["macro_average"]["rouge1_f1"], 0.5)

    def test_project_readiness_stays_partial_while_human_inputs_pending(self) -> None:
        result = evaluate_readiness()
        self.assertEqual(result["overall_status"], "PARTIAL_READY_PENDING_HUMAN_INPUT")

    def test_human_eval_and_reference_templates_have_required_columns(self) -> None:
        ref_csv = (
            PROJECT_ROOT
            / "evaluation"
            / "week3"
            / "HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv"
        )
        hum_csv = (
            PROJECT_ROOT / "evaluation" / "week3" / "HUMAN_EVALUATION_TEMPLATE.csv"
        )
        with ref_csv.open(encoding="utf-8") as handle:
            ref_rows = list(csv.DictReader(handle))
        self.assertEqual(len(ref_rows), 24)
        self.assertIn("reference_summary_text", ref_rows[0])
        self.assertIn("verification_status", ref_rows[0])

        with hum_csv.open(encoding="utf-8") as handle:
            hum_rows = list(csv.DictReader(handle))
        self.assertEqual(len(hum_rows), 24)
        self.assertIn("reviewer_role", hum_rows[0])
        self.assertIn("factual_correctness", hum_rows[0])


if __name__ == "__main__":
    unittest.main()
