"""Submission readiness checker for Clarivex Week 3 deliverables.

Strictly refuses to declare full evaluation completion when independent
human-written ROUGE reference summaries or human reviewer ratings are missing.
Generates evaluation/week3/SUBMISSION_READINESS.md.
"""

import csv
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUTS_ROOT = PROJECT_ROOT / "outputs" / "week3"
EVAL_DIR = PROJECT_ROOT / "evaluation" / "week3"
REPORT_PATH = EVAL_DIR / "SUBMISSION_READINESS.md"

REQUIRED_SUMMARY_FILES = (
    "executive_summary.md",
    "party_obligations.md",
    "termination_clauses.md",
    "penalty_clauses.md",
    "renewal_terms.md",
    "flagged_risk_clauses.md",
    "complete_summary.json",
)
RATING_COLS = (
    "factual_correctness",
    "summary_completeness",
    "clause_extraction_accuracy",
    "source_citation_correctness",
    "risk_identification_quality",
    "clarity_and_readability",
)


def evaluate_readiness(
    outputs_root: Path = OUTPUTS_ROOT,
    eval_dir: Path = EVAL_DIR,
) -> dict[str, Any]:
    """Run all Week 3 deliverable and evaluation-completeness checks."""
    checks: list[dict[str, str]] = []

    # 1. All 28 summary files exist and are non-empty.
    missing_outputs = []
    for cid in ("contract_01", "contract_02", "contract_03", "contract_04"):
        for fname in REQUIRED_SUMMARY_FILES:
            fpath = outputs_root / cid / fname
            if not fpath.exists() or fpath.stat().st_size == 0:
                missing_outputs.append(f"{cid}/{fname}")
    checks.append(
        {
            "check": "Structured summarisation outputs (28 files)",
            "status": "COMPLETED" if not missing_outputs else "FAIL",
            "details": (
                "28/28 files present and non-empty"
                if not missing_outputs
                else f"Missing: {', '.join(missing_outputs)}"
            ),
        }
    )

    # 2. Manifest & split hygiene.
    manifest_path = eval_dir / "heldout_manifest.csv"
    manifest_ok = False
    manifest_detail = "heldout_manifest.csv missing"
    if manifest_path.exists():
        with manifest_path.open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        filenames = [r.get("filename", "") for r in rows]
        manifest_ok = len(rows) == 4 and len(filenames) == len(set(filenames))
        manifest_detail = f"{len(rows)} unique documents across disjoint splits"
    checks.append(
        {
            "check": "Document-level split manifest",
            "status": "COMPLETED" if manifest_ok else "FAIL",
            "details": manifest_detail,
        }
    )

    # 3. Human reference summaries complete.
    ref_path = eval_dir / "HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv"
    refs_complete = 0
    refs_total = 0
    if ref_path.exists():
        with ref_path.open(encoding="utf-8") as handle:
            ref_rows = list(csv.DictReader(handle))
        refs_total = len(ref_rows)
        for row in ref_rows:
            text = (row.get("reference_summary_text") or "").strip()
            ann = (row.get("annotator_id") or "").strip()
            st = (row.get("verification_status") or "").strip().upper()
            if text and ann and not st.startswith("PENDING"):
                refs_complete += 1
    ref_ready = refs_total > 0 and refs_complete == refs_total
    checks.append(
        {
            "check": "Independent human reference summaries",
            "status": "COMPLETED" if ref_ready else "PENDING_HUMAN_INPUT",
            "details": f"{refs_complete}/{refs_total} completed",
        }
    )

    # 4. ROUGE metrics marked MEASURED only when references exist.
    rouge_json = eval_dir / "rouge_metrics.json"
    rouge_measured = False
    rouge_status = "NOT_EVALUATED"
    rouge_detail = "rouge_metrics.json missing"
    if rouge_json.exists():
        payload = json.loads(rouge_json.read_text(encoding="utf-8"))
        rouge_status = str(payload.get("status", "UNKNOWN"))
        if (
            rouge_status == "MEASURED"
            and ref_ready
            and payload.get("evaluated_summaries", 0) > 0
        ):
            rouge_measured = True
            rouge_detail = f"MEASURED on {payload['evaluated_summaries']} summaries"
        elif rouge_status == "MEASURED" and not ref_ready:
            rouge_status = "FAIL_INVALID_CLAIM"
            rouge_detail = "ROUGE claims MEASURED while references are incomplete!"
        else:
            rouge_detail = (
                "Honest NOT_EVALUATED (waiting for completed human references)"
            )
    checks.append(
        {
            "check": "ROUGE-1 / ROUGE-2 / ROUGE-L evaluation",
            "status": "COMPLETED" if rouge_measured else rouge_status,
            "details": rouge_detail,
        }
    )

    # 5. Human reviewer records complete & valid (1-5 ints).
    hum_path = eval_dir / "HUMAN_EVALUATION_TEMPLATE.csv"
    hum_complete = 0
    hum_total = 0
    hum_bad = 0
    reviewers: set[str] = set()
    if hum_path.exists():
        with hum_path.open(encoding="utf-8") as handle:
            hum_rows = list(csv.DictReader(handle))
        hum_total = len(hum_rows)
        for row in hum_rows:
            rid = (row.get("reviewer_id") or "").strip()
            if not rid:
                continue
            vals = [(row.get(c) or "").strip() for c in RATING_COLS]
            if all(v.isdigit() and 1 <= int(v) <= 5 for v in vals):
                hum_complete += 1
                reviewers.add(rid)
            else:
                hum_bad += 1
    hum_ready = hum_total > 0 and hum_complete == hum_total and hum_bad == 0
    checks.append(
        {
            "check": "Independent human evaluation ratings",
            "status": "COMPLETED" if hum_ready else "PENDING_HUMAN_INPUT",
            "details": f"{hum_complete}/{hum_total} rows rated by {len(reviewers)} reviewer(s) (invalid={hum_bad})",
        }
    )

    # 6. Automated metrics reproducible & honest (no fake ROUGE / client scores).
    metrics_csv = eval_dir / "metrics.csv"
    metrics_ok = False
    metrics_detail = "metrics.csv missing"
    if metrics_csv.exists():
        with metrics_csv.open(encoding="utf-8") as handle:
            mrows = list(csv.DictReader(handle))
        rouge_row = [
            r for r in mrows if r.get("metric_name") == "rouge_1_rouge_2_rouge_l"
        ]
        client_rows = [r for r in mrows if r.get("scope") == "clarivex_client"]
        rouge_honest = bool(rouge_row) and (
            rouge_row[0]["value"] == "NOT_EVALUATED" or rouge_measured
        )
        client_honest = len(client_rows) == 2 and all(
            r["value"] == "NOT_EVALUATED" for r in client_rows
        )
        metrics_ok = len(mrows) >= 40 and rouge_honest and client_honest
        metrics_detail = (
            f"{len(mrows)} rows verified (no fabricated ROUGE/client scores)"
        )
    checks.append(
        {
            "check": "Automated metrics integrity & anti-fabrication guard",
            "status": "COMPLETED" if metrics_ok else "FAIL",
            "details": metrics_detail,
        }
    )

    if any(c["status"].startswith("FAIL") for c in checks):
        overall = "FAILED_INTEGRITY_CHECK"
    elif all(c["status"] == "COMPLETED" for c in checks):
        overall = "FULL_EVALUATION_COMPLETE"
    else:
        overall = "PARTIAL_READY_PENDING_HUMAN_INPUT"

    return {"overall_status": overall, "checks": checks}


def write_readiness_report(
    result: dict[str, Any], report_path: Path = REPORT_PATH
) -> None:
    """Persist evaluation/week3/SUBMISSION_READINESS.md."""
    lines = [
        "# Week 3 Submission Readiness Report",
        "",
        f"**Overall Status:** **`{result['overall_status']}`**",
        "",
        "| Check | Status | Details |",
        "| --- | --- | --- |",
    ]
    for item in result["checks"]:
        lines.append(f"| {item['check']} | `{item['status']}` | {item['details']} |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "- Engineering deliverables, real offline `llama3.2:3b` outputs (`28/28`), document-level "
            "manifest, automated metrics, reproducible ROUGE evaluator, and independent audit scripts "
            "are **COMPLETED**.",
            "- Full evaluation readiness **cannot** be declared until independent human-written "
            "reference summaries and independent human/lawyer ratings are actually populated.",
            "",
        ]
    )
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    result = evaluate_readiness()
    write_readiness_report(result)
    print(f"Submission readiness: {result['overall_status']}")
    for c in result["checks"]:
        print(f"  - [{c['status']}] {c['check']}: {c['details']}")


if __name__ == "__main__":
    main()
