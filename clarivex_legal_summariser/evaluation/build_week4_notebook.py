"""Generate runnable notebooks/week4_clause_extraction.ipynb (executed afterwards)."""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NB_PATH = PROJECT_ROOT / "notebooks" / "week4_clause_extraction.ipynb"


def _md(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.splitlines(keepends=True),
    }


def _code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True),
    }


def main() -> None:
    cells = [
        _md(
            "# Clarivex Legal Services — Week 4: Extraction of All 6 Clause Types\n\n"
            "**Objective:** Extend the existing offline Week 3 Clarivex project to extract and "
            "evaluate all six required legal clause types across five synthetic contracts "
            "(`p52_contract_1.md`–`p52_contract_5.md`) comparing a transparent Python hybrid "
            "baseline against local **Ollama (`llama3.2:3b`)**.\n\n"
            "> **Note:** All supplied `p52_*` contracts are **synthetic** (seeded fictional data). "
            "Unrelated internship datasets (`aiml_user_churn.csv`, `aiml_support_tickets.csv`, "
            "`aiml_tech_tests.json`) are intentionally excluded."
        ),
        _md("## 1. Setup & Imports"),
        _code(
            "import json\n"
            "import sys\n"
            "from pathlib import Path\n"
            "import pandas as pd\n\n"
            "PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
            "if str(PROJECT_ROOT) not in sys.path:\n"
            "    sys.path.insert(0, str(PROJECT_ROOT))\n\n"
            "from modules.week4_extraction import (\n"
            "    DEFAULT_RAW_DIR,\n"
            "    HELD_OUT_CONTRACT,\n"
            "    SIX_CATEGORIES,\n"
            "    extract_baseline_contract,\n"
            "    load_and_validate_answer_key,\n"
            "    load_contracts,\n"
            ")\n"
            "from modules.week4_evaluation import evaluate_predictions\n"
            "print('Project root:', PROJECT_ROOT.name)\n"
            "print('Six categories:', SIX_CATEGORIES)\n"
        ),
        _md("## 2. Dataset Overview & Data Loading"),
        _code(
            "contracts = load_contracts(DEFAULT_RAW_DIR)\n"
            "answer_key, ak_report = load_and_validate_answer_key(\n"
            "    DEFAULT_RAW_DIR / 'p52_clause_answer_key.csv',\n"
            "    {c.contract_id for c in contracts},\n"
            ")\n"
            "print('Loaded contracts:', len(contracts))\n"
            "print('Answer-key report:', json.dumps(ak_report, indent=2))\n"
            "pd.DataFrame([\n"
            "    {'contract_id': c.contract_id, 'title': c.title, 'split': c.split, "
            "'sections': len(c.sections), 'chars': len(c.raw_text)}\n"
            "    for c in contracts\n"
            "])\n"
        ),
        _md("## 3. Data Preparation & Label Inspection"),
        _code(
            "ak_df = pd.DataFrame(answer_key)\n"
            "print('Labels per category:')\n"
            "display(ak_df['clause_type'].value_counts().rename_axis('category').reset_index(name='count'))\n"
            "print('\\nSample sections from p52_contract_1.md:')\n"
            "for sec in contracts[0].sections[:6]:\n"
            "    print(f'  - {sec.source_reference}: {sec.body_text[:90]}...')\n"
        ),
        _md(
            "## 4. Document-Level Split\n"
            "`p52_contract_1.md`–`p52_contract_4.md` are used for development/validation; "
            "`p52_contract_5.md` is reserved as the strictly held-out evaluation contract."
        ),
        _code(
            "split_manifest = pd.read_csv(PROJECT_ROOT / 'evaluation' / 'week4' / 'split_manifest.csv')\n"
            "display(split_manifest)\n"
        ),
        _md("## 5. Python Hybrid Baseline Extraction"),
        _code(
            "baseline_preds = [extract_baseline_contract(c) for c in contracts]\n"
            "held_out_baseline = next(p for p in baseline_preds if p['contract_id'] == HELD_OUT_CONTRACT)\n"
            "print(f'Held-out ({HELD_OUT_CONTRACT}) extraction status:', held_out_baseline['extraction_status'])\n"
            "print('Sample risk_flag entry:')\n"
            "print(json.dumps(held_out_baseline['extractions']['risk_flag'][0], indent=2))\n"
        ),
        _md(
            "## 6. Local Ollama Extraction Results (`llama3.2:3b`)\n"
            "Real offline Ollama JSON extractions saved by `evaluation/run_week4.py` are loaded "
            "directly below (no mock outputs are substituted)."
        ),
        _code(
            "run_manifest = json.loads((PROJECT_ROOT / 'evaluation' / 'week4' / 'run_manifest.json').read_text(encoding='utf-8'))\n"
            "print('Run manifest:', json.dumps(run_manifest, indent=2))\n"
            "ollama_dir = PROJECT_ROOT / 'outputs' / 'week4' / 'ollama'\n"
            "ollama_files = sorted(ollama_dir.glob('*.json'))\n"
            "if ollama_files:\n"
            "    sample = json.loads(ollama_files[-1].read_text(encoding='utf-8'))\n"
            "    print('\\nOllama held-out status:', sample['contract_id'], sample['extraction_status'])\n"
            "    print('Rejected ungrounded passages:', sample.get('rejected_ungrounded'))\n"
            "else:\n"
            "    print('Ollama outputs not found on disk — marked NOT_EVALUATED.')\n"
        ),
        _md("## 7. Held-Out Evaluation & Comparative Metrics Table"),
        _code(
            "metrics_df = pd.read_csv(PROJECT_ROOT / 'evaluation' / 'week4' / 'extraction_metrics.csv')\n"
            "print('Overall & Held-Out Comparison (exact_normalized and token_overlap_85):')\n"
            "display(metrics_df[metrics_df['category'] == 'OVERALL'])\n"
            "print('\\nPer-Category Held-Out (exact_normalized):')\n"
            "display(metrics_df[(metrics_df['split'] == 'held_out') & (metrics_df['match_mode'] == 'exact_normalized') & (metrics_df['category'] != 'OVERALL')])\n"
        ),
        _md("## 8. Error Analysis"),
        _code(
            "err_md = (PROJECT_ROOT / 'evaluation' / 'week4' / 'error_analysis.md').read_text(encoding='utf-8')\n"
            "print(err_md[:2500])\n"
        ),
        _md(
            "## 9. Limitations & Conclusion\n"
            "- **Synthetic template limitation:** All 5 supplied contracts share an identical 12-section seeded Markdown structure. High scores verify pipeline mechanics and zero-error baseline/schema wiring, **not** production readiness on real 50–100 page Clarivex legal contracts.\n"
            "- **No page numbers for Markdown inputs:** `page_number` is kept `None` instead of fabricating page numbers.\n"
            "- **Next steps:** Evaluate on real anonymized Clarivex PDFs (Week 5) with independent lawyer ratings (`>= 4.0 / 5.0`).\n"
            "- **Conclusion:** All six clause types (`obligations_provider`, `obligations_client`, `termination`, `penalty`, `renewal`, `risk_flag`) are implemented, source-grounded, unit-tested, and evaluated offline with zero cloud API calls."
        ),
    ]

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.11",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    NB_PATH.write_text(json.dumps(nb, indent=2), encoding="utf-8")
    print(f"Notebook written: {NB_PATH.relative_to(PROJECT_ROOT)} ({len(cells)} cells)")


if __name__ == "__main__":
    main()
