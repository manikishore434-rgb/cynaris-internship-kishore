"""Week 6 evaluation runner: p52_clause_answer_key.csv accuracy + lawyer aggregator.

Reuses existing real llama3.2:3b outputs (outputs/week4_v2/ollama_robust/) and
baseline outputs (outputs/week4_v2/baseline/) without modifying Week 1-5 files.
Supports --r1 and --r2 to aggregate completed independent lawyer CSV ratings.
"""

import argparse
import csv
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "week4_raw"
ANSWER_KEY_CSV = RAW_DIR / "p52_clause_answer_key.csv"
OLLAMA_DIR = PROJECT_ROOT / "outputs" / "week4_v2" / "ollama_robust"
BASELINE_DIR = PROJECT_ROOT / "outputs" / "week4_v2" / "baseline"
EVAL_W6 = PROJECT_ROOT / "evaluation" / "week6"

SIX_CATEGORIES: tuple[str, ...] = (
    "obligations_provider",
    "obligations_client",
    "termination",
    "penalty",
    "renewal",
    "risk_flag",
)
HELD_OUT = "p52_contract_5.md"
RATING_COLS: tuple[str, ...] = (
    "factual_correctness",
    "summary_completeness",
    "clause_extraction_accuracy",
    "source_citation_correctness",
    "risk_identification_quality",
    "clarity_and_readability",
)


def _norm(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9%.()]+", " ", text.lower()).strip()
    return re.sub(r"\s+", " ", cleaned.rstrip(".")).strip()


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9%.]+", text.lower())


def _token_f1(expected: str, predicted: str) -> float:
    ec, pc = Counter(_tokens(expected)), Counter(_tokens(predicted))
    if not ec or not pc:
        return 0.0
    ov = sum(min(c, pc.get(k, 0)) for k, c in ec.items())
    if ov == 0:
        return 0.0
    p, r = ov / sum(pc.values()), ov / sum(ec.values())
    return 2.0 * p * r / (p + r)


def _prf(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    p = round(tp / (tp + fp), 4) if (tp + fp) else 0.0
    r = round(tp / (tp + fn), 4) if (tp + fn) else 0.0
    f = round(2 * tp / (2 * tp + fp + fn), 4) if (2 * tp + fp + fn) else 0.0
    return p, r, f


def _evaluate_split(
    preds: list[dict[str, Any]],
    ak_rows: list[dict[str, str]],
    model_name: str,
    split_label: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Compute exact-match, token-overlap, presence accuracy, citation accuracy, and audit rows."""
    pred_map = {p["contract_id"]: p for p in preds}
    em_tp = em_fp = em_fn = 0
    ov_tp = ov_fp = ov_fn = 0
    presence_correct = 0
    citation_correct = 0
    citation_total = 0
    ungrounded_rejected = 0
    audit_records: list[dict[str, Any]] = []

    for cid in sorted(pred_map.keys()):
        pred_obj = pred_map[cid]
        raw_text = (RAW_DIR / cid).read_text(encoding="utf-8")
        valid_headings = {
            m.group(1).strip().lower()
            for m in re.finditer(r"^##\s+(.+)$", raw_text, re.M)
        }
        ungrounded_rejected += int(
            pred_obj.get("json_stats", {}).get("rejected_ungrounded", 0)
        )

        for cat in SIX_CATEGORIES:
            exp_list = [
                r["expected_text"]
                for r in ak_rows
                if r["file"] == cid and r["clause_type"] == cat
            ]
            pred_items = pred_obj["extractions"].get(cat, [])
            pred_texts = [str(item.get("text", "")) for item in pred_items]

            if bool(exp_list) == bool(pred_items):
                presence_correct += 1

            for item in pred_items:
                citation_total += 1
                sec = str(item.get("source_section", "")).strip().lower()
                if sec in valid_headings:
                    citation_correct += 1

            # Exact normalized match (1-to-1)
            used_em: set[int] = set()
            for e in exp_list:
                hit = next(
                    (
                        i
                        for i, pt in enumerate(pred_texts)
                        if i not in used_em and _norm(e) == _norm(pt)
                    ),
                    None,
                )
                if hit is not None:
                    em_tp += 1
                    used_em.add(hit)
                else:
                    em_fn += 1
            em_fp += len(pred_texts) - len(used_em)

            # Token overlap >= 0.85 (1-to-1)
            used_ov: set[int] = set()
            for e in exp_list:
                hit = next(
                    (
                        i
                        for i, pt in enumerate(pred_texts)
                        if i not in used_ov and _token_f1(e, pt) >= 0.85
                    ),
                    None,
                )
                if hit is not None:
                    ov_tp += 1
                    used_ov.add(hit)
                else:
                    ov_fn += 1
            ov_fp += len(pred_texts) - len(used_ov)

            audit_records.append(
                {
                    "model": model_name,
                    "split": split_label,
                    "contract_id": cid,
                    "clause_type": cat,
                    "expected_text": exp_list[0] if exp_list else "",
                    "predicted_count": len(pred_items),
                    "first_prediction": pred_texts[0] if pred_texts else "",
                    "exact_match_hit": len(used_em) == len(exp_list),
                    "overlap_85_hit": len(used_ov) == len(exp_list),
                }
            )

    total_slots = len(pred_map) * len(SIX_CATEGORIES)
    em_p, em_r, em_f1 = _prf(em_tp, em_fp, em_fn)
    ov_p, ov_r, ov_f1 = _prf(ov_tp, ov_fp, ov_fn)
    summary = {
        "model": model_name,
        "split": split_label,
        "contracts": len(pred_map),
        "answer_key_rows": total_slots,
        "presence_accuracy": (
            round(presence_correct / total_slots, 4) if total_slots else 0.0
        ),
        "exact_match_recall_acc": round(em_tp / total_slots, 4) if total_slots else 0.0,
        "exact_tp": em_tp,
        "exact_fp": em_fp,
        "exact_fn": em_fn,
        "exact_precision": em_p,
        "exact_recall": em_r,
        "exact_f1": em_f1,
        "overlap85_tp": ov_tp,
        "overlap85_fp": ov_fp,
        "overlap85_fn": ov_fn,
        "overlap85_precision": ov_p,
        "overlap85_recall": ov_r,
        "overlap85_f1": ov_f1,
        "section_citation_accuracy": (
            round(citation_correct / citation_total, 4) if citation_total else 0.0
        ),
        "section_citation_counts": f"{citation_correct}/{citation_total}",
        "ungrounded_rejected": ungrounded_rejected,
    }
    return summary, audit_records


def aggregate_lawyer_ratings(r1_csv: Path, r2_csv: Path) -> dict[str, Any]:
    """Aggregate real completed independent lawyer CSV ratings (never fabricates)."""

    def _read_scores(path: Path) -> list[dict[str, Any]]:
        if not path.exists():
            return []
        out = []
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                vals = {}
                for col in RATING_COLS:
                    raw = (row.get(col) or "").strip()
                    if raw.isdigit() and 1 <= int(raw) <= 5:
                        vals[col] = int(raw)
                if len(vals) == len(RATING_COLS):
                    out.append(
                        {
                            "reviewer_id": (row.get("reviewer_id") or "").strip(),
                            "reviewer_role": (row.get("reviewer_role") or "").strip(),
                            "contract_id": (row.get("contract_id") or "").strip(),
                            "output_category": (
                                row.get("output_category") or ""
                            ).strip(),
                            "scores": vals,
                            "comments": (row.get("comments") or "").strip(),
                        }
                    )
        return out

    s1, s2 = _read_scores(r1_csv), _read_scores(r2_csv)
    if not s1 or not s2:
        return {
            "status": "PENDING_HUMAN_INPUT",
            "reviewer_1_rows": len(s1),
            "reviewer_2_rows": len(s2),
            "reviewer_1_mean": None,
            "reviewer_2_mean": None,
            "combined_mean": None,
            "meets_target_4_of_5": None,
        }

    def _mean_rows(rows: list[dict[str, Any]]) -> float:
        vals = [v for r in rows for v in r["scores"].values()]
        return round(sum(vals) / len(vals), 2)

    m1, m2 = _mean_rows(s1), _mean_rows(s2)
    combined = round((m1 + m2) / 2.0, 2)
    per_criterion = {
        col: round(sum(r["scores"][col] for r in s1 + s2) / len(s1 + s2), 2)
        for col in RATING_COLS
    }
    return {
        "status": "MEASURED",
        "reviewer_1_rows": len(s1),
        "reviewer_2_rows": len(s2),
        "reviewer_1_mean": m1,
        "reviewer_2_mean": m2,
        "combined_mean": combined,
        "per_criterion": per_criterion,
        "meets_target_4_of_5": combined >= 4.0,
    }


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Week 6 answer-key & lawyer evaluation runner."
    )
    parser.add_argument(
        "--r1", type=Path, default=EVAL_W6 / "LAWYER_EVALUATION_REVIEWER_1.csv"
    )
    parser.add_argument(
        "--r2", type=Path, default=EVAL_W6 / "LAWYER_EVALUATION_REVIEWER_2.csv"
    )
    args = parser.parse_args()

    EVAL_W6.mkdir(parents=True, exist_ok=True)
    with ANSWER_KEY_CSV.open(encoding="utf-8-sig", newline="") as handle:
        ak_rows = [
            {k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(handle)
        ]

    ollama_preds = [
        json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(OLLAMA_DIR.glob("p52_*.json"))
    ]
    base_preds = [
        json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(BASELINE_DIR.glob("p52_*.json"))
    ]

    summaries: list[dict[str, Any]] = []
    audits: list[dict[str, Any]] = []
    for model_name, preds in (
        ("baseline_hybrid_rules", base_preds),
        ("ollama_llama3.2:3b_robust", ollama_preds),
    ):
        for sp_label, sub in (
            ("development", [p for p in preds if p["contract_id"] != HELD_OUT]),
            ("held_out", [p for p in preds if p["contract_id"] == HELD_OUT]),
            ("all_5", preds),
        ):
            s, a = _evaluate_split(sub, ak_rows, model_name, sp_label)
            summaries.append(s)
            if sp_label == "all_5":
                audits.extend(a)

    lawyer_summary = aggregate_lawyer_ratings(args.r1, args.r2)

    _write_csv(EVAL_W6 / "metrics.csv", list(summaries[0].keys()), summaries)
    (EVAL_W6 / "predictions_audit.json").write_text(
        json.dumps(audits, indent=2), encoding="utf-8"
    )
    (EVAL_W6 / "metrics.json").write_text(
        json.dumps(
            {
                "generated_utc": datetime.now(timezone.utc).isoformat(),
                "answer_key": "p52_clause_answer_key.csv",
                "answer_key_rows": len(ak_rows),
                "held_out_contract": HELD_OUT,
                "model": "llama3.2:3b",
                "summaries": summaries,
                "lawyer_evaluation": lawyer_summary,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    lines = [
        "# Week 6 Evaluation Report — Clause Answer-Key Accuracy & Lawyer Review",
        "",
        "**Dataset:** `p52_clause_answer_key.csv` (`30` synthetic rows, `5` contracts × `6` categories)\\",
        "**Split:** Document-level (`development`: `p52_contract_1..4.md` | `held_out`: `p52_contract_5.md`)\\",
        "**Local LLM:** `llama3.2:3b` (Ollama `format='json'` robust outputs, `0` cloud APIs)",
        "",
        "## 1. Clause Answer-Key Accuracy Table (`evaluation/week6/metrics.csv`)",
        "| Model | Split | Docs | Rows | Presence Acc. | Exact Acc. | Exact P / R / F1 | Overlap85 P / R / F1 | Section Citation Acc. | Ungrounded Rej. |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- | ---: |",
    ]
    for s in summaries:
        lines.append(
            f"| `{s['model']}` | `{s['split']}` | {s['contracts']} | {s['answer_key_rows']} | "
            f"{s['presence_accuracy']} | {s['exact_match_recall_acc']} | "
            f"{s['exact_precision']} / {s['exact_recall']} / **{s['exact_f1']}** | "
            f"{s['overlap85_precision']} / {s['overlap85_recall']} / **{s['overlap85_f1']}** | "
            f"`{s['section_citation_counts']}` ({s['section_citation_accuracy']}) | {s['ungrounded_rejected']} |"
        )
    lines.extend(
        [
            "",
            "## 2. Two-Lawyer Independent Evaluation Status",
            f"- **Status:** **`{lawyer_summary['status']}`**",
            f"- **Combined mean (target `>= 4.0 / 5.0`):** `{lawyer_summary['combined_mean']}`",
            "- No lawyer names, ratings, or signatures were fabricated. See [`LAWYER_EVALUATION_RESULTS.md`](LAWYER_EVALUATION_RESULTS.md).",
            "",
            "## 3. Limitations",
            "- `p52_clause_answer_key.csv` contains synthetic verbatim target clauses (not free-form Q&A and not real Clarivex client contracts).",
            "- All 5 contracts share an identical 12-section Markdown template (`page_number: null`).",
            "- Official target (`>= 4.0 / 5.0` from 2 genuine independent lawyers) remains **`PENDING_HUMAN_INPUT`**.",
            "",
        ]
    )
    (EVAL_W6 / "evaluation_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(
        json.dumps(
            {"summaries": summaries, "lawyer_evaluation": lawyer_summary}, indent=2
        )
    )


if __name__ == "__main__":
    main()
