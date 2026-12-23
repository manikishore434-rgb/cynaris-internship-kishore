"""Text cleaning and normalisation preserving PDF page numbers."""

import logging
import re
from collections import Counter
from dataclasses import dataclass

from modules.pdf_extractor import ExtractedDocument

logger = logging.getLogger(__name__)

MIN_PAGES_FOR_HEADER_DETECTION = 4
REPEATED_LINE_RATIO = 0.6


@dataclass
class CleanedPage:
    """Cleaned text for a single contract page."""

    page_number: int
    text: str


def clean_text_block(raw_text: str) -> str:
    """Normalise control characters, line-break hyphens, and excess whitespace."""
    text = raw_text.replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n")
    # Join words split across line breaks with a hyphen (e.g., "termi-\nnation").
    text = re.sub(r"([A-Za-z])-\n([a-z])", r"\1\2", text)
    # Collapse repeated horizontal spaces while keeping paragraph breaks.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


MARGIN_LINE_WINDOW = 2


def find_repeated_margin_lines(pages: list[CleanedPage]) -> set[str]:
    """Detect short lines repeated in the top/bottom margins of most pages."""
    if len(pages) < MIN_PAGES_FOR_HEADER_DETECTION:
        return set()

    counts: Counter[str] = Counter()
    for page in pages:
        lines = [line.strip() for line in page.text.splitlines() if line.strip()]
        # Restrict header/footer detection to top and bottom margin lines so
        # legitimate repeated clause wording in the page body is never deleted.
        margin_lines = lines[:MARGIN_LINE_WINDOW] + lines[-MARGIN_LINE_WINDOW:]
        unique_short_lines = {line for line in margin_lines if 0 < len(line) <= 100}
        counts.update(unique_short_lines)

    threshold = int(len(pages) * REPEATED_LINE_RATIO)
    return {line for line, count in counts.items() if count >= threshold}


def strip_repeated_lines(text: str, repeated_lines: set[str]) -> str:
    """Remove detected running header/footer lines only from top/bottom margins."""
    if not repeated_lines:
        return text
    lines = text.splitlines()
    n = len(lines)
    kept = [
        line
        for idx, line in enumerate(lines)
        if not (
            (idx < MARGIN_LINE_WINDOW or idx >= n - MARGIN_LINE_WINDOW)
            and line.strip() in repeated_lines
        )
    ]
    return "\n".join(kept).strip()


def preprocess_document(extracted_doc: ExtractedDocument) -> list[CleanedPage]:
    """Clean every non-empty page and remove repeated running headers/footers."""
    preliminary: list[CleanedPage] = []
    for page in extracted_doc.pages:
        cleaned = clean_text_block(page.raw_text)
        if cleaned:
            preliminary.append(CleanedPage(page_number=page.page_number, text=cleaned))

    repeated = find_repeated_margin_lines(preliminary)
    if repeated:
        logger.info("Removing %d repeated header/footer lines.", len(repeated))

    final_pages: list[CleanedPage] = []
    for page in preliminary:
        stripped = strip_repeated_lines(page.text, repeated)
        if stripped:
            final_pages.append(CleanedPage(page_number=page.page_number, text=stripped))

    logger.info(
        "Preprocessed %d usable text pages out of %d total pages.",
        len(final_pages),
        extracted_doc.page_count,
    )
    return final_pages
