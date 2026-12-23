"""Intelligent overlapping text chunking with preserved PDF page ranges."""

import logging
from dataclasses import dataclass

from modules.text_preprocessor import CleanedPage

logger = logging.getLogger(__name__)

# Conservative defaults suited for 4K-8K context local models (Mistral / Llama 3).
DEFAULT_CHUNK_CHARS = 6000
DEFAULT_OVERLAP_CHARS = 600


@dataclass
class TextChunk:
    """A single context-safe text chunk tagged with its source PDF pages."""

    chunk_id: int
    start_page: int
    end_page: int
    text: str
    char_count: int


def _format_page_block(page: CleanedPage) -> str:
    """Prefix a page with an explicit marker so the LLM can cite exact pages."""
    return f"[Page {page.page_number}]\n{page.text}"


def _split_large_block(block: str, max_chars: int, overlap_chars: int) -> list[str]:
    """Split an oversized single page cleanly on paragraph or sentence boundaries."""
    parts: list[str] = []
    start = 0
    length = len(block)
    while start < length:
        end = min(start + max_chars, length)
        if end < length:
            split_at = block.rfind("\n\n", start, end)
            if split_at <= start:
                split_at = block.rfind(". ", start, end)
            if split_at > start + max_chars // 3:
                end = split_at + 1
        segment = block[start:end].strip()
        if segment:
            parts.append(segment)
        if end >= length:
            break
        start = max(end - overlap_chars, start + 1)
    return parts


def chunk_pages(
    pages: list[CleanedPage],
    chunk_chars: int = DEFAULT_CHUNK_CHARS,
    overlap_chars: int = DEFAULT_OVERLAP_CHARS,
) -> list[TextChunk]:
    """Group pages into overlapping chunks safe for local LLM context windows."""
    if chunk_chars <= 0:
        raise ValueError("chunk_chars must be a positive integer.")
    if overlap_chars < 0 or overlap_chars >= chunk_chars:
        raise ValueError("overlap_chars must be >= 0 and smaller than chunk_chars.")
    if not pages:
        return []

    units: list[tuple[int, str]] = []
    for page in pages:
        block = _format_page_block(page)
        if len(block) <= chunk_chars:
            units.append((page.page_number, block))
        else:
            for piece in _split_large_block(page.text, chunk_chars, overlap_chars):
                units.append((page.page_number, f"[Page {page.page_number}]\n{piece}"))

    chunks: list[TextChunk] = []
    current_units: list[tuple[int, str]] = []
    current_len = 0

    for page_num, text in units:
        addition = len(text) + (2 if current_units else 0)
        if current_units and current_len + addition > chunk_chars:
            combined = "\n\n".join(item[1] for item in current_units)
            chunks.append(
                TextChunk(
                    chunk_id=len(chunks) + 1,
                    start_page=current_units[0][0],
                    end_page=current_units[-1][0],
                    text=combined,
                    char_count=len(combined),
                )
            )
            # Carry trailing overlap text into the next chunk to avoid splitting clauses.
            overlap_text = (
                combined[-overlap_chars:].strip() if overlap_chars > 0 else ""
            )
            overlap_page = current_units[-1][0]
            current_units = [(overlap_page, overlap_text)] if overlap_text else []
            current_len = len(overlap_text)

        current_units.append((page_num, text))
        current_len += len(text) + (2 if len(current_units) > 1 else 0)

    if current_units:
        combined = "\n\n".join(item[1] for item in current_units)
        chunks.append(
            TextChunk(
                chunk_id=len(chunks) + 1,
                start_page=current_units[0][0],
                end_page=current_units[-1][0],
                text=combined,
                char_count=len(combined),
            )
        )

    logger.info(
        "Created %d chunks (target=%d chars, overlap=%d chars).",
        len(chunks),
        chunk_chars,
        overlap_chars,
    )
    return chunks
