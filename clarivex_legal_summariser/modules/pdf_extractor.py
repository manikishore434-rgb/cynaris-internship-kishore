"""PDF validation, page-by-page text extraction, and scanned-PDF detection."""

import logging
from dataclasses import dataclass
from pathlib import Path

import pymupdf as fitz

logger = logging.getLogger(__name__)

MIN_CHARS_PER_PAGE_FOR_TEXT = 40
SCANNED_RATIO_THRESHOLD = 0.6


@dataclass
class PageContent:
    """Extracted text and metadata for a single PDF page."""

    page_number: int
    raw_text: str
    char_count: int
    is_empty: bool


@dataclass
class ExtractedDocument:
    """Full extracted PDF document with page-level diagnostics."""

    filename: str
    page_count: int
    file_size_bytes: int
    empty_pages: list[int]
    low_text_pages: list[int]
    total_chars: int
    is_likely_scanned: bool
    pages: list[PageContent]


def validate_pdf_path(pdf_path: Path) -> None:
    """Validate that a local path exists, is non-empty, and has a .pdf header."""
    if not pdf_path.exists() or not pdf_path.is_file():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(
            f"Unsupported file type '{pdf_path.suffix}'. Expected a .pdf file."
        )
    if pdf_path.stat().st_size == 0:
        raise ValueError(f"PDF file is empty: {pdf_path.name}")
    with pdf_path.open("rb") as handle:
        header = handle.read(5)
    if header != b"%PDF-":
        raise ValueError(f"File '{pdf_path.name}' does not have a valid PDF header.")


def validate_pdf_bytes(pdf_bytes: bytes, filename: str) -> None:
    """Validate uploaded PDF bytes from Streamlit before extraction."""
    if not filename.lower().endswith(".pdf"):
        raise ValueError(f"Unsupported file type for '{filename}'. Upload a .pdf file.")
    if not pdf_bytes:
        raise ValueError(f"Uploaded file '{filename}' is empty.")
    if not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError(f"Uploaded file '{filename}' is not a valid PDF document.")


def _extract_from_fitz_doc(
    doc: fitz.Document, filename: str, file_size_bytes: int
) -> ExtractedDocument:
    """Read text page-by-page from an opened PyMuPDF document."""
    if doc.is_encrypted:
        raise ValueError(f"PDF '{filename}' is password-protected and cannot be read.")
    if len(doc) == 0:
        raise ValueError(f"PDF '{filename}' contains zero pages.")

    pages: list[PageContent] = []
    empty_pages: list[int] = []
    low_text_pages: list[int] = []
    total_chars = 0

    for idx in range(len(doc)):
        page_num = idx + 1
        text = doc[idx].get_text("text") or ""
        stripped = text.strip()
        char_count = len(stripped)
        is_empty = char_count == 0
        if is_empty:
            empty_pages.append(page_num)
        if char_count < MIN_CHARS_PER_PAGE_FOR_TEXT:
            low_text_pages.append(page_num)
        total_chars += char_count
        pages.append(
            PageContent(
                page_number=page_num,
                raw_text=text,
                char_count=char_count,
                is_empty=is_empty,
            )
        )

    low_ratio = len(low_text_pages) / len(doc)
    is_likely_scanned = low_ratio >= SCANNED_RATIO_THRESHOLD
    logger.info(
        "Extracted %s: %d pages, %d chars, %d empty pages, likely_scanned=%s",
        filename,
        len(doc),
        total_chars,
        len(empty_pages),
        is_likely_scanned,
    )
    return ExtractedDocument(
        filename=filename,
        page_count=len(doc),
        file_size_bytes=file_size_bytes,
        empty_pages=empty_pages,
        low_text_pages=low_text_pages,
        total_chars=total_chars,
        is_likely_scanned=is_likely_scanned,
        pages=pages,
    )


def extract_pdf_from_path(pdf_path: Path) -> ExtractedDocument:
    """Validate and extract a local PDF file page-by-page."""
    validate_pdf_path(pdf_path)
    try:
        with fitz.open(pdf_path) as doc:
            return _extract_from_fitz_doc(doc, pdf_path.name, pdf_path.stat().st_size)
    except (fitz.FileDataError, RuntimeError) as exc:
        raise ValueError(f"Failed to read PDF '{pdf_path.name}': {exc}") from exc


def extract_pdf_from_bytes(pdf_bytes: bytes, filename: str) -> ExtractedDocument:
    """Validate and extract an uploaded PDF from raw bytes in memory."""
    validate_pdf_bytes(pdf_bytes, filename)
    try:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            return _extract_from_fitz_doc(doc, filename, len(pdf_bytes))
    except (fitz.FileDataError, RuntimeError) as exc:
        raise ValueError(f"Failed to read uploaded PDF '{filename}': {exc}") from exc
