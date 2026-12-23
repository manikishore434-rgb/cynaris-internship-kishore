"""Dedicated risk-clause analysis with mandatory legal-review disclaimers."""

import logging
from pathlib import Path

from modules.clause_extractor import NOT_FOUND_TEXT, PROMPTS_DIR, load_prompt_template
from modules.ollama_client import OllamaClient, OllamaError
from modules.text_chunker import TextChunk

logger = logging.getLogger(__name__)

LEGAL_REVIEW_LABEL = "[AI-Generated Finding - Requires Professional Legal Review]"
RISK_DISCLAIMER = (
    "DISCLAIMER: The risk flags below are AI-generated findings derived strictly "
    "from the uploaded contract text and require professional legal review before "
    "any decision or reliance."
)


def _is_not_found(response: str) -> bool:
    """Check whether no risk items were identified in a chunk response."""
    return response.strip().rstrip(".").lower() == "not found in the contract"


def analyse_risks_across_chunks(
    client: OllamaClient,
    model: str,
    chunks: list[TextChunk],
    prompts_dir: Path = PROMPTS_DIR,
) -> str:
    """Flag potential legal risk clauses across all chunks with clear labelling."""
    template = load_prompt_template("risk_analysis.txt", prompts_dir)
    flagged_sections: list[str] = []
    failed_chunks: list[int] = []

    for chunk in chunks:
        prompt = template.format(text=chunk.text)
        try:
            response = client.generate(model=model, prompt=prompt)
        except OllamaError as exc:
            logger.warning("Risk analysis chunk %d failed: %s", chunk.chunk_id, exc)
            failed_chunks.append(chunk.chunk_id)
            continue

        if not _is_not_found(response):
            page_label = (
                f"Pages {chunk.start_page}-{chunk.end_page}"
                if chunk.start_page != chunk.end_page
                else f"Page {chunk.start_page}"
            )
            flagged_sections.append(
                f"### Chunk {chunk.chunk_id} ({page_label})\n{response}"
            )

    if failed_chunks and len(failed_chunks) == len(chunks):
        raise OllamaError(
            f"All {len(chunks)} chunk(s) failed during risk clause analysis."
        )

    warning_note = ""
    if failed_chunks:
        warning_note = (
            f"\n\n[Partial Processing Warning: Chunk(s) {failed_chunks} failed "
            "during risk analysis and were skipped.]"
        )

    if not flagged_sections:
        return f"{RISK_DISCLAIMER}\n\n{NOT_FOUND_TEXT}{warning_note}"

    combined = "\n\n".join(flagged_sections)
    if len(flagged_sections) > 1:
        consolidation_prompt = (
            "Consolidate the following AI-flagged contract risk findings.\n"
            "Remove duplicates, keep every original [Page X] citation, and prefix every "
            f"risk point with '{LEGAL_REVIEW_LABEL}'.\n"
            "Do NOT invent risks or claim legal advice.\n\n"
            f"FINDINGS:\n{combined}"
        )
        synthesised = client.generate(model=model, prompt=consolidation_prompt)
    else:
        synthesised = combined

    if LEGAL_REVIEW_LABEL not in synthesised:
        synthesised = f"{LEGAL_REVIEW_LABEL}\n{synthesised}"
    return f"{RISK_DISCLAIMER}\n\n{synthesised}{warning_note}"
