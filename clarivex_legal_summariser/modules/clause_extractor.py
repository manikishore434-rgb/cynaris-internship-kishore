"""Prompt-driven clause extraction for the five core non-risk categories."""

import logging
import re
from pathlib import Path

from modules.ollama_client import OllamaClient, OllamaError
from modules.text_chunker import TextChunk

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
NOT_FOUND_TEXT = "Not Found in the Contract."

CLAUSE_PROMPT_FILES: dict[str, str] = {
    "executive_summary": "executive_summary.txt",
    "obligations": "obligations.txt",
    "termination": "termination.txt",
    "penalties": "penalties.txt",
    "renewal": "renewal.txt",
}

CLAUSE_TITLES: dict[str, str] = {
    "executive_summary": "Executive Summary",
    "obligations": "Party-wise Obligations",
    "termination": "Termination Clauses",
    "penalties": "Penalty Clauses",
    "renewal": "Renewal Terms",
}


def load_prompt_template(filename: str, prompts_dir: Path = PROMPTS_DIR) -> str:
    """Read a prompt template file from prompts/."""
    path = prompts_dir / filename
    if not path.exists():
        raise FileNotFoundError(f"Prompt template missing: {path}")
    return path.read_text(encoding="utf-8")


def _is_not_found(response: str) -> bool:
    """Return True when the model reports that a clause category was absent."""
    cleaned = response.strip().rstrip(".").lower()
    return cleaned == "not found in the contract"


def strip_contradictory_not_found(text: str) -> str:
    """Remove trailing 'Not Found' blocks only when real extracted items exist."""
    cleaned = text.strip()
    if not cleaned or _is_not_found(cleaned):
        return cleaned

    # Remove trailing markdown "### Not Found in the Contract" sections appended
    # after real clauses were already extracted.
    cleaned = re.sub(
        r"\n+#{1,4}\s*Not Found in the Contract[^\n]*\n(?:[-*+]\s+[^\n]*\n?|\s*Not Found[^\n]*\n?)*$",
        "",
        cleaned,
        flags=re.IGNORECASE,
    ).strip()
    # Remove a lone trailing "Not Found in the Contract." line after real items.
    cleaned = re.sub(
        r"\n+\s*Not Found in the Contract\.?\s*$",
        "",
        cleaned,
        flags=re.IGNORECASE,
    ).strip()
    return cleaned if cleaned else NOT_FOUND_TEXT


def extract_category_across_chunks(
    client: OllamaClient,
    model: str,
    chunks: list[TextChunk],
    category_key: str,
    prompts_dir: Path = PROMPTS_DIR,
) -> str:
    """Run extraction for one category across all chunks and combine findings."""
    template = load_prompt_template(CLAUSE_PROMPT_FILES[category_key], prompts_dir)
    findings: list[str] = []
    failed_chunks: list[int] = []

    for chunk in chunks:
        prompt = template.format(text=chunk.text)
        try:
            raw_response = client.generate(model=model, prompt=prompt)
        except OllamaError as exc:
            logger.warning(
                "Chunk %d failed for category '%s': %s",
                chunk.chunk_id,
                category_key,
                exc,
            )
            failed_chunks.append(chunk.chunk_id)
            continue

        if not _is_not_found(raw_response):
            page_label = (
                f"Pages {chunk.start_page}-{chunk.end_page}"
                if chunk.start_page != chunk.end_page
                else f"Page {chunk.start_page}"
            )
            findings.append(
                f"### Chunk {chunk.chunk_id} ({page_label})\n{raw_response}"
            )

    if failed_chunks and len(failed_chunks) == len(chunks):
        raise OllamaError(
            f"All {len(chunks)} chunk(s) failed while extracting "
            f"'{CLAUSE_TITLES[category_key]}'."
        )

    warning_note = ""
    if failed_chunks:
        warning_note = (
            f"\n\n[Partial Processing Warning: Chunk(s) {failed_chunks} failed "
            "during local LLM processing and were skipped.]"
        )

    if not findings:
        return f"{NOT_FOUND_TEXT}{warning_note}" if warning_note else NOT_FOUND_TEXT
    if len(findings) == 1:
        single = strip_contradictory_not_found(findings[0])
        return f"{single}{warning_note}"

    combined = "\n\n".join(findings)
    consolidated = consolidate_findings(
        client=client,
        model=model,
        title=CLAUSE_TITLES[category_key],
        combined_text=combined,
    )
    consolidated = strip_contradictory_not_found(consolidated)
    return f"{consolidated}{warning_note}"


def consolidate_findings(
    client: OllamaClient,
    model: str,
    title: str,
    combined_text: str,
) -> str:
    """Synthesise multi-chunk findings into one clean, grounded section."""
    synthesis_prompt = (
        f"You are consolidating extracted legal findings for **{title}**.\n"
        "Combine duplicate points and preserve exact names, dates, amounts, and clauses.\n"
        "STRICT RULES:\n"
        "- Do NOT add any fact not explicitly present in the extracted findings below.\n"
        "- Keep clause numbers (e.g., Section 7.1) separate from PDF page numbers (e.g., [Page 4]). "
        "Never write a clause number inside [Page ...].\n"
        "- Do NOT append a 'Not Found in the Contract' section if valid findings are listed.\n"
        f"- Output exactly '{NOT_FOUND_TEXT}' ONLY when zero valid findings exist.\n\n"
        f"EXTRACTED FINDINGS:\n{combined_text}"
    )
    result = client.generate(model=model, prompt=synthesis_prompt)
    return (
        NOT_FOUND_TEXT
        if _is_not_found(result)
        else strip_contradictory_not_found(result)
    )
