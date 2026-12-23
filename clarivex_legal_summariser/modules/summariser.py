"""End-to-end offline contract summarisation pipeline orchestrator."""

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from modules.clause_extractor import (
    CLAUSE_PROMPT_FILES,
    CLAUSE_TITLES,
    extract_category_across_chunks,
)
from modules.ollama_client import OllamaClient, OllamaError
from modules.pdf_extractor import (
    ExtractedDocument,
    extract_pdf_from_bytes,
    extract_pdf_from_path,
)
from modules.risk_analyser import analyse_risks_across_chunks
from modules.text_chunker import (
    DEFAULT_CHUNK_CHARS,
    DEFAULT_OVERLAP_CHARS,
    chunk_pages,
)
from modules.text_preprocessor import preprocess_document

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[str, float], None]


@dataclass
class AnalysisResult:
    """Complete structured output from an offline contract analysis run."""

    filename: str
    model: str
    page_count: int
    empty_pages: list[int]
    total_chars: int
    chunk_count: int
    is_likely_scanned: bool
    elapsed_seconds: float
    sections: dict[str, str]


def _notify(callback: ProgressCallback | None, message: str, fraction: float) -> None:
    """Safely report pipeline progress to CLI or Streamlit."""
    if callback is not None:
        callback(message, max(0.0, min(1.0, fraction)))


def _run_pipeline(
    extracted: ExtractedDocument,
    model: str,
    client: OllamaClient,
    chunk_chars: int,
    overlap_chars: int,
    progress_callback: ProgressCallback | None,
) -> AnalysisResult:
    """Execute cleaning, chunking, LLM extraction, risk flagging, and assembly."""
    start_time = time.perf_counter()

    if extracted.is_likely_scanned:
        raise ValueError(
            f"PDF '{extracted.filename}' appears to be scanned/image-only "
            f"({len(extracted.low_text_pages)}/{extracted.page_count} pages have minimal text). "
            "Standard text extraction cannot read scanned pages without OCR."
        )

    _notify(progress_callback, "Checking local Ollama server...", 0.10)
    if not client.is_available():
        raise OllamaError(
            f"Local Ollama server is unreachable at {client.base_url}. "
            "Install and start Ollama locally (ollama serve) before analysing contracts."
        )
    installed_models = client.list_models()
    model_found = any(
        entry == model or entry.split(":")[0] == model for entry in installed_models
    )
    if not model_found:
        raise OllamaError(
            f"Requested model '{model}' is not installed locally. "
            f"Available models: {installed_models}. "
            f"Install it locally with: ollama pull {model}"
        )

    _notify(progress_callback, "Cleaning extracted contract text...", 0.20)
    cleaned_pages = preprocess_document(extracted)
    if not cleaned_pages:
        raise ValueError(
            f"No readable text remained after cleaning '{extracted.filename}'."
        )

    _notify(progress_callback, "Chunking long contract with overlap...", 0.30)
    chunks = chunk_pages(
        cleaned_pages,
        chunk_chars=chunk_chars,
        overlap_chars=overlap_chars,
    )

    sections: dict[str, str] = {}
    clause_keys = list(CLAUSE_PROMPT_FILES.keys())
    step_span = 0.50 / max(len(clause_keys), 1)

    for idx, key in enumerate(clause_keys):
        title = CLAUSE_TITLES[key]
        _notify(progress_callback, f"Extracting {title}...", 0.35 + idx * step_span)
        sections[title] = extract_category_across_chunks(
            client=client,
            model=model,
            chunks=chunks,
            category_key=key,
        )

    _notify(progress_callback, "Analysing flagged risk clauses...", 0.88)
    sections["Flagged Risk Clauses"] = analyse_risks_across_chunks(
        client=client,
        model=model,
        chunks=chunks,
    )

    elapsed = round(time.perf_counter() - start_time, 2)
    _notify(progress_callback, "Analysis complete.", 1.0)
    return AnalysisResult(
        filename=extracted.filename,
        model=model,
        page_count=extracted.page_count,
        empty_pages=extracted.empty_pages,
        total_chars=extracted.total_chars,
        chunk_count=len(chunks),
        is_likely_scanned=extracted.is_likely_scanned,
        elapsed_seconds=elapsed,
        sections=sections,
    )


def analyse_contract_path(
    pdf_path: Path,
    model: str,
    client: OllamaClient | None = None,
    chunk_chars: int = DEFAULT_CHUNK_CHARS,
    overlap_chars: int = DEFAULT_OVERLAP_CHARS,
    progress_callback: ProgressCallback | None = None,
) -> AnalysisResult:
    """Run the full offline contract analysis pipeline on a local PDF file."""
    _notify(progress_callback, "Validating and extracting PDF pages...", 0.05)
    extracted = extract_pdf_from_path(pdf_path)
    return _run_pipeline(
        extracted=extracted,
        model=model,
        client=client or OllamaClient(),
        chunk_chars=chunk_chars,
        overlap_chars=overlap_chars,
        progress_callback=progress_callback,
    )


def analyse_contract_bytes(
    pdf_bytes: bytes,
    filename: str,
    model: str,
    client: OllamaClient | None = None,
    chunk_chars: int = DEFAULT_CHUNK_CHARS,
    overlap_chars: int = DEFAULT_OVERLAP_CHARS,
    progress_callback: ProgressCallback | None = None,
) -> AnalysisResult:
    """Run the full offline contract analysis pipeline on uploaded PDF bytes."""
    _notify(progress_callback, "Validating and extracting uploaded PDF...", 0.05)
    extracted = extract_pdf_from_bytes(pdf_bytes, filename)
    return _run_pipeline(
        extracted=extracted,
        model=model,
        client=client or OllamaClient(),
        chunk_chars=chunk_chars,
        overlap_chars=overlap_chars,
        progress_callback=progress_callback,
    )
