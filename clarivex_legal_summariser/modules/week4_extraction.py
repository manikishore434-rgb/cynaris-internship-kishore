"""Week 4 six-category legal clause extraction (hybrid baseline + offline Ollama).

Reuses the existing Week 3 localhost-only OllamaClient without modifying any
Week 1, Week 2, or Week 3 files. Supports:
1. obligations_provider
2. obligations_client
3. termination
4. penalty
5. renewal
6. risk_flag
"""

import csv
import json
import logging
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from modules.ollama_client import OllamaClient, OllamaError

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEEK4_PROMPTS_DIR = PROJECT_ROOT / "prompts" / "week4"
DEFAULT_RAW_DIR = PROJECT_ROOT / "data" / "week4_raw"

SIX_CATEGORIES: tuple[str, ...] = (
    "obligations_provider",
    "obligations_client",
    "termination",
    "penalty",
    "renewal",
    "risk_flag",
)

HELD_OUT_CONTRACT = "p52_contract_5.md"

# General legal heading & phrase rules (designed WITHOUT inspecting the held-out
# contract or answer key).
BASELINE_RULES: dict[str, dict[str, Any]] = {
    "obligations_provider": {
        "heading_terms": (
            "obligations provider",
            "provider obligations",
            "vendor obligations",
        ),
        "phrase_terms": (
            "shall deliver",
            "assign qualified staff",
            "report progress",
            "service level",
            "schedule a",
        ),
        "exclude_headings": ("general provisions",),
        "min_score": 2.0,
    },
    "obligations_client": {
        "heading_terms": (
            "obligations client",
            "client obligations",
            "customer obligations",
        ),
        "phrase_terms": (
            "timely access",
            "pay undisputed invoices",
            "payment obligations",
            "shall give timely",
            "shall pay",
        ),
        "exclude_headings": ("general provisions",),
        "min_score": 2.0,
    },
    "termination": {
        "heading_terms": ("termination", "term and termination"),
        "phrase_terms": (
            "may terminate",
            "written notice",
            "material breach",
            "cured in",
            "cure period",
            "terminate immediately",
        ),
        "exclude_headings": ("general provisions",),
        "min_score": 2.0,
    },
    "penalty": {
        "heading_terms": ("penalty", "penalties", "liquidated damages"),
        "phrase_terms": (
            "liquidated damages",
            "delay attracts",
            "late payment",
            "capped at",
            "per week",
            "financial penalty",
        ),
        "exclude_headings": ("general provisions",),
        "min_score": 2.0,
    },
    "renewal": {
        "heading_terms": ("renewal", "term and renewal", "duration and renewal"),
        "phrase_terms": (
            "renews automatically",
            "automatic renewal",
            "renewal term",
            "before expiry",
            "term is",
            "unless either party objects",
        ),
        "exclude_headings": ("general provisions",),
        "min_score": 2.0,
    },
    "risk_flag": {
        "heading_terms": (
            "limitation of liability",
            "liability",
            "indemnification",
            "risk",
        ),
        "phrase_terms": (
            "unlimited",
            "capped at",
            "uncapped",
            "unilateral",
            "sole discretion",
            "consequential damages",
        ),
        "exclude_headings": ("general provisions",),
        "min_score": 2.0,
    },
}


@dataclass(frozen=True)
class ContractSection:
    """Single parsed Markdown section preserving exact verbatim body text."""

    section_heading: str
    section_number: str | None
    body_text: str
    source_reference: str
    page_number: int | None = None


@dataclass(frozen=True)
class PreparedContract:
    """Normalized contract container with intact original text and sections."""

    contract_id: str
    title: str
    split: str
    raw_text: str
    normalized_text: str
    sections: list[ContractSection]
    encoding: str = "utf-8"


def normalize_text(text: str) -> str:
    """Collapse excess whitespace without altering legal meaning."""
    return re.sub(r"\s+", " ", text.replace("\r\n", "\n").replace("\r", "\n")).strip()


def _norm_for_match(text: str) -> str:
    """Lowercase alphanumeric normalization strictly for containment verification."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9%.()]+", " ", text.lower())).strip()


def assign_split(contract_id: str, held_out_id: str = HELD_OUT_CONTRACT) -> str:
    """Assign document-level development/held_out split deterministically."""
    return "held_out" if contract_id == held_out_id else "development"


def parse_contract_markdown(
    raw_text: str, contract_id: str
) -> tuple[str, list[ContractSection]]:
    """Parse '# Title' and '## N. Heading' sections without modifying clause prose."""
    cleaned = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    title_match = re.search(r"^#\s+(.+)$", cleaned, flags=re.MULTILINE)
    title = title_match.group(1).strip() if title_match else contract_id

    heading_pattern = re.compile(r"^##\s+(.+)$", flags=re.MULTILINE)
    matches = list(heading_pattern.finditer(cleaned))
    sections: list[ContractSection] = []
    for idx, match in enumerate(matches):
        heading = match.group(1).strip()
        body_start = match.end()
        body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(cleaned)
        body = normalize_text(cleaned[body_start:body_end])
        num_match = re.match(r"^(\d+(?:\.\d+)*)\.", heading)
        sec_num = num_match.group(1) if num_match else None
        sections.append(
            ContractSection(
                section_heading=heading,
                section_number=sec_num,
                body_text=body,
                source_reference=f"{contract_id} :: ## {heading}",
                page_number=None,  # Markdown inputs have no PDF page breaks; never invent one.
            )
        )
    return title, sections


def load_contracts(raw_dir: Path = DEFAULT_RAW_DIR) -> list[PreparedContract]:
    """Load and validate all p52_contract_*.md files in deterministic order."""
    paths = sorted(raw_dir.glob("p52_contract_*.md"))
    if not paths:
        raise FileNotFoundError(f"No p52_contract_*.md files found in {raw_dir}")
    contracts: list[PreparedContract] = []
    for path in paths:
        raw_text = path.read_text(encoding="utf-8")
        title, sections = parse_contract_markdown(raw_text, path.name)
        contracts.append(
            PreparedContract(
                contract_id=path.name,
                title=title,
                split=assign_split(path.name),
                raw_text=raw_text,
                normalized_text=normalize_text(raw_text),
                sections=sections,
            )
        )
    return contracts


def load_and_validate_answer_key(
    csv_path: Path, expected_contract_ids: set[str]
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    """Load p52_clause_answer_key.csv and run schema/integrity checks."""
    required_cols = {"file", "clause_type", "expected_text"}
    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        cols = set(reader.fieldnames or [])
        missing_cols = required_cols - cols
        if missing_cols:
            raise ValueError(
                f"Answer key missing required columns: {sorted(missing_cols)}"
            )
        rows = [{k: (v or "").strip() for k, v in row.items()} for row in reader]

    null_rows = sum(
        1
        for r in rows
        if not r["file"] or not r["clause_type"] or not r["expected_text"]
    )
    pair_keys = [(r["file"], r["clause_type"], r["expected_text"]) for r in rows]
    duplicates = len(pair_keys) - len(set(pair_keys))
    unknown_files = sorted({r["file"] for r in rows} - expected_contract_ids)
    unknown_cats = sorted({r["clause_type"] for r in rows} - set(SIX_CATEGORIES))

    report = {
        "row_count": len(rows),
        "columns": list(cols),
        "null_or_blank_rows": null_rows,
        "duplicate_rows": duplicates,
        "unknown_files": unknown_files,
        "unknown_categories": unknown_cats,
        "is_valid": (
            null_rows == 0
            and duplicates == 0
            and not unknown_files
            and not unknown_cats
        ),
    }
    return rows, report


def _risk_rationale(text: str) -> str:
    """Build a concise factual explanation for why a clause was flagged as risk."""
    low = text.lower()
    reasons: list[str] = []
    if "capped at" in low and "unlimited" in low:
        reasons.append(
            "Asymmetric liability: one party is capped while the other is unlimited."
        )
    elif "unlimited" in low or "uncapped" in low:
        reasons.append("Unlimited or uncapped liability exposure.")
    if "unilateral" in low or "sole discretion" in low:
        reasons.append("Unilateral right creating potential imbalance.")
    if not reasons:
        reasons.append("Material risk/liability exposure term requiring lawyer review.")
    return " ".join(reasons)


def _dedupe_items(items: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    """Remove duplicate clause passages preserving first-seen order."""
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    removed = 0
    for item in items:
        key = _norm_for_match(str(item.get("text", "")))
        if not key or key in seen:
            removed += 1
            continue
        seen.add(key)
        unique.append(item)
    return unique, removed


def is_grounded_in_source(passage: str, source_text: str) -> bool:
    """Verify an extracted passage faithfully appears in the source contract."""
    norm_p = _norm_for_match(passage)
    norm_s = _norm_for_match(source_text)
    if not norm_p or len(norm_p) < 12:
        return False
    if norm_p in norm_s:
        return True
    # Strict token-containment fallback for minor LLM punctuation variance.
    p_tokens = norm_p.split()
    s_tokens = set(norm_s.split())
    if len(p_tokens) < 5:
        return False
    return (sum(1 for t in p_tokens if t in s_tokens) / len(p_tokens)) >= 0.90


def extract_baseline_contract(contract: PreparedContract) -> dict[str, Any]:
    """Extract all 6 categories deterministically using section + keyword features."""
    t0 = time.perf_counter()
    extractions: dict[str, list[dict[str, Any]]] = {}
    status_map: dict[str, str] = {}
    duplicates_removed = 0

    for category in SIX_CATEGORIES:
        rule = BASELINE_RULES[category]
        matches: list[dict[str, Any]] = []
        for section in contract.sections:
            heading_low = section.section_heading.lower()
            body_low = section.body_text.lower()
            if any(ex in heading_low for ex in rule["exclude_headings"]):
                continue
            score = 0.0
            matched_features: list[str] = []
            for h_term in rule["heading_terms"]:
                if h_term in heading_low:
                    score += 2.0
                    matched_features.append(f"heading:{h_term}")
            for p_term in rule["phrase_terms"]:
                if p_term in body_low:
                    score += 1.0
                    matched_features.append(f"phrase:{p_term}")
            if score >= rule["min_score"]:
                confidence = round(min(score / 4.0, 1.0), 2)
                entry: dict[str, Any] = {
                    "contract_id": contract.contract_id,
                    "category": category,
                    "text": section.body_text,
                    "source_section": section.section_heading,
                    "page_number": section.page_number,
                    "source_reference": section.source_reference,
                    "extraction_status": "found",
                    "confidence": confidence,
                    "matched_features": matched_features,
                }
                if category == "risk_flag":
                    entry["why_flagged"] = _risk_rationale(section.body_text)
                    entry["review_notice"] = (
                        "Automated extraction flag — requires professional legal review."
                    )
                matches.append(entry)
        deduped, removed = _dedupe_items(matches)
        duplicates_removed += removed
        extractions[category] = deduped
        status_map[category] = "found" if deduped else "not_found"

    elapsed = round(time.perf_counter() - t0, 4)
    return {
        "contract_id": contract.contract_id,
        "split": contract.split,
        "method": "baseline_hybrid_rules",
        "model": "python_rule_keyword_hybrid_v1",
        "elapsed_seconds": elapsed,
        "duplicates_removed": duplicates_removed,
        "extraction_status": status_map,
        "extractions": extractions,
    }


def parse_llm_json_response(
    raw_response: str,
) -> tuple[list[dict[str, Any]] | None, str]:
    """Parse strict JSON {'clauses': [...]} safely, stripping optional code fences."""
    text = (raw_response or "").strip()
    if not text:
        return None, "empty_response"
    fence_match = re.search(
        r"```(?:json)?\s*(.*?)\s*```", text, flags=re.DOTALL | re.IGNORECASE
    )
    candidate = fence_match.group(1).strip() if fence_match else text
    if not candidate.startswith("{"):
        brace_start = candidate.find("{")
        brace_end = candidate.rfind("}")
        if brace_start != -1 and brace_end > brace_start:
            candidate = candidate[brace_start : brace_end + 1]
    try:
        payload = json.loads(candidate)
    except ValueError:
        return None, "invalid_json"
    if not isinstance(payload, dict) or not isinstance(payload.get("clauses"), list):
        return None, "invalid_schema"
    return [item for item in payload["clauses"] if isinstance(item, dict)], "ok"


def _find_matching_section(
    passage: str, contract: PreparedContract
) -> ContractSection | None:
    """Locate the actual contract section containing an LLM-extracted passage."""
    norm_p = _norm_for_match(passage)
    for section in contract.sections:
        if norm_p and norm_p in _norm_for_match(section.body_text):
            return section
    return None


def extract_ollama_contract(
    contract: PreparedContract,
    client: OllamaClient,
    model: str = "llama3.2:3b",
    prompts_dir: Path = WEEK4_PROMPTS_DIR,
    num_predict: int = 256,
) -> dict[str, Any]:
    """Extract all 6 categories from one contract using local Ollama JSON prompts."""
    t0 = time.perf_counter()
    extractions: dict[str, list[dict[str, Any]]] = {}
    status_map: dict[str, str] = {}
    call_log: list[dict[str, Any]] = []
    rejected_ungrounded = 0
    duplicates_removed = 0

    for category in SIX_CATEGORIES:
        prompt_path = prompts_dir / f"{category}.txt"
        prompt = prompt_path.read_text(encoding="utf-8").replace(
            "{text}", contract.normalized_text
        )
        c_start = time.perf_counter()
        try:
            raw_reply = client.generate(
                model=model,
                prompt=prompt,
                temperature=0.0,
                num_predict=num_predict,
            )
            truncated = bool(client.last_truncated)
            done_reason = client.last_done_reason
        except OllamaError as exc:
            c_elapsed = round(time.perf_counter() - c_start, 2)
            logger.warning(
                "Ollama extraction failed for %s / %s: %s",
                contract.contract_id,
                category,
                exc,
            )
            extractions[category] = []
            status_map[category] = "error"
            call_log.append(
                {
                    "category": category,
                    "elapsed_seconds": c_elapsed,
                    "status": "ollama_error",
                    "error": str(exc),
                }
            )
            continue

        c_elapsed = round(time.perf_counter() - c_start, 2)
        parsed_items, parse_status = parse_llm_json_response(raw_reply)
        if parsed_items is None:
            extractions[category] = []
            status_map[category] = parse_status
            call_log.append(
                {
                    "category": category,
                    "elapsed_seconds": c_elapsed,
                    "status": parse_status,
                    "truncated": truncated,
                    "done_reason": done_reason,
                    "raw_preview": raw_reply[:160],
                }
            )
            continue

        grounded_items: list[dict[str, Any]] = []
        for item in parsed_items:
            passage = str(item.get("text", "")).strip()
            if not is_grounded_in_source(passage, contract.normalized_text):
                rejected_ungrounded += 1
                continue
            matched_sec = _find_matching_section(passage, contract)
            sec_heading = (
                matched_sec.section_heading
                if matched_sec is not None
                else str(item.get("source_section", "Unresolved section")).strip()
            )
            src_ref = (
                matched_sec.source_reference
                if matched_sec is not None
                else f"{contract.contract_id} :: {sec_heading}"
            )
            conf_raw = item.get("confidence")
            conf = float(conf_raw) if isinstance(conf_raw, (int, float)) else None
            entry: dict[str, Any] = {
                "contract_id": contract.contract_id,
                "category": category,
                "text": passage,
                "source_section": sec_heading,
                "page_number": None,
                "source_reference": src_ref,
                "extraction_status": "found",
                "confidence": (
                    round(max(0.0, min(1.0, conf)), 2) if conf is not None else None
                ),
            }
            if category == "risk_flag":
                entry["why_flagged"] = str(
                    item.get("why_flagged") or _risk_rationale(passage)
                ).strip()
                entry["review_notice"] = (
                    "Automated extraction flag — requires professional legal review."
                )
            grounded_items.append(entry)

        deduped, removed = _dedupe_items(grounded_items)
        duplicates_removed += removed
        extractions[category] = deduped
        status_map[category] = "found" if deduped else "not_found"
        call_log.append(
            {
                "category": category,
                "elapsed_seconds": c_elapsed,
                "status": "ok" if not truncated else "truncated",
                "truncated": truncated,
                "done_reason": done_reason,
                "found_count": len(deduped),
            }
        )

    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "contract_id": contract.contract_id,
        "split": contract.split,
        "method": f"ollama_{model}",
        "model": model,
        "elapsed_seconds": elapsed,
        "duplicates_removed": duplicates_removed,
        "rejected_ungrounded": rejected_ungrounded,
        "extraction_status": status_map,
        "call_log": call_log,
        "extractions": extractions,
    }
