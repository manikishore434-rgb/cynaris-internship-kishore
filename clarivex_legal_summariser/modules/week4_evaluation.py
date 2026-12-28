"""Week 4 six-category clause extraction evaluation utilities.

Computes TP, FP, FN, Precision, Recall, and F1 with zero-denominator safety
under two transparent matching modes:
- exact_normalized: whitespace/case/punctuation-normalized exact match
- token_overlap_85: token F1 overlap >= 0.85 against expected answer-key text
"""

import re
from collections import Counter
from typing import Any

from modules.week4_extraction import SIX_CATEGORIES


def _norm_exact(text: str) -> str:
    """Normalize casing, whitespace, and trailing punctuation for exact match."""
    cleaned = re.sub(r"[^a-z0-9%.()]+", " ", text.lower()).strip()
    return re.sub(r"\s+", " ", cleaned.rstrip(".")).strip()


def _tokens(text: str) -> list[str]:
    """Tokenize text into lowercase alphanumeric words/numbers."""
    return re.findall(r"[a-z0-9%.]+", text.lower())


def token_f1(expected: str, predicted: str) -> float:
    """Compute token-level F1 overlap between expected and predicted clauses."""
    exp_counts = Counter(_tokens(expected))
    pred_counts = Counter(_tokens(predicted))
    if not exp_counts or not pred_counts:
        return 0.0
    overlap = sum(min(c, pred_counts.get(tok, 0)) for tok, c in exp_counts.items())
    if overlap == 0:
        return 0.0
    p = overlap / sum(pred_counts.values())
    r = overlap / sum(exp_counts.values())
    return 2.0 * p * r / (p + r)


def clauses_match(
    expected: str, predicted: str, mode: str = "exact_normalized"
) -> bool:
    """Return True if predicted text matches expected text under the given mode."""
    if mode == "exact_normalized":
        return _norm_exact(expected) == _norm_exact(predicted)
    if mode == "token_overlap_85":
        return token_f1(expected, predicted) >= 0.85
    raise ValueError(f"Unsupported matching mode: {mode}")


def compute_prf(tp: int, fp: int, fn: int) -> dict[str, float]:
    """Compute Precision, Recall, and F1 with explicit zero-denominator handling."""
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        2.0 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
    }


def evaluate_predictions(
    predictions: list[dict[str, Any]],
    answer_key_rows: list[dict[str, str]],
    model_label: str,
    split_label: str,
    match_mode: str = "exact_normalized",
) -> dict[str, Any]:
    """Evaluate extracted clauses against answer_key_rows with 1-to-1 matching."""
    pred_by_id = {p["contract_id"]: p for p in predictions}
    contract_ids = sorted(pred_by_id.keys())
    expected_map: dict[tuple[str, str], list[str]] = {}
    for row in answer_key_rows:
        if row["file"] in pred_by_id:
            expected_map.setdefault((row["file"], row["clause_type"]), []).append(
                row["expected_text"]
            )

    category_rows: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    total_tp = total_fp = total_fn = 0

    for category in SIX_CATEGORIES:
        tp = fp = fn = 0
        for cid in contract_ids:
            exp_list = expected_map.get((cid, category), [])
            pred_list = [
                str(item.get("text", ""))
                for item in pred_by_id[cid]["extractions"].get(category, [])
            ]
            matched_pred: set[int] = set()
            for exp_text in exp_list:
                hit_idx = next(
                    (
                        i
                        for i, p_text in enumerate(pred_list)
                        if i not in matched_pred
                        and clauses_match(exp_text, p_text, match_mode)
                    ),
                    None,
                )
                if hit_idx is not None:
                    tp += 1
                    matched_pred.add(hit_idx)
                else:
                    fn += 1
                    errors.append(
                        {
                            "model": model_label,
                            "split": split_label,
                            "contract_id": cid,
                            "category": category,
                            "error_type": "FN",
                            "detail": f"Missed expected clause: {exp_text[:120]}",
                        }
                    )
            for i, p_text in enumerate(pred_list):
                if i not in matched_pred:
                    fp += 1
                    errors.append(
                        {
                            "model": model_label,
                            "split": split_label,
                            "contract_id": cid,
                            "category": category,
                            "error_type": "FP",
                            "detail": f"Unmatched prediction: {p_text[:120]}",
                        }
                    )

        scores = compute_prf(tp, fp, fn)
        total_tp += tp
        total_fp += fp
        total_fn += fn
        category_rows.append(
            {
                "model": model_label,
                "split": split_label,
                "match_mode": match_mode,
                "category": category,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "precision": scores["precision"],
                "recall": scores["recall"],
                "f1_score": scores["f1_score"],
                "num_contracts": len(contract_ids),
                "status": "MEASURED",
            }
        )

    overall_scores = compute_prf(total_tp, total_fp, total_fn)
    overall_row = {
        "model": model_label,
        "split": split_label,
        "match_mode": match_mode,
        "category": "OVERALL",
        "tp": total_tp,
        "fp": total_fp,
        "fn": total_fn,
        "precision": overall_scores["precision"],
        "recall": overall_scores["recall"],
        "f1_score": overall_scores["f1_score"],
        "num_contracts": len(contract_ids),
        "status": "MEASURED",
    }
    return {
        "overall": overall_row,
        "per_category": category_rows,
        "errors": errors,
    }
