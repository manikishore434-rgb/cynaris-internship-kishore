"""Generate structured Markdown and A4 PDF reports from analysis results."""

from datetime import datetime
from pathlib import Path

from fpdf import FPDF

from modules.summariser import AnalysisResult

REPORT_ORDER = (
    "Executive Summary",
    "Party-wise Obligations",
    "Termination Clauses",
    "Penalty Clauses",
    "Renewal Terms",
    "Flagged Risk Clauses",
)


def _to_pdf_safe_text(text: str) -> str:
    """Replace common Unicode punctuation so core PDF Helvetica renders cleanly."""
    replacements = {
        "\u2013": "-",
        "\u2014": "--",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u00a0": " ",
        "\u2026": "...",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def generate_markdown_report(result: AnalysisResult) -> str:
    """Build a clean structured Markdown report containing all six categories."""
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    empty_label = (
        ", ".join(str(p) for p in result.empty_pages) if result.empty_pages else "None"
    )
    lines = [
        "# CLARIVEX -- AI LEGAL CONTRACT ANALYSIS REPORT",
        "",
        "> **Offline Processing Notice:** Generated locally via Ollama (no cloud API).",
        "> AI-generated findings require professional legal review before reliance.",
        "",
        "## Document Metadata",
        f"- **File:** {result.filename}",
        f"- **Generated:** {generated_at}",
        f"- **Local Model:** `{result.model}`",
        f"- **Total Pages:** {result.page_count}",
        f"- **Empty Pages:** {empty_label}",
        f"- **Extracted Characters:** {result.total_chars:,}",
        f"- **Chunks Processed:** {result.chunk_count}",
        f"- **Processing Time:** {result.elapsed_seconds:.2f} seconds",
        "",
    ]

    for idx, section_name in enumerate(REPORT_ORDER, start=1):
        content = result.sections.get(section_name, "Not Found in the Contract.")
        lines.extend([f"## {idx}. {section_name}", "", content.strip(), ""])

    return "\n".join(lines).strip() + "\n"


class _ClarivexReportPDF(FPDF):
    """Minimal Word-style A4 report PDF with running header and page numbers."""

    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(90, 103, 120)
        self.cell(
            0,
            6,
            "Clarivex Legal Services -- Offline AI Contract Analysis Report",
            align="L",
        )
        self.ln(7)

    def footer(self) -> None:
        self.set_y(-14)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(90, 103, 120)
        self.cell(0, 8, f"Page {self.page_no()} of {{nb}}", align="R")


def generate_pdf_bytes(result: AnalysisResult) -> bytes:
    """Render a clean A4 PDF report and return its raw bytes."""
    pdf = _ClarivexReportPDF(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(16, 16, 16)
    pdf.add_page()

    # Title banner
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(27, 54, 93)
    pdf.cell(
        0,
        9,
        "CLARIVEX -- AI LEGAL CONTRACT ANALYSIS REPORT",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_draw_color(27, 54, 93)
    pdf.set_line_width(0.6)
    pdf.line(16, pdf.get_y(), 194, pdf.get_y())
    pdf.ln(4)

    pdf.set_font("Helvetica", "I", 8.5)
    pdf.set_text_color(60, 60, 60)
    pdf.multi_cell(
        0,
        4.8,
        "Offline Processing Notice: Generated locally via Ollama with zero cloud API calls. "
        "All flagged risks and extracted summaries are AI-generated findings requiring "
        "professional legal review.",
    )
    pdf.ln(3)

    # Metadata block
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(27, 54, 93)
    pdf.cell(0, 6.5, "Document Metadata", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9.2)
    pdf.set_text_color(20, 20, 20)
    empty_label = (
        ", ".join(str(p) for p in result.empty_pages) if result.empty_pages else "None"
    )
    meta_rows = [
        ("File", result.filename),
        ("Local Model", result.model),
        ("Total Pages", str(result.page_count)),
        ("Empty Pages", empty_label),
        ("Extracted Characters", f"{result.total_chars:,}"),
        ("Chunks Processed", str(result.chunk_count)),
        ("Processing Time", f"{result.elapsed_seconds:.2f} seconds"),
    ]
    for label, value in meta_rows:
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(48, 5.5, _to_pdf_safe_text(f"{label}:"), border=1)
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(
            0, 5.5, _to_pdf_safe_text(value), border=1, new_x="LMARGIN", new_y="NEXT"
        )
    pdf.ln(5)

    # Six required sections
    for idx, section_name in enumerate(REPORT_ORDER, start=1):
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(27, 54, 93)
        pdf.cell(
            0,
            7.5,
            _to_pdf_safe_text(f"{idx}. {section_name}"),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.set_draw_color(198, 208, 220)
        pdf.set_line_width(0.3)
        pdf.line(16, pdf.get_y(), 194, pdf.get_y())
        pdf.ln(2.5)

        body = result.sections.get(section_name, "Not Found in the Contract.").strip()
        pdf.set_font("Helvetica", "", 9.3)
        pdf.set_text_color(17, 17, 17)
        pdf.multi_cell(0, 5, _to_pdf_safe_text(body))
        pdf.ln(4)

    return bytes(pdf.output())


def save_reports(result: AnalysisResult, output_dir: Path) -> tuple[Path, Path]:
    """Save both Markdown and PDF reports to output_dir and return their paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(result.filename).stem
    md_path = output_dir / f"{stem}_analysis.md"
    pdf_path = output_dir / f"{stem}_analysis.pdf"
    md_path.write_text(generate_markdown_report(result), encoding="utf-8")
    pdf_path.write_bytes(generate_pdf_bytes(result))
    return md_path, pdf_path
