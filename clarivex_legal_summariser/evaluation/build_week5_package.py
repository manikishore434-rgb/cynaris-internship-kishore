"""Build WEEK_5_FINAL_SUBMISSION_REPORT.pdf and clarivex_week5_final_submission.zip."""

import json
import zipfile
from pathlib import Path
from typing import Any

from fpdf import FPDF

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVAL_W5 = PROJECT_ROOT / "evaluation" / "week5"
OUT_W5 = PROJECT_ROOT / "outputs" / "week5"
PDF_OUT = PROJECT_ROOT / "WEEK_5_FINAL_SUBMISSION_REPORT.pdf"
ZIP_OUT = PROJECT_ROOT / "clarivex_week5_final_submission.zip"

NAVY = (27, 54, 93)
SLATE = (74, 88, 108)
BODY = (22, 22, 22)
BG = (242, 246, 250)


def _safe(text: str) -> str:
    rep = {
        "\u2013": "-",
        "\u2014": "--",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u00d7": "x",
        "\u2265": ">=",
    }
    for k, v in rep.items():
        text = text.replace(k, v)
    return text.encode("latin-1", errors="replace").decode("latin-1")


class Week5PDF(FPDF):
    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*SLATE)
        self.cell(
            0,
            6,
            "Clarivex Legal Services  |  Week 5: Tested on 5 Sample Contracts",
            align="L",
        )
        self.ln(7)

    def footer(self) -> None:
        self.set_y(-13)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*SLATE)
        self.cell(0, 7, f"Page {self.page_no()} of {{nb}}", align="R")

    def h2(self, title: str) -> None:
        self.ln(3)
        self.set_font("Helvetica", "B", 11.5)
        self.set_text_color(*NAVY)
        self.cell(0, 7, _safe(title), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(195, 206, 218)
        self.line(15, self.get_y(), 195, self.get_y())
        self.ln(2.2)

    def p(self, text: str) -> None:
        self.set_font("Helvetica", "", 9.0)
        self.set_text_color(*BODY)
        self.multi_cell(0, 4.6, _safe(text))
        self.ln(1.6)

    def table(
        self, headers: list[str], rows: list[list[str]], widths: list[float]
    ) -> None:
        self.set_font("Helvetica", "B", 7.6)
        self.set_fill_color(*NAVY)
        self.set_text_color(255, 255, 255)
        for h, w in zip(headers, widths):
            self.cell(w, 5.8, _safe(h), border=1, fill=True)
        self.ln()
        self.set_font("Helvetica", "", 7.3)
        self.set_text_color(*BODY)
        for i, row in enumerate(rows):
            fill = i % 2 == 1
            if fill:
                self.set_fill_color(*BG)
            lines = max(
                len(self.multi_cell(w, 3.9, _safe(v), dry_run=True, output="LINES"))
                for v, w in zip(row, widths)
            )
            rh = max(4.8, lines * 3.9 + 0.9)
            if self.get_y() + rh > 278:
                self.add_page()
            y0, x0 = self.get_y(), 15
            for v, w in zip(row, widths):
                self.set_xy(x0, y0)
                if fill:
                    self.rect(x0, y0, w, rh, style="F")
                self.rect(x0, y0, w, rh, style="D")
                self.multi_cell(w, 3.9, _safe(v))
                x0 += w
            self.set_xy(15, y0 + rh)
        self.ln(2.2)


def build_pdf(metrics: dict[str, Any]) -> None:
    pdf = Week5PDF("P", "mm", "A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(True, margin=16)
    pdf.set_margins(15, 15, 15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(*NAVY)
    pdf.cell(
        0,
        10,
        "Clarivex Legal Services -- Week 5 Final Report",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*SLATE)
    pdf.cell(
        0,
        6.5,
        "Tested on 5 Sample Contracts  |  Offline Local Ollama (llama3.2:3b)",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_draw_color(*NAVY)
    pdf.set_line_width(0.7)
    pdf.line(15, pdf.get_y() + 1, 195, pdf.get_y() + 1)
    pdf.ln(5)

    agg = metrics["aggregate"]
    pdf.table(
        ["Field", "Details"],
        [
            ["Milestone", "Week 5 -- Tested on 5 sample contracts"],
            [
                "Local LLM",
                "Ollama 0.40.25 | llama3.2:3b (http://127.0.0.1:11434, 0 cloud APIs)",
            ],
            [
                "Required Input",
                "p52_contract_5.md executed live via existing Week 3 pipeline",
            ],
            [
                "Completeness",
                f"{agg['six_section_completeness']} sections | {agg['output_files_present']} files",
            ],
            [
                "Ollama Calls",
                f"{agg['ollama_http_success']} HTTP 200 | Truncated: {agg['truncated_calls']}",
            ],
            ["Branch", "feat/cynaris-clarivex-w3-ollama-kishore"],
        ],
        [40, 140],
    )

    pdf.h2("1. Five Distinct Contracts Tested (Document-Level Split)")
    pdf.table(
        [
            "ID",
            "File",
            "Type",
            "Split",
            "Pg/Ch",
            "HTTP",
            "Trunc",
            "Time(s)",
            "KF Recall",
        ],
        [
            [
                r["contract_id"],
                r["filename"],
                r["document_type"],
                r["split"],
                f"{r['pages']}/{r['chunks']}",
                r["http_calls"],
                str(r["truncated_calls"]),
                str(r["active_seconds"]),
                r["key_fact_recall"],
            ]
            for r in metrics["contracts"]
        ],
        [18, 42, 28, 26, 12, 13, 10, 15, 16],
    )

    pdf.h2("2. Complete Metric Table (evaluation/week5/metrics.csv)")
    pdf.table(
        ["Category", "Metric", "Denominator", "Value", "Status"],
        [
            [
                r["category"],
                r["metric_name"],
                r["count_or_denominator"],
                r["measured_value"],
                r["status"],
            ]
            for r in metrics["rows"]
        ],
        [29, 49, 34, 34, 34],
    )

    pdf.h2("3. Results, Limitations & Honesty Notice")
    pdf.p(
        "All five distinct sample contracts were processed offline via local llama3.2:3b, "
        "generating 30/30 six-category summaries (Executive Summary, Party-wise Obligations, "
        "Termination Clauses, Penalty Clauses, Renewal Terms, Flagged Risk Clauses) with zero "
        "cloud API calls. Contract 05 (p52_contract_5.md) was executed fresh in Week 5 through "
        "the existing Week 3 pipeline; contracts 01-04 reuse verified unchanged real llama3.2:3b runs."
    )
    pdf.p(
        "Limitations: (1) Only contract_01 (CC BY 4.0) is a public attorney-drafted template; "
        "contract_02 is an anonymized fixture; contracts 03-05 are synthetic. Five real Clarivex "
        "client contracts (50-100p) remain pending. (2) ROUGE (no human-written reference prose) "
        "and two-lawyer ratings (>=4.0/5.0 target) remain honestly NOT_EVALUATED / PENDING_HUMAN_INPUT. "
        "(3) Known 3B CPU limits remain documented (contract_01 Penalty FP, contract_02 [Page 7.x] & "
        "truncation, contract_03 Risk #8/#10 contradictions, contract_04 off-by-one page)."
    )
    pdf.output(str(PDF_OUT))


def build_zip() -> None:
    include_files = [
        "README_WEEK5.md",
        "WEEK_5_FINAL_SUBMISSION_REPORT.pdf",
        "notebooks/week5_five_contract_evaluation.ipynb",
        "evaluation/run_week5.py",
        "evaluation/build_week5_notebook.py",
        "evaluation/build_week5_package.py",
        "tests/test_week5_outputs.py",
    ]
    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in include_files:
            zf.write(PROJECT_ROOT / rel, arcname=rel)
        for folder in (EVAL_W5, OUT_W5):
            for item in sorted(folder.rglob("*")):
                if item.is_file() and "__pycache__" not in item.parts:
                    zf.write(item, arcname=item.relative_to(PROJECT_ROOT).as_posix())


def main() -> None:
    metrics = json.loads((EVAL_W5 / "metrics.json").read_text(encoding="utf-8"))
    build_pdf(metrics)
    build_zip()
    with zipfile.ZipFile(ZIP_OUT, "r") as zf:
        assert zf.testzip() is None
        names = zf.namelist()
    assert not any("data/" in n for n in names)
    assert PDF_OUT.stat().st_size < 10 * 1024 * 1024
    assert ZIP_OUT.stat().st_size < 10 * 1024 * 1024
    print(f"PDF: {PDF_OUT.name} ({PDF_OUT.stat().st_size/1024:.1f} KB)")
    print(
        f"ZIP: {ZIP_OUT.name} ({ZIP_OUT.stat().st_size/1024:.1f} KB, {len(names)} entries, testzip=None)"
    )


if __name__ == "__main__":
    main()
