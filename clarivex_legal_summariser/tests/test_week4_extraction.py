"""Unit and mock tests for Week 4 six-category extraction pipeline.

Mock tests below strictly verify orchestration/JSON validation only and are
NEVER reported as real local Ollama evaluation results.
"""

import unittest
from pathlib import Path

from modules.ollama_client import OllamaClient, OllamaError
from modules.week4_extraction import (
    DEFAULT_RAW_DIR,
    SIX_CATEGORIES,
    ContractSection,
    PreparedContract,
    extract_baseline_contract,
    extract_ollama_contract,
    is_grounded_in_source,
    load_contracts,
    parse_llm_json_response,
)


class _MockJsonOllamaClient(OllamaClient):
    """Deterministic mock client for JSON parsing, error, and grounding tests."""

    def __init__(self, reply_map: dict[str, str | Exception]) -> None:
        super().__init__()
        self._reply_map = reply_map

    def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.0,
        num_predict: int | None = None,
    ) -> str:
        for key, value in self._reply_map.items():
            if key in prompt:
                if isinstance(value, Exception):
                    raise value
                return value
        return '{"clauses": []}'


def _make_sample_contract(
    text: str, section_heading: str = "2. Obligations Provider"
) -> PreparedContract:
    return PreparedContract(
        contract_id="sample_test.md",
        title="Sample",
        split="development",
        raw_text=text,
        normalized_text=text,
        sections=[
            ContractSection(
                section_heading=section_heading,
                section_number="2",
                body_text=text,
                source_reference=f"sample_test.md :: ## {section_heading}",
                page_number=None,
            )
        ],
    )


class Week4ExtractionTests(unittest.TestCase):
    """Verify baseline rules, JSON validation, grounding, and error handling."""

    def test_baseline_extracts_all_six_categories_with_traceability(self) -> None:
        contracts = load_contracts(DEFAULT_RAW_DIR)
        self.assertEqual(len(contracts), 5)
        result = extract_baseline_contract(contracts[0])
        self.assertEqual(tuple(result["extractions"].keys()), SIX_CATEGORIES)
        for cat in SIX_CATEGORIES:
            self.assertEqual(result["extraction_status"][cat], "found")
            self.assertGreaterEqual(len(result["extractions"][cat]), 1)
            item = result["extractions"][cat][0]
            self.assertEqual(item["contract_id"], contracts[0].contract_id)
            self.assertEqual(item["category"], cat)
            self.assertIsNone(item["page_number"])
            self.assertIn(":: ##", item["source_reference"])
        risk = result["extractions"]["risk_flag"][0]
        self.assertIn("why_flagged", risk)

    def test_missing_clause_and_multiple_clauses_handled(self) -> None:
        c = PreparedContract(
            contract_id="multi.md",
            title="Multi",
            split="development",
            raw_text="Multi",
            normalized_text="Multi",
            sections=[
                ContractSection(
                    section_heading="2. Termination",
                    section_number="2",
                    body_text="Either party may terminate with 30 days written notice.",
                    source_reference="multi.md :: ## 2. Termination",
                ),
                ContractSection(
                    section_heading="4. Termination for Breach",
                    section_number="4",
                    body_text="Either party may terminate immediately for material breach not cured in 15 days.",
                    source_reference="multi.md :: ## 4. Termination for Breach",
                ),
                ContractSection(
                    section_heading="6. Termination Duplicate",
                    section_number="6",
                    body_text="Either party may terminate with 30 days written notice.",
                    source_reference="multi.md :: ## 6. Termination Duplicate",
                ),
            ],
        )
        res = extract_baseline_contract(c)
        self.assertEqual(len(res["extractions"]["termination"]), 2)
        self.assertEqual(res["duplicates_removed"], 1)
        self.assertEqual(res["extraction_status"]["penalty"], "not_found")
        self.assertEqual(res["extractions"]["penalty"], [])

    def test_parse_llm_json_variants_and_errors(self) -> None:
        items, st = parse_llm_json_response('{"clauses": [{"text": "abc"}]}')
        self.assertEqual(st, "ok")
        self.assertEqual(len(items or []), 1)

        items_fenced, st_f = parse_llm_json_response(
            '```json\n{"clauses": [{"text": "xyz"}]}\n```'
        )
        self.assertEqual(st_f, "ok")
        self.assertEqual(len(items_fenced or []), 1)

        self.assertEqual(parse_llm_json_response(""), (None, "empty_response"))
        self.assertEqual(
            parse_llm_json_response("not json at all"), (None, "invalid_json")
        )
        self.assertEqual(
            parse_llm_json_response('{"wrong": 1}'), (None, "invalid_schema")
        )

    def test_grounding_rejects_hallucinated_passages_and_errors_safe(self) -> None:
        src = "Beta1 LLP shall deliver software services and assign qualified staff monthly."
        self.assertTrue(is_grounded_in_source(src, src))
        self.assertFalse(
            is_grounded_in_source("Penalty is INR 50,00,000 for late delivery.", src)
        )

        contract = _make_sample_contract(src)
        mock_client = _MockJsonOllamaClient(
            {
                "provider obligations": (
                    '{"clauses": ['
                    '{"source_section": "2. Obligations Provider", '
                    '"text": "Beta1 LLP shall deliver software services and assign qualified staff monthly.", "confidence": 0.9},'
                    '{"source_section": "Fake", '
                    '"text": "Invented hallucinated clause that never appears in source text.", "confidence": 0.8}'
                    "]}"
                ),
                "client obligations": "",
                "termination clauses": "malformed {json",
                "penalty clauses": OllamaError("timeout"),
            }
        )
        res = extract_ollama_contract(contract, client=mock_client, model="mock:test")
        self.assertEqual(len(res["extractions"]["obligations_provider"]), 1)
        self.assertEqual(res["rejected_ungrounded"], 1)
        self.assertEqual(
            res["extraction_status"]["obligations_client"], "empty_response"
        )
        self.assertEqual(res["extraction_status"]["termination"], "invalid_json")
        self.assertEqual(res["extraction_status"]["penalty"], "error")
        self.assertEqual(res["extraction_status"]["renewal"], "not_found")


if __name__ == "__main__":
    unittest.main()
