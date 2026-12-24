"""Reproducible ROUGE-1 / ROUGE-2 / ROUGE-L evaluator for Week 3 summaries.

Strict honesty rules:
- Never fabricates ROUGE scores when human-written reference summaries are missing.
- Rejects empty, placeholder, duplicate, and invalid reference rows.
- Supports rouge_score (Porter stemming) when installed; falls back cleanly to a
  deterministic standard-library lowercase alphanumeric ROUGE-1/2/L implementation
  and records the exact tokenizer/stemming backend in every output file.
"""

import argparse
import csv
import importlib.util
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUTS_DIR = PROJECT_ROOT / "outputs" / "week3"
DEFAULT_MANIFEST_PATH = PROJECT_ROOT / "evaluation" / "week3" / "heldout_manifest.csv"
DEFAULT_REFERENCES_PATH = (
    PROJECT_ROOT / "evaluation" / "week3" / "HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv"
)
DEFAULT_EVAL_DIR = PROJECT_ROOT / "evaluation" / "week3"

CATEGORY_FILES: dict[str, str] = {
    "Executive Summary": "executive_summary.md",
    "Party-wise Obligations": "party_obligations.md",
    "Termination Clauses": "termination_clauses.md",
    "Penalty Clauses": "penalty_clauses.md",
    "Renewal Terms": "renewal_terms.md",
    "Flagged Risk Clauses": "flagged_risk_clauses.md",
}

PLACEHOLDER_TOKENS = {
    "todo",
    "tbd",
    "n/a",
    "na",
    "none",
    "pending",
    "pending_human_input",
    "pending_human_reference",
    "placeholder",
    "insert here",
}


def _tokenize(text: str) -> list[str]:
    """Lowercase alphanumeric tokenizer matching standard ROUGE preprocessing."""
    return re.findall(r"[a-z0-9]+", text.lower())


def _prf(overlap: int, pred_len: int, ref_len: int) -> dict[str, float]:
    """Compute precision, recall, and F1 from overlap and token lengths."""
    precision = overlap / pred_len if pred_len else 0.0
    recall = overlap / ref_len if ref_len else 0.0
    f1 = (
        2.0 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def _ngram_rouge(
    ref_tokens: list[str], pred_tokens: list[str], n: int
) -> dict[str, float]:
    """Compute ROUGE-n overlap F1/P/R using clipped n-gram counts."""
    ref_ngrams = Counter(
        tuple(ref_tokens[i : i + n]) for i in range(len(ref_tokens) - n + 1)
    )
    pred_ngrams = Counter(
        tuple(pred_tokens[i : i + n]) for i in range(len(pred_tokens) - n + 1)
    )
    overlap = sum(
        min(count, pred_ngrams.get(ng, 0)) for ng, count in ref_ngrams.items()
    )
    return _prf(overlap, sum(pred_ngrams.values()), sum(ref_ngrams.values()))


def _lcs_length(a: list[str], b: list[str]) -> int:
    """Compute longest common subsequence length with O(min(|a|,|b|)) memory."""
    if not a or not b:
        return 0
    if len(b) > len(a):
        a, b = b, a
    prev = [0] * (len(b) + 1)
    for tok_a in a:
        curr = [0] * (len(b) + 1)
        for j, tok_b in enumerate(b, start=1):
            curr[j] = prev[j - 1] + 1 if tok_a == tok_b else max(prev[j], curr[j - 1])
        prev = curr
    return prev[-1]


def compute_rouge_scores(
    reference: str, prediction: str
) -> tuple[dict[str, dict[str, float]], str]:
    """Return ROUGE-1, ROUGE-2, ROUGE-L metrics and backend identifier."""
    if importlib.util.find_spec("rouge_score") is not None:
        from rouge_score import rouge_scorer  # type: ignore[import-not-found]

        scorer = rouge_scorer.RougeScorer(
            ["rouge1", "rouge2", "rougeL"], use_stemmer=True
        )
        raw = scorer.score(reference, prediction)
        scores = {
            key: {
                "precision": round(raw[name].precision, 4),
                "recall": round(raw[name].recall, 4),
                "f1": round(raw[name].fmeasure, 4),
            }
            for key, name in (
                ("rouge1", "rouge1"),
                ("rouge2", "rouge2"),
                ("rougeL", "rougeL"),
            )
        }
        return scores, "rouge_score_lowercase_alnum_porter_stem"

    ref_tokens = _tokenize(reference)
    pred_tokens = _tokenize(prediction)
    lcs = _lcs_length(ref_tokens, pred_tokens)
    scores = {
        "rouge1": _ngram_rouge(ref_tokens, pred_tokens, 1),
        "rouge2": _ngram_rouge(ref_tokens, pred_tokens, 2),
        "rougeL": _prf(lcs, len(pred_tokens), len(ref_tokens)),
    }
    return scores, "stdlib_lowercase_alnum_no_stem"


def _strip_output_header(markdown_text: str) -> str:
    """Extract verbatim summary body after the metadata divider line '---'."""
    return (
        markdown_text.split("---", 1)[1].strip()
        if "---" in markdown_text
        else markdown_text.strip()
    )


def _is_placeholder(text: str) -> bool:
    """Detect blank or placeholder reference strings."""
    cleaned = text.strip()
    if not cleaned:
        return True
    low = cleaned.lower().rstrip(".")
    if low in PLACEHOLDER_TOKENS:
        return True
    if cleaned.startswith("<") and cleaned.endswith(">"):
        return True
    return False


def validate_references(
    references_path: Path,
    manifest_path: Path,
    split_filter: str | None = None,
) -> tuple[list[dict[str, str]], list[str]]:
    """Validate human reference rows and reject empty, duplicate, or bad entries."""
    with manifest_path.open(encoding="utf-8") as handle:
        manifest_rows = list(csv.DictReader(handle))
    allowed_splits = {row["contract_id"]: row["split"] for row in manifest_rows}
    if split_filter:
        allowed_ids = {cid for cid, sp in allowed_splits.items() if sp == split_filter}
    else:
        allowed_ids = set(allowed_splits.keys())

    with references_path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    errors: list[str] = []
    valid_rows: list[dict[str, str]] = []
    seen_keys: set[tuple[str, str]] = set()
    for idx, row in enumerate(rows, start=2):
        cid = (row.get("contract_id") or "").strip()
        cat = (row.get("output_category") or "").strip()
        if cid not in allowed_ids:
            continue
        if cat not in CATEGORY_FILES:
            errors.append(f"Row {idx}: unknown output_category '{cat}'")
            continue
        key = (cid, cat)
        if key in seen_keys:
            errors.append(f"Row {idx}: duplicate reference for ({cid}, '{cat}')")
            continue
        seen_keys.add(key)

        ref_text = (row.get("reference_summary_text") or "").strip()
        annotator = (row.get("annotator_id") or "").strip()
        status = (row.get("verification_status") or "").strip()
        if _is_placeholder(ref_text):
            errors.append(
                f"Row {idx}: missing/placeholder reference for ({cid}, '{cat}')"
            )
            continue
        if not annotator or status.upper().startswith("PENDING"):
            errors.append(
                f"Row {idx}: incomplete annotator/status for ({cid}, '{cat}')"
            )
            continue
        valid_rows.append(row)

    if not valid_rows and not errors:
        errors.append("No matching reference rows found for the requested split.")
    return valid_rows, errors


def _write_not_evaluated(
    eval_dir: Path,
    references_path: Path,
    split_filter: str | None,
    errors: list[str],
) -> None:
    """Persist honest NOT_EVALUATED artifacts without fabricating ROUGE scores."""
    eval_dir.mkdir(parents=True, exist_ok=True)
    csv_path = eval_dir / "rouge_metrics.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "scope",
                "contract_id",
                "output_category",
                "rouge1_f1",
                "rouge2_f1",
                "rougeL_f1",
                "backend",
                "status",
                "notes",
            ],
        )
        writer.writeheader()
        writer.writerow(
            {
                "scope": "aggregate",
                "contract_id": "ALL",
                "output_category": "ALL",
                "rouge1_f1": "NOT_EVALUATED",
                "rouge2_f1": "NOT_EVALUATED",
                "rougeL_f1": "NOT_EVALUATED",
                "backend": "none_executed",
                "status": "NOT_EVALUATED_PENDING_HUMAN_REFERENCES",
                "notes": f"{len(errors)} validation issue(s) in {references_path.name}",
            }
        )

    payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "NOT_EVALUATED",
        "reason": "Independent human-written reference summaries are incomplete.",
        "references_file": references_path.name,
        "split_filter": split_filter or "all_manifest_splits",
        "validation_issue_count": len(errors),
        "sample_issues": errors[:10],
        "evaluated_documents": 0,
        "evaluated_summaries": 0,
        "results": [],
    }
    (eval_dir / "rouge_metrics.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )

    lines = [
        "# ROUGE Evaluation Report — Clarivex Week 3",
        "",
        "**Status:** **`NOT EVALUATED` (PENDING HUMAN INPUT)**",
        "",
        "ROUGE-1, ROUGE-2, and ROUGE-L were **not** calculated because independent "
        "human-written reference summaries are not yet complete.",
        "",
        f"- **Reference file checked:** `{references_path.name}`",
        f"- **Split filter:** `{split_filter or 'all_manifest_splits'}`",
        f"- **Incomplete / invalid rows detected:** `{len(errors)}`",
        "- **Why no scores were generated:** Key-fact labels in `evaluation/ground_truth.json` "
        "are not prose reference summaries, and using LLM outputs as references would violate "
        "independent evaluation rules.",
        "",
        "## How to Run After Human Annotation",
        "1. Complete `evaluation/week3/HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv` following `REFERENCE_ANNOTATION_GUIDELINES.md`.",
        "2. Run:",
        "```powershell",
        "python evaluation/evaluate_rouge.py --references evaluation/week3/HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv --split held_out",
        "```",
        "",
    ]
    (eval_dir / "ROUGE_EVALUATION_REPORT.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def run_rouge_evaluation(
    outputs_dir: Path = DEFAULT_OUTPUTS_DIR,
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
    references_path: Path = DEFAULT_REFERENCES_PATH,
    eval_dir: Path = DEFAULT_EVAL_DIR,
    split_filter: str | None = None,
    strict: bool = False,
) -> dict[str, Any]:
    """Validate references and compute ROUGE-1/2/L only when complete."""
    valid_rows, errors = validate_references(
        references_path, manifest_path, split_filter
    )
    if errors:
        _write_not_evaluated(eval_dir, references_path, split_filter, errors)
        if strict:
            raise ValueError(f"ROUGE validation failed with {len(errors)} issue(s).")
        return {"status": "NOT_EVALUATED", "errors": errors, "evaluated_summaries": 0}

    results: list[dict[str, Any]] = []
    backend_used = ""
    docs_seen: set[str] = set()
    for row in valid_rows:
        cid = row["contract_id"].strip()
        cat = row["output_category"].strip()
        out_path = outputs_dir / cid / CATEGORY_FILES[cat]
        if not out_path.exists():
            raise FileNotFoundError(f"Missing generated summary file: {out_path}")
        pred_text = _strip_output_header(out_path.read_text(encoding="utf-8"))
        ref_text = row["reference_summary_text"].strip()
        # Guard against copying the generated summary verbatim as ground truth.
        if (
            _tokenize(pred_text) == _tokenize(ref_text)
            and len(_tokenize(ref_text)) > 12
        ):
            raise ValueError(
                f"Reference for ({cid}, '{cat}') matches generated summary verbatim."
            )
        scores, backend_used = compute_rouge_scores(ref_text, pred_text)
        docs_seen.add(cid)
        results.append(
            {
                "scope": "per_output",
                "contract_id": cid,
                "output_category": cat,
                "rouge1_f1": scores["rouge1"]["f1"],
                "rouge2_f1": scores["rouge2"]["f1"],
                "rougeL_f1": scores["rougeL"]["f1"],
                "backend": backend_used,
                "status": "MEASURED",
                "notes": f"annotator={row['annotator_id'].strip()}",
            }
        )

    macro_r1 = round(sum(r["rouge1_f1"] for r in results) / len(results), 4)
    macro_r2 = round(sum(r["rouge2_f1"] for r in results) / len(results), 4)
    macro_rl = round(sum(r["rougeL_f1"] for r in results) / len(results), 4)
    agg_row = {
        "scope": "macro_average",
        "contract_id": "ALL",
        "output_category": "ALL",
        "rouge1_f1": macro_r1,
        "rouge2_f1": macro_r2,
        "rougeL_f1": macro_rl,
        "backend": backend_used,
        "status": "MEASURED",
        "notes": f"docs={len(docs_seen)}, summaries={len(results)}",
    }
    all_rows = results + [agg_row]

    eval_dir.mkdir(parents=True, exist_ok=True)
    with (eval_dir / "rouge_metrics.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "MEASURED",
        "backend": backend_used,
        "split_filter": split_filter or "all_manifest_splits",
        "evaluated_documents": len(docs_seen),
        "evaluated_summaries": len(results),
        "macro_average": agg_row,
        "results": results,
    }
    (eval_dir / "rouge_metrics.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )
    lines = [
        "# ROUGE Evaluation Report — Clarivex Week 3",
        "",
        f"**Status:** `MEASURED` | **Backend:** `{backend_used}`",
        f"**Documents:** `{len(docs_seen)}` | **Summaries:** `{len(results)}`",
        "",
        f"- **Macro ROUGE-1 F1:** `{macro_r1}`",
        f"- **Macro ROUGE-2 F1:** `{macro_r2}`",
        f"- **Macro ROUGE-L F1:** `{macro_rl}`",
        "",
    ]
    (eval_dir / "ROUGE_EVALUATION_REPORT.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Reproducible ROUGE-1/2/L evaluator.")
    parser.add_argument("--outputs-dir", type=Path, default=DEFAULT_OUTPUTS_DIR)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST_PATH)
    parser.add_argument("--references", type=Path, default=DEFAULT_REFERENCES_PATH)
    parser.add_argument("--eval-dir", type=Path, default=DEFAULT_EVAL_DIR)
    parser.add_argument("--split", type=str, default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    outcome = run_rouge_evaluation(
        outputs_dir=args.outputs_dir,
        manifest_path=args.manifest,
        references_path=args.references,
        eval_dir=args.eval_dir,
        split_filter=args.split,
        strict=args.strict,
    )
    print(
        f"ROUGE evaluation status: {outcome['status']} (summaries={outcome['evaluated_summaries']})"
    )


if __name__ == "__main__":
    main()
