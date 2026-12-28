"""End-to-end reproducible runner for Clarivex Week 4 six-category extraction."""

import csv
import hashlib
import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from modules.ollama_client import OllamaClient, OllamaError
from modules.week4_evaluation import evaluate_predictions
from modules.week4_extraction import (
    DEFAULT_RAW_DIR,
    HELD_OUT_CONTRACT,
    SIX_CATEGORIES,
    extract_baseline_contract,
    extract_ollama_contract,
    load_and_validate_answer_key,
    load_contracts,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

OUT_BASE = PROJECT_ROOT / "outputs" / "week4"
EVAL_DIR = PROJECT_ROOT / "evaluation" / "week4"
OLLAMA_MODEL = "llama3.2:3b"


def _sha256_short(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _write_dataset_inspection(
    contracts: list[Any],
    ak_rows: list[dict[str, str]],
    ak_report: dict[str, Any],
) -> None:
    cat_counts = {
        cat: sum(1 for r in ak_rows if r["clause_type"] == cat)
        for cat in SIX_CATEGORIES
    }
    lines = [
        "# Week 4 Dataset Inspection — Clarivex Synthetic Contracts",
        "",
        "> **Synthetic Data Notice:** All five contracts and the answer key are **synthetic** "
        "(seeded fictional generator per `p52_data_dictionary.md`). Names, entities, and "
        "figures are fictional and do **not** represent real Clarivex client contracts.",
        "",
        "## 1. Contract Inventory (`data/week4_raw/`)",
        "| Contract ID | Title | Split | Sections | Chars | Encoding | SHA-256 (16) |",
        "| --- | --- | --- | ---: | ---: | --- | --- |",
    ]
    for c in contracts:
        sha = _sha256_short(DEFAULT_RAW_DIR / c.contract_id)
        lines.append(
            f"| `{c.contract_id}` | {c.title} | `{c.split}` | {len(c.sections)} | "
            f"{len(c.raw_text):,} | `{c.encoding}` | `{sha}` |"
        )
    lines.extend(
        [
            "",
            "## 2. Answer-Key Validation (`p52_clause_answer_key.csv`)",
            f"- **Total rows:** `{ak_report['row_count']}` (`5` contracts × `6` categories)",
            f"- **Columns:** `{', '.join(ak_report['columns'])}`",
            f"- **Null / blank rows:** `{ak_report['null_or_blank_rows']}`",
            f"- **Duplicate rows:** `{ak_report['duplicate_rows']}`",
            f"- **Unknown files / categories:** `{ak_report['unknown_files']}` / `{ak_report['unknown_categories']}`",
            f"- **Schema valid:** `{ak_report['is_valid']}`",
            "",
            "| Category | Label Count |",
            "| --- | ---: |",
        ]
    )
    for cat, cnt in cat_counts.items():
        lines.append(f"| `{cat}` | {cnt} |")
    lines.extend(
        [
            "",
            "## 3. Excluded Unrelated Datasets",
            "- `aiml_user_churn.csv` (`50 × 11` SaaS customer churn metrics) — **EXCLUDED** (no legal text).",
            "- `aiml_support_tickets.csv` (`30 × 10` support ticket metadata) — **EXCLUDED** (no legal text).",
            "- `aiml_tech_tests.json` (`20` candidate assessment records) — **EXCLUDED** (no legal text).",
            "",
            "## 4. Template Similarity Limitation",
            "All five synthetic contracts share an identical 12-section Markdown structure "
            "(Sections 2, 4, 6, 8, 10, 12 contain the target clauses; odd sections are boilerplate "
            "General provisions). Scores on this dataset verify pipeline correctness, **not** "
            "generalisation to real 50–100 page Clarivex legal contracts.",
            "",
        ]
    )
    (EVAL_DIR / "dataset_inspection.md").write_text("\n".join(lines), encoding="utf-8")


def _write_metrics_and_reports(
    metric_rows: list[dict[str, Any]],
    all_errors: list[dict[str, str]],
    ollama_status: str,
    ollama_note: str,
    contracts: list[Any],
    baseline_preds: list[dict[str, Any]],
    ollama_preds: list[dict[str, Any]],
) -> None:
    cols = [
        "model",
        "split",
        "match_mode",
        "category",
        "tp",
        "fp",
        "fn",
        "precision",
        "recall",
        "f1_score",
        "num_contracts",
        "status",
    ]
    _write_csv(EVAL_DIR / "extraction_metrics.csv", cols, metric_rows)
    (EVAL_DIR / "extraction_metrics.json").write_text(
        json.dumps(
            {
                "generated_utc": datetime.now(timezone.utc).isoformat(),
                "held_out_contract": HELD_OUT_CONTRACT,
                "ollama_status": ollama_status,
                "ollama_note": ollama_note,
                "rows": metric_rows,
                "errors": all_errors,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    # Render evaluation_report.md
    overall_rows = [r for r in metric_rows if r["category"] == "OVERALL"]
    lines = [
        "# Week 4 Evaluation Report — Six-Category Clause Extraction",
        "",
        f"- **Held-out contract (selected prior to tuning):** `{HELD_OUT_CONTRACT}`",
        "- **Development contracts (4):** `p52_contract_1.md` – `p52_contract_4.md`",
        f"- **Ollama live status:** `{ollama_status}` ({ollama_note})",
        "- **Note:** All five documents are **synthetic**; statistical generalisation is limited.",
        "",
        "## 1. Overall & Held-Out Comparison Table",
        "| Model | Split | Match Mode | TP | FP | FN | Precision | Recall | F1 | Contracts | Status |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for r in overall_rows:
        lines.append(
            f"| `{r['model']}` | `{r['split']}` | `{r['match_mode']}` | {r['tp']} | "
            f"{r['fp']} | {r['fn']} | {r['precision']} | {r['recall']} | {r['f1_score']} | "
            f"{r['num_contracts']} | `{r['status']}` |"
        )
    lines.extend(
        [
            "",
            "## 2. Per-Category Held-Out Results (`exact_normalized`)",
            "| Model | Category | TP | FP | FN | Precision | Recall | F1 | Status |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        ]
    )
    for r in metric_rows:
        if (
            r["split"] == "held_out"
            and r["match_mode"] == "exact_normalized"
            and r["category"] != "OVERALL"
        ):
            lines.append(
                f"| `{r['model']}` | `{r['category']}` | {r['tp']} | {r['fp']} | {r['fn']} | "
                f"{r['precision']} | {r['recall']} | {r['f1_score']} | `{r['status']}` |"
            )
    (EVAL_DIR / "evaluation_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    # Render error_analysis.md
    err_lines = [
        "# Week 4 Error Analysis",
        "",
        f"Total logged mismatch events across evaluated runs: **`{len(all_errors)}`**.",
        "",
    ]
    if not all_errors:
        err_lines.append(
            "No FP/FN mismatches occurred on the synthetic 5-contract set under the evaluated "
            "matching modes. Remember: all 5 contracts share an identical seeded 12-section template; "
            "unseen real-world legal contracts are expected to exhibit substantially higher error rates."
        )
    else:
        err_lines.extend(
            [
                "| Model | Split | Contract | Category | Type | Detail |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for e in all_errors[:60]:
            err_lines.append(
                f"| `{e['model']}` | `{e['split']}` | `{e['contract_id']}` | `{e['category']}` | "
                f"`{e['error_type']}` | {e['detail']} |"
            )
    (EVAL_DIR / "error_analysis.md").write_text(
        "\n".join(err_lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_BASE / "baseline").mkdir(parents=True, exist_ok=True)
    (OUT_BASE / "ollama").mkdir(parents=True, exist_ok=True)

    run_start = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()

    contracts = load_contracts(DEFAULT_RAW_DIR)
    ak_rows, ak_report = load_and_validate_answer_key(
        DEFAULT_RAW_DIR / "p52_clause_answer_key.csv",
        {c.contract_id for c in contracts},
    )
    if not ak_report["is_valid"]:
        raise ValueError(f"Answer key validation failed: {ak_report}")

    _write_dataset_inspection(contracts, ak_rows, ak_report)

    manifest_rows = [
        {
            "contract_id": c.contract_id,
            "title": c.title,
            "split": c.split,
            "sections": len(c.sections),
            "chars": len(c.raw_text),
            "expected_clause_count": sum(
                1 for r in ak_rows if r["file"] == c.contract_id
            ),
            "sha256_16": _sha256_short(DEFAULT_RAW_DIR / c.contract_id),
        }
        for c in contracts
    ]
    _write_csv(
        EVAL_DIR / "split_manifest.csv",
        list(manifest_rows[0].keys()),
        manifest_rows,
    )

    # 1. Baseline extraction across all 5 contracts.
    baseline_preds: list[dict[str, Any]] = []
    for contract in contracts:
        res = extract_baseline_contract(contract)
        baseline_preds.append(res)
        (OUT_BASE / "baseline" / f"{Path(contract.contract_id).stem}.json").write_text(
            json.dumps(res, indent=2), encoding="utf-8"
        )
    logger.info("Baseline extraction complete for %d contracts.", len(baseline_preds))

    # 2. Local Ollama extraction (strictly offline, localhost-only).
    client = OllamaClient(timeout_seconds=180)
    ollama_preds: list[dict[str, Any]] = []
    ollama_status = "NOT_EVALUATED"
    ollama_note = "Ollama unreachable"
    if client.is_available() and OLLAMA_MODEL in client.list_models():
        logger.info(
            "Running live local Ollama (%s) on %d contracts...",
            OLLAMA_MODEL,
            len(contracts),
        )
        any_error = False
        for contract in contracts:
            res = extract_ollama_contract(
                contract, client=client, model=OLLAMA_MODEL, num_predict=256
            )
            ollama_preds.append(res)
            (
                OUT_BASE / "ollama" / f"{Path(contract.contract_id).stem}.json"
            ).write_text(json.dumps(res, indent=2), encoding="utf-8")
            if any(
                st in {"error", "ollama_error"}
                for st in res["extraction_status"].values()
            ):
                any_error = True
            logger.info(
                "  Ollama %s (%s): elapsed=%.2fs | status=%s | ungrounded_rejected=%d",
                contract.contract_id,
                contract.split,
                res["elapsed_seconds"],
                res["extraction_status"],
                res["rejected_ungrounded"],
            )
        ollama_status = "MEASURED_WITH_ERRORS" if any_error else "MEASURED"
        ollama_note = (
            f"Live local {OLLAMA_MODEL} (localhost HTTP 127.0.0.1:11434, 0 cloud calls)"
        )
    else:
        logger.warning(
            "Local Ollama or model '%s' unavailable; marking NOT_EVALUATED.",
            OLLAMA_MODEL,
        )

    # 3. Document-level evaluation across development, held_out, and all_5.
    metric_rows: list[dict[str, Any]] = []
    all_errors: list[dict[str, str]] = []

    def _collect(preds: list[dict[str, Any]], label: str) -> None:
        splits = {
            "development": [p for p in preds if p["split"] == "development"],
            "held_out": [p for p in preds if p["split"] == "held_out"],
            "all_5": preds,
        }
        for sp_name, sp_preds in splits.items():
            for mode in ("exact_normalized", "token_overlap_85"):
                ev = evaluate_predictions(sp_preds, ak_rows, label, sp_name, mode)
                metric_rows.extend(ev["per_category"])
                metric_rows.append(ev["overall"])
                if mode == "exact_normalized" and sp_name == "all_5":
                    all_errors.extend(ev["errors"])

    _collect(baseline_preds, "baseline_hybrid_rules")
    if ollama_preds:
        _collect(ollama_preds, f"ollama_{OLLAMA_MODEL}")
    else:
        for sp_name, n_docs in (("development", 4), ("held_out", 1), ("all_5", 5)):
            metric_rows.append(
                {
                    "model": f"ollama_{OLLAMA_MODEL}",
                    "split": sp_name,
                    "match_mode": "exact_normalized",
                    "category": "OVERALL",
                    "tp": "NOT_EVALUATED",
                    "fp": "NOT_EVALUATED",
                    "fn": "NOT_EVALUATED",
                    "precision": "NOT_EVALUATED",
                    "recall": "NOT_EVALUATED",
                    "f1_score": "NOT_EVALUATED",
                    "num_contracts": n_docs,
                    "status": "NOT_EVALUATED",
                }
            )

    _write_metrics_and_reports(
        metric_rows,
        all_errors,
        ollama_status,
        ollama_note,
        contracts,
        baseline_preds,
        ollama_preds,
    )

    run_manifest = {
        "run_started_utc": run_start,
        "elapsed_total_seconds": round(time.perf_counter() - t0, 2),
        "held_out_contract": HELD_OUT_CONTRACT,
        "baseline_contracts": len(baseline_preds),
        "ollama_contracts": len(ollama_preds),
        "ollama_model": OLLAMA_MODEL,
        "ollama_status": ollama_status,
        "ollama_note": ollama_note,
        "answer_key_valid": ak_report["is_valid"],
        "answer_key_rows": ak_report["row_count"],
    }
    (EVAL_DIR / "run_manifest.json").write_text(
        json.dumps(run_manifest, indent=2), encoding="utf-8"
    )
    print(json.dumps(run_manifest, indent=2))


if __name__ == "__main__":
    main()
