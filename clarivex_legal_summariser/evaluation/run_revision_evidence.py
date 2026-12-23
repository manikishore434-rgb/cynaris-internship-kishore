"""Run actual end-to-end local Ollama pipeline on Common Paper Mutual NDA v1.0 (CC BY 4.0)."""

import json
import re
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymupdf
from fpdf import FPDF

from modules.ollama_client import OllamaClient, OllamaError
from modules.report_generator import REPORT_ORDER, generate_markdown_report
from modules.summariser import analyse_contract_path

EVIDENCE_DIR = Path(__file__).resolve().parent / "revision_evidence"
INPUT_DIR = EVIDENCE_DIR / "input"
ACTUAL_OUT_DIR = EVIDENCE_DIR / "actual_ollama_outputs"
PDF_PATH = INPUT_DIR / "common_paper_mutual_nda.pdf"
MODEL_NAME = "llama3.2:3b"
CHUNK_CHARS = 6600
OVERLAP_CHARS = 400
NUM_PREDICT = 640
TIMEOUT_SECONDS = 360
MAX_RETRIES = 1


def _plain_legal_text(md_text: str) -> str:
    """Strip HTML/Markdown syntax tokens while preserving exact legal wording."""
    text = md_text.replace("\r\n", "\n")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u2013", "-").replace("\u2014", "--")
    text = re.sub(r"<[^>]+>", "", text)
    # Simplify Markdown links [label](url) -> label (url) only when informative
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    # Remove heading hashes & bold/italic markers
    text = re.sub(r"(?m)^#{1,6}\s+", "", text)
    text = text.replace("**", "")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def build_common_paper_pdf() -> Path:
    """Render unaltered Common Paper MNDA Cover Page + Standard Terms into a clean A4 PDF."""
    cover = _plain_legal_text(
        (INPUT_DIR / "Mutual-NDA-coverpage.md").read_text(encoding="utf-8")
    )
    terms = _plain_legal_text((INPUT_DIR / "Mutual-NDA.md").read_text(encoding="utf-8"))
    combined = (
        "COMMON PAPER MUTUAL NON-DISCLOSURE AGREEMENT (VERSION 1.0)\n"
        "Source: https://github.com/CommonPaper/Mutual-NDA | Licence: CC BY 4.0\n"
        "Note: Bracketed fields are unpopulated template fields from the original open agreement.\n\n"
        "--- PART A: COVER PAGE ---\n\n"
        f"{cover}\n\n"
        "--- PART B: STANDARD TERMS (VERSION 1.0) ---\n\n"
        f"{terms}\n"
    )
    safe_text = combined.encode("latin-1", errors="replace").decode("latin-1")

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(15, 15, 15)
    pdf.add_page()
    pdf.set_font("Helvetica", "", 9.2)
    pdf.multi_cell(0, 4.6, safe_text)
    pdf.output(str(PDF_PATH))
    return PDF_PATH


class EvidenceOllamaClient(OllamaClient):
    """Localhost-only Ollama client recording exact call timing and truncation."""

    def __init__(self) -> None:
        super().__init__(timeout_seconds=TIMEOUT_SECONDS)
        self.call_log: list[dict[str, object]] = []

    def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.1,
        num_predict: int | None = None,
    ) -> str:
        t0 = time.perf_counter()
        tokens = NUM_PREDICT if num_predict is None else num_predict
        response: str | None = None
        last_err: Exception | None = None
        attempts = 0
        for attempt in range(MAX_RETRIES + 1):
            attempts = attempt + 1
            try:
                response = super().generate(
                    model=model,
                    prompt=prompt,
                    temperature=temperature,
                    num_predict=tokens,
                )
                break
            except OllamaError as exc:
                last_err = exc
                print(
                    f"  [Ollama retry {attempts}/{MAX_RETRIES + 1}] {exc}",
                    flush=True,
                )
                if attempt < MAX_RETRIES:
                    time.sleep(2)
        if response is None:
            raise OllamaError(f"Failed after {attempts} attempt(s): {last_err}")
        elapsed = round(time.perf_counter() - t0, 2)
        entry = {
            "call_index": len(self.call_log) + 1,
            "elapsed_seconds": elapsed,
            "attempts": attempts,
            "prompt_chars": len(prompt),
            "output_chars": len(response),
            "num_predict": tokens,
            "done_reason": self.last_done_reason,
            "truncated": self.last_truncated,
        }
        self.call_log.append(entry)
        print(
            f"  [Ollama call #{entry['call_index']}] "
            f"{elapsed:.2f}s | done={entry['done_reason']} | "
            f"truncated={entry['truncated']} | out_chars={entry['output_chars']}",
            flush=True,
        )
        return response


def main() -> None:
    """Build the PDF, execute live local Ollama pipeline, and save all evidence."""
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = build_common_paper_pdf()

    with pymupdf.open(pdf_path) as doc:
        page_count = len(doc)
        total_chars = sum(len(pg.get_text("text").strip()) for pg in doc)
    print(
        f"Built PDF: {pdf_path.name} ({page_count} pages, {total_chars} chars)",
        flush=True,
    )

    client = EvidenceOllamaClient()
    available = client.is_available()
    models = client.list_models() if available else []
    print(f"Ollama available={available} | models={models}", flush=True)

    t0 = time.perf_counter()
    result = analyse_contract_path(
        pdf_path=pdf_path,
        model=MODEL_NAME,
        client=client,
        chunk_chars=CHUNK_CHARS,
        overlap_chars=OVERLAP_CHARS,
        progress_callback=lambda msg, frac: print(
            f"[{frac*100:3.0f}%] {msg}", flush=True
        ),
    )
    total_wall = round(time.perf_counter() - t0, 2)

    ACTUAL_OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_md = ACTUAL_OUT_DIR / "common_paper_mnda_raw.md"
    out_md.write_text(generate_markdown_report(result), encoding="utf-8")

    # Save exact section completeness & truncation diagnostics
    truncated_calls = [c["call_index"] for c in client.call_log if c["truncated"]]
    meta = {
        "document_title": "Common Paper Mutual Non-Disclosure Agreement v1.0",
        "source_url": "https://github.com/CommonPaper/Mutual-NDA",
        "license": "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)",
        "input_pdf": str(pdf_path.relative_to(PROJECT_ROOT)),
        "pdf_pages": result.page_count,
        "empty_pages": result.empty_pages,
        "extracted_chars": result.total_chars,
        "model": result.model,
        "ollama_endpoint": client.base_url,
        "chunk_chars": CHUNK_CHARS,
        "overlap_chars": OVERLAP_CHARS,
        "chunk_count": result.chunk_count,
        "num_predict": NUM_PREDICT,
        "timeout_seconds": TIMEOUT_SECONDS,
        "temperature": 0.1,
        "total_ollama_calls": len(client.call_log),
        "truncated_calls": truncated_calls,
        "elapsed_seconds_wall": total_wall,
        "section_lengths": {k: len(v) for k, v in result.sections.items()},
        "sections_present": list(REPORT_ORDER),
        "call_log": client.call_log,
    }
    (ACTUAL_OUT_DIR / "common_paper_mnda_metadata.json").write_text(
        json.dumps(meta, indent=2), encoding="utf-8"
    )
    print(
        f"COMPLETE: wall={total_wall}s | chunks={result.chunk_count} | "
        f"calls={len(client.call_log)} | truncated={len(truncated_calls)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
