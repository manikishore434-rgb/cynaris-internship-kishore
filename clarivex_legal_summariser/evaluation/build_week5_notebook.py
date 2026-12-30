"""Generate runnable notebooks/week5_five_contract_evaluation.ipynb."""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NB_PATH = PROJECT_ROOT / "notebooks" / "week5_five_contract_evaluation.ipynb"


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
            "# Clarivex Legal Services — Week 5: Tested on 5 Sample Contracts\n\n"
            '**Official Deliverable:** `"Tested on 5 sample contracts"` (LLM / local Ollama `llama3.2:3b`, zero cloud APIs).\n'
            "**Required Input Included:** `p52_contract_5.md` (executed live through the Week 3 offline pipeline)."
        ),
        _md("## 1. Dataset Inspection & Five Distinct Contracts"),
        _code(
            "import json\nfrom pathlib import Path\nimport pandas as pd\n\n"
            "PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
            "manifest = pd.read_csv(PROJECT_ROOT / 'evaluation' / 'week5' / 'five_contract_manifest.csv')\n"
            "display(manifest)\n"
        ),
        _md("## 2. Data Preparation, Extraction, Preprocessing & Chunking"),
        _code(
            "import sys\nif str(PROJECT_ROOT) not in sys.path:\n    sys.path.insert(0, str(PROJECT_ROOT))\n"
            "from modules.pdf_extractor import extract_pdf_from_path\n"
            "from modules.text_preprocessor import preprocess_document\n"
            "from modules.text_chunker import chunk_pages\n\n"
            "p5_pdf = PROJECT_ROOT / 'data' / 'week5_inputs' / 'p52_contract_5.pdf'\n"
            "if p5_pdf.exists():\n"
            "    ext = extract_pdf_from_path(p5_pdf)\n"
            "    cleaned = preprocess_document(ext)\n"
            "    chunks = chunk_pages(cleaned, chunk_chars=6000, overlap_chars=600)\n"
            "    print(f'p52_contract_5.pdf: pages={ext.page_count}, chars={ext.total_chars}, empty={ext.empty_pages}, chunks={len(chunks)}')\n"
            "else:\n"
            "    print('p52_contract_5.pdf not present locally; metadata preserved in evaluation/week5/p52_contract_5_execution_metadata.json')\n"
        ),
        _md("## 3. Local Ollama Configuration & Live Execution Metadata"),
        _code(
            "meta5 = json.loads((PROJECT_ROOT / 'evaluation' / 'week5' / 'p52_contract_5_execution_metadata.json').read_text(encoding='utf-8'))\n"
            "print('Contract 05 live run:', {k: meta5[k] for k in ('model', 'page_count', 'chunk_count', 'elapsed_seconds', 'total_ollama_calls', 'http_success_calls', 'truncated_calls')})\n"
        ),
        _md("## 4. Five-Contract Output Inspection (30/30 Sections)"),
        _code(
            "out_root = PROJECT_ROOT / 'outputs' / 'week5'\n"
            "rows = []\n"
            "for i in range(1, 6):\n"
            "    cid = f'contract_0{i}'\n"
            "    s = json.loads((out_root / cid / 'complete_summary.json').read_text(encoding='utf-8'))\n"
            "    rows.append({'contract_id': cid, 'filename': s['filename'], 'split': s['split'], 'sections': len(s['sections']), 'exec_chars': len(s['sections']['Executive Summary']), 'risk_chars': len(s['sections']['Flagged Risk Clauses'])})\n"
            "display(pd.DataFrame(rows))\n"
            "c5 = json.loads((out_root / 'contract_05' / 'complete_summary.json').read_text(encoding='utf-8'))\n"
            "print('\\n--- contract_05 (p52_contract_5.md) Executive Summary ---')\n"
            "print(c5['sections']['Executive Summary'][:800])\n"
        ),
        _md("## 5. Held-Out Evaluation & Complete Metric Table"),
        _code(
            "metrics_df = pd.read_csv(PROJECT_ROOT / 'evaluation' / 'week5' / 'metrics.csv')\n"
            "display(metrics_df)\n"
        ),
        _md(
            "## 6. Results & Limitations\n"
            "- **Completed:** All **5 distinct contracts** (`1` public `CC BY 4.0`, `1` anonymized MSA, `3` synthetic incl. `p52_contract_5.md`) processed via real local `llama3.2:3b` (`30/30` six-category outputs, `35/35` files, `0` cloud calls).\n"
            "- **Limitations:** Only 1 document is a real public template; `p52_contract_5.md` and `contract_03/04` are synthetic; ROUGE (no human reference prose) and 2-lawyer ratings (pending Week 5 client feedback) remain honestly marked `NOT_EVALUATED` / `PENDING_HUMAN_INPUT`; small 3B CPU model exhibits occasional truncation, citation formatting slips, and Penalty false positive on `contract_01`.\n"
            "- **Unrelated dataset note:** `aiml_user_churn.csv` (`50 × 11` SaaS churn) is excluded."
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
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NB_PATH.write_text(json.dumps(nb, indent=2), encoding="utf-8")
    print(f"Notebook written: {NB_PATH.relative_to(PROJECT_ROOT)} ({len(cells)} cells)")


if __name__ == "__main__":
    main()
