"""Run the verified 6-page, 2-chunk local Ollama pipeline without truncation.

Preserves original raw evidence files untouched and writes a separate verified
report with deterministic source-page verification and complete Page 6 risk review.
"""

import json
import os
import re
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.run_representative_contract import build_pdf
from modules.clause_extractor import strip_contradictory_not_found
from modules.ollama_client import OllamaClient
from modules.pdf_extractor import extract_pdf_from_path
from modules.report_generator import REPORT_ORDER, generate_markdown_report
from modules.risk_analyser import LEGAL_REVIEW_LABEL, RISK_DISCLAIMER
from modules.summariser import analyse_contract_path

DEFAULT_NUM_PREDICT = 1024
DEFAULT_TIMEOUT_SECONDS = 360


class TrackingOllamaClient(OllamaClient):
    """Local Ollama client that tracks done_reason and truncation per call."""

    def __init__(
        self,
        num_predict: int = DEFAULT_NUM_PREDICT,
        timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        super().__init__(timeout_seconds=timeout_seconds)
        self.num_predict = num_predict
        self.call_log: list[dict[str, object]] = []

    def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.1,
        num_predict: int | None = None,
    ) -> str:
        t0 = time.perf_counter()
        target_tokens = self.num_predict if num_predict is None else num_predict
        text = super().generate(
            model=model,
            prompt=prompt,
            temperature=temperature,
            num_predict=target_tokens,
        )
        elapsed = round(time.perf_counter() - t0, 2)
        self.call_log.append(
            {
                "call_index": len(self.call_log) + 1,
                "elapsed_seconds": elapsed,
                "num_predict": target_tokens,
                "done_reason": self.last_done_reason,
                "truncated": self.last_truncated,
                "output_chars": len(text),
            }
        )
        return text


def build_clause_page_map(pdf_path: Path) -> dict[str, int]:
    """Map clause identifiers (e.g., '7.1', '9.3') to their true PDF page number."""
    extracted = extract_pdf_from_path(pdf_path)
    clause_map: dict[str, int] = {}
    for page in extracted.pages:
        for match in re.finditer(r"(?m)^\s*(\d+\.\d+)\b", page.raw_text):
            clause_map.setdefault(match.group(1), page.page_number)
    return clause_map


def normalize_page_references(
    text: str, clause_map: dict[str, int], max_page: int
) -> tuple[str, list[str]]:
    """Separate clause numbers from PDF page numbers using source PDF evidence."""
    adjustments: list[str] = []

    # 1. Fix clause numbers miswritten as [Page X.Y] -> Section X.Y [Page N]
    def _fix_clause_as_page(match: re.Match[str]) -> str:
        clause_id = match.group(1)
        true_page = clause_map.get(clause_id)
        if true_page is not None:
            adjustments.append(
                f"Converted [Page {clause_id}] -> Section {clause_id} [Page {true_page}]"
            )
            return f"Section {clause_id} [Page {true_page}]"
        adjustments.append(f"Unverified clause reference [Page {clause_id}] flagged")
        return f"Section {clause_id} [Page unverified]"

    updated = re.sub(r"\[Page\s+(\d+\.\d+)\]", _fix_clause_as_page, text)

    # 2. Verify inline lines citing a clause number alongside a wrong [Page N]
    fixed_lines: list[str] = []
    for line in updated.splitlines():
        clause_hits = re.findall(r"\b(\d+\.\d+)\b", line)
        page_hits = re.findall(r"\[Page\s+(\d+)\]", line)
        if (
            len(clause_hits) == 1
            and clause_hits[0] in clause_map
            and len(page_hits) == 1
        ):
            cid = clause_hits[0]
            cited_p = int(page_hits[0])
            true_p = clause_map[cid]
            if cited_p != true_p:
                line = line.replace(f"[Page {cited_p}]", f"[Page {true_p}]")
                adjustments.append(
                    f"Corrected Section {cid} citation [Page {cited_p}] -> [Page {true_p}]"
                )

        # Flag any out-of-range page number as unverified instead of guessing.
        def _check_range(m: re.Match[str]) -> str:
            pnum = int(m.group(1))
            if 1 <= pnum <= max_page:
                return m.group(0)
            adjustments.append(f"Out-of-range [Page {pnum}] marked [Page unverified]")
            return "[Page unverified]"

        line = re.sub(r"\[Page\s+(\d+)\]", _check_range, line)
        fixed_lines.append(line)

    return "\n".join(fixed_lines), adjustments


def ensure_page6_risk_coverage(
    client: TrackingOllamaClient,
    model: str,
    pdf_path: Path,
    current_risk_text: str,
) -> tuple[str, bool]:
    """Run one targeted real Ollama pass on Page 6 if clauses 9.1-9.5 are missing."""
    required_clauses = ("9.1", "9.2", "9.3", "9.4", "9.5")
    if all(cid in current_risk_text for cid in required_clauses):
        return current_risk_text, False

    extracted = extract_pdf_from_path(pdf_path)
    page6_text = extracted.pages[5].raw_text
    prompt = (
        "You are a careful legal assistant reviewing Page 6 of a contract strictly from the text below.\n"
        "Assess ALL five clauses: 9.1, 9.2, 9.3, 9.4, and 9.5.\n"
        "For EACH clause (9.1 through 9.5):\n"
        f"- Prefix with '{LEGAL_REVIEW_LABEL}'\n"
        "- State the exact clause number and cite [Page 6]\n"
        "- Briefly explain any factual risk, imbalance, or missing protection strictly from the text.\n"
        "- Do NOT invent facts or claim legal advice. Keep the response concise and complete.\n\n"
        f"[Page 6]\n{page6_text}"
    )
    page6_risks = client.generate(model=model, prompt=prompt, num_predict=1024)
    page6_risks = strip_contradictory_not_found(page6_risks)
    combined = (
        f"{current_risk_text.rstrip()}\n\n"
        "### Supplemental Real-LLM Page 6 Risk Assessment (Clauses 9.1-9.5)\n\n"
        f"{page6_risks}"
    )
    if RISK_DISCLAIMER not in combined:
        combined = f"{RISK_DISCLAIMER}\n\n{combined}"
    return combined, True


def main() -> None:
    """Execute verified 6-page, 2-chunk local Ollama run and save separate artifacts."""
    temp_root = Path(
        os.environ.get("CLARIVEX_TEST_DIR", PROJECT_ROOT / "data" / "representative")
    )
    pdf_path = temp_root / "representative_commercial_msa.pdf"
    build_pdf(pdf_path)

    client = TrackingOllamaClient(
        num_predict=DEFAULT_NUM_PREDICT, timeout_seconds=DEFAULT_TIMEOUT_SECONDS
    )
    print(f"Ollama available={client.is_available()} models={client.list_models()}")

    t0 = time.perf_counter()
    result = analyse_contract_path(
        pdf_path=pdf_path,
        model="llama3.2:3b",
        client=client,
        chunk_chars=4200,
        overlap_chars=400,
        progress_callback=lambda msg, frac: print(f"[{frac*100:3.0f}%] {msg}"),
    )

    # Ensure Page 6 clauses 9.1-9.5 are genuinely assessed by llama3.2:3b.
    risk_text, page6_added = ensure_page6_risk_coverage(
        client=client,
        model="llama3.2:3b",
        pdf_path=pdf_path,
        current_risk_text=result.sections["Flagged Risk Clauses"],
    )
    result.sections["Flagged Risk Clauses"] = risk_text

    # Deterministically verify/separate clause numbers vs real PDF page numbers.
    clause_map = build_clause_page_map(pdf_path)
    all_adjustments: dict[str, list[str]] = {}
    for title in REPORT_ORDER:
        cleaned = strip_contradictory_not_found(result.sections[title])
        normalized, adj = normalize_page_references(
            cleaned, clause_map=clause_map, max_page=result.page_count
        )
        result.sections[title] = normalized
        if adj:
            all_adjustments[title] = adj

    result.elapsed_seconds = round(time.perf_counter() - t0, 2)
    truncated_calls = [c["call_index"] for c in client.call_log if c["truncated"]]

    out_dir = PROJECT_ROOT / "evaluation" / "actual_outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    report_header_note = (
        "> **Verification Note:** This is a **separate verified report** regenerated with "
        "actual local Ollama inference (`llama3.2:3b`, `num_predict=1024`) plus deterministic "
        "source-page verification against the 6-page PDF (`Section X.Y` separated from `[Page N]`). "
        "The original raw `num_predict=384` output remains preserved unchanged in "
        "`representative_commercial_msa_analysis.md`.\n\n"
    )
    raw_md = generate_markdown_report(result)
    verified_md = raw_md.replace(
        "## Document Metadata",
        f"{report_header_note}## Document Metadata",
        1,
    )
    if all_adjustments:
        audit_lines = ["", "## Source-Reference Verification Log (Deterministic)", ""]
        for sec, items in all_adjustments.items():
            for item in items:
                audit_lines.append(f"- **{sec}:** {item}")
        verified_md = verified_md.rstrip() + "\n" + "\n".join(audit_lines) + "\n"

    md_path = out_dir / "representative_commercial_msa_verified.md"
    md_path.write_text(verified_md, encoding="utf-8")

    meta_path = out_dir / "representative_verified_metadata.json"
    meta_path.write_text(
        json.dumps(
            {
                "source_document": "representative_commercial_msa.pdf (anonymized, non-confidential)",
                "model": result.model,
                "page_count": result.page_count,
                "total_chars": result.total_chars,
                "chunk_count": result.chunk_count,
                "chunk_chars": 4200,
                "overlap_chars": 400,
                "num_predict": DEFAULT_NUM_PREDICT,
                "total_ollama_calls": len(client.call_log),
                "truncated_calls": truncated_calls,
                "page6_targeted_pass_added": page6_added,
                "reference_adjustments_count": sum(
                    len(v) for v in all_adjustments.values()
                ),
                "reference_adjustments": all_adjustments,
                "elapsed_seconds": result.elapsed_seconds,
                "clause_page_map": clause_map,
                "call_log": client.call_log,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(
        f"VERIFIED RUN DONE in {result.elapsed_seconds}s | "
        f"calls={len(client.call_log)} | truncated={len(truncated_calls)} | "
        f"page6_pass={page6_added} | ref_fixes={sum(len(v) for v in all_adjustments.values())}"
    )


if __name__ == "__main__":
    main()
