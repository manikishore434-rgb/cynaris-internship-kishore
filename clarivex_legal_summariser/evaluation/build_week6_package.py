"""Build WEEK_6_FINAL_SUBMISSION_REPORT.pdf and clarivex_week6_final_submission.zip."""

import json
import zipfile
from pathlib import Path
from typing import Any

from fpdf import FPDF

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVAL_W6 = PROJECT_ROOT / "evaluation" / "week6"
PDF_OUT = PROJECT_ROOT / "WEEK_6_FINAL_SUBMISSION_REPORT.pdf"
ZIP_OUT = PROJECT_ROOT / "clarivex_week6_final_submission.zip"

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


class Week6PDF(FPDF):
    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*SLATE)
        self.cell(
            0,
            6,
            "Clarivex Legal Services  |  Week 6: Answer-Key Accuracy, Two-Lawyer Workflow & CLI/UI",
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
        self.set_font("Helvetica", "B", 7.4)
        self.set_fill_color(*NAVY)
        self.set_text_color(255, 255, 255)
        for h, w in zip(headers, widths):
            self.cell(w, 5.8, _safe(h), border=1, fill=True)
        self.ln()
        self.set_font("Helvetica", "", 7.2)
        self.set_text_color(*BODY)
        for i, row in enumerate(rows):
            fill = i % 2 == 1
            if fill:
                self.set_fill_color(*BG)
            lines = max(
                len(self.multi_cell(w, 3.8, _safe(v), dry_run=True, output="LINES"))
                for v, w in zip(row, widths)
            )
            rh = max(4.8, lines * 3.8 + 0.9)
            if self.get_y() + rh > 278:
                self.add_page()
            y0, x0 = self.get_y(), 15
            for v, w in zip(row, widths):
                self.set_xy(x0, y0)
                if fill:
                    self.rect(x0, y0, w, rh, style="F")
                self.rect(x0, y0, w, rh, style="D")
                self.multi_cell(w, 3.8, _safe(v))
                x0 += w
            self.set_xy(15, y0 + rh)
        self.ln(2.2)


def build_pdf(metrics: dict[str, Any]) -> None:
    pdf = Week6PDF("P", "mm", "A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(True, margin=16)
    pdf.set_margins(15, 15, 15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(*NAVY)
    pdf.cell(
        0,
        10,
        "Clarivex Legal Services -- Week 6 Final Report",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(*SLATE)
    pdf.cell(
        0,
        6.5,
        "Two-Lawyer Evaluation Workflow (>=4/5 Target) + Verified CLI & Streamlit UI",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_draw_color(*NAVY)
    pdf.set_line_width(0.7)
    pdf.line(15, pdf.get_y() + 1, 195, pdf.get_y() + 1)
    pdf.ln(5)

    pdf.table(
        ["Field", "Details"],
        [
            [
                "Milestone",
                "Week 6 -- Accuracy rated by 2 lawyers (target: 4/5) + CLI or simple UI",
            ],
            [
                "Dataset",
                "p52_clause_answer_key.csv (30 synthetic rows, 5 contracts x 6 categories)",
            ],
            [
                "Local LLM",
                "Ollama 0.40.25 | llama3.2:3b (http://127.0.0.1:11434, 0 cloud APIs)",
            ],
            ["CLI / UI", "Existing main.py (CLI) and app.py (Streamlit) verified live"],
            [
                "Lawyer Evaluation",
                f"{metrics['lawyer_evaluation']['status']} (0/2 lawyers; zero fabricated scores)",
            ],
            ["Branch", "feat/cynaris-clarivex-w3-ollama-kishore"],
        ],
        [40, 140],
    )

    pdf.h2("1. Clause Answer-Key Accuracy Table (evaluation/week6/metrics.csv)")
    pdf.table(
        [
            "Model",
            "Split",
            "Docs",
            "Pres.Acc",
            "ExactAcc",
            "Exact P/R/F1",
            "Ov85 P/R/F1",
            "Sec.Cit.",
        ],
        [
            [
                s["model"],
                s["split"],
                str(s["contracts"]),
                str(s["presence_accuracy"]),
                str(s["exact_match_recall_acc"]),
                f"{s['exact_precision']}/{s['exact_recall']}/{s['exact_f1']}",
                f"{s['overlap85_precision']}/{s['overlap85_recall']}/{s['overlap85_f1']}",
                s["section_citation_counts"],
            ]
            for s in metrics["summaries"]
        ],
        [36, 19, 9, 15, 16, 30, 31, 24],
    )

    pdf.h2("2. Verified CLI & Simple UI")
    pdf.p(
        "Reused existing entry points without duplication: (1) main.py CLI supports --check-ollama, "
        "--pdf, --model, --output-dir, --chunk-chars, and --overlap-chars; (2) app.py Streamlit "
        "dashboard provides PDF upload, scan detection, local Ollama status/model selection, "
        "progress bar, 6 structured output tabs, and Markdown/PDF report download."
    )

    pdf.h2("3. Two-Lawyer Independent Evaluation Package (PENDING_HUMAN_INPUT)")
    pdf.p(
        "Prepared separate blinded review sheets (LAWYER_EVALUATION_REVIEWER_1.csv and "
        "LAWYER_EVALUATION_REVIEWER_2.csv), template, guidelines (6 criteria, 1-5 scale), and "
        "reproducible aggregator (evaluation/run_week6.py --r1 ... --r2 ...). Zero lawyer names "
        "or ratings have been fabricated; the >= 4.0/5.0 target remains PENDING_HUMAN_INPUT until "
        "two real legal professionals return completed reviews."
    )
    pdf.output(str(PDF_OUT))


def build_zip() -> None:
    include_files = [
        "README_WEEK6.md",
        "WEEK_6_FINAL_SUBMISSION_REPORT.pdf",
        "main.py",
        "app.py",
        "evaluation/run_week6.py",
        "evaluation/build_week6_package.py",
        "tests/test_week6_evaluation.py",
    ]
    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in include_files:
            zf.write(PROJECT_ROOT / rel, arcname=rel)
        for item in sorted(EVAL_W6.rglob("*")):
            if item.is_file() and "__pycache__" not in item.parts:
                zf.write(item, arcname=item.relative_to(PROJECT_ROOT).as_posix())


def main() -> None:
    metrics = json.loads((EVAL_W6 / "metrics.json").read_text(encoding="utf-8"))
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
