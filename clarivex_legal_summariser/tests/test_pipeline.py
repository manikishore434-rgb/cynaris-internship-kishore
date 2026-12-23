"""Automated unit and mock-integration tests for the Clarivex Week 3 pipeline.

Note: Tests in this file are strictly AUTOMATED or MOCK-BASED.
They do NOT claim real local LLM accuracy or lawyer validation.
"""

import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pymupdf
import requests

from evaluation.evaluate_outputs import check_clause_coverage, evaluate_lawyer_ratings
from modules.clause_extractor import (
    NOT_FOUND_TEXT,
    extract_category_across_chunks,
    strip_contradictory_not_found,
)
from modules.ollama_client import OllamaClient, OllamaError
from modules.pdf_extractor import extract_pdf_from_bytes, extract_pdf_from_path
from modules.report_generator import REPORT_ORDER, save_reports
from modules.risk_analyser import LEGAL_REVIEW_LABEL, analyse_risks_across_chunks
from modules.summariser import analyse_contract_path
from modules.text_chunker import TextChunk, chunk_pages
from modules.text_preprocessor import CleanedPage, preprocess_document


class _FakeResponse:
    """Minimal stand-in for requests.Response used in client error-handling tests."""

    def __init__(
        self, status_code: int, payload: object, raise_json: bool = False
    ) -> None:
        self.status_code = status_code
        self._payload = payload
        self._raise_json = raise_json

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def json(self) -> object:
        if self._raise_json:
            raise ValueError("Invalid JSON")
        return self._payload


class _MockPipelineClient(OllamaClient):
    """Deterministic mock Ollama client for orchestration tests only."""

    def __init__(self, fail_chunk_once: bool = False) -> None:
        super().__init__()
        self.fail_chunk_once = fail_chunk_once
        self._failed_once = False
        self.calls = 0

    def is_available(self) -> bool:
        return True

    def list_models(self) -> list[str]:
        return ["mock-model:latest"]

    def generate(self, model: str, prompt: str, temperature: float = 0.1) -> str:
        self.calls += 1
        if self.fail_chunk_once and not self._failed_once:
            self._failed_once = True
            raise OllamaError("Simulated transient chunk timeout")
        if "consolidating extracted legal findings" in prompt.lower():
            pages = sorted(set(re.findall(r"\[Page \d+\]", prompt)))
            return f"Consolidated output {' '.join(pages)}"
        if "consolidate the following ai-flagged" in prompt.lower():
            pages = sorted(set(re.findall(r"\[Page \d+\]", prompt)))
            return f"{LEGAL_REVIEW_LABEL} Combined risk {' '.join(pages)}"
        if "Executive Summary" in prompt:
            return "Summary between Party A and Party B [Page 1]."
        if "Party-wise Obligations" in prompt:
            return "Party B delivers monthly reports [Page 2]."
        if "Termination Clauses" in prompt:
            return "30 days termination notice [Page 3]."
        if "Penalty Clauses" in prompt:
            return NOT_FOUND_TEXT
        if "Renewal Terms" in prompt:
            return NOT_FOUND_TEXT
        if "Flagged Risk Clauses" in prompt:
            return f"{LEGAL_REVIEW_LABEL} Uncapped liability clause [Page 3]."
        return NOT_FOUND_TEXT


class AutomatedPipelineTests(unittest.TestCase):
    """Automated tests covering PDF handling, cleaning, chunking, and guards."""

    def test_invalid_and_empty_pdf_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bad_ext = Path(td) / "notes.txt"
            bad_ext.write_text("not a pdf", encoding="utf-8")
            with self.assertRaises(ValueError):
                extract_pdf_from_path(bad_ext)

            empty_pdf = Path(td) / "empty.pdf"
            empty_pdf.write_bytes(b"")
            with self.assertRaises(ValueError):
                extract_pdf_from_path(empty_pdf)

            fake_header = Path(td) / "fake.pdf"
            fake_header.write_bytes(b"NOT_A_PDF_HEADER")
            with self.assertRaises(ValueError):
                extract_pdf_from_path(fake_header)

        with self.assertRaises(ValueError):
            extract_pdf_from_bytes(b"", "blank.pdf")

    def test_scanned_pdf_detected_and_large_pdf_chunked(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            scan_pdf = Path(td) / "scan.pdf"
            with pymupdf.open() as doc:
                doc.new_page()
                doc.new_page()
                doc.save(scan_pdf)
            scan_ext = extract_pdf_from_path(scan_pdf)
            self.assertTrue(scan_ext.is_likely_scanned)

            large_pdf = Path(td) / "large_60p.pdf"
            with pymupdf.open() as doc:
                for i in range(1, 61):
                    page = doc.new_page()
                    if i == 10:
                        continue
                    text = (
                        "REPEATED HEADER LINE\n"
                        f"Section {i}. Termi-\nnation clause text on page {i}. "
                        + ("Vendor delivers agreed services under Schedule A. " * 14)
                    )
                    page.insert_textbox(
                        pymupdf.Rect(50, 50, 545, 780), text, fontsize=10
                    )
                doc.save(large_pdf)
            ext = extract_pdf_from_path(large_pdf)
            self.assertEqual(ext.page_count, 60)
            self.assertIn(10, ext.empty_pages)
            self.assertFalse(ext.is_likely_scanned)

            cleaned = preprocess_document(ext)
            self.assertNotIn("REPEATED HEADER LINE", cleaned[0].text)
            self.assertIn("Termination", cleaned[0].text)

            chunks = chunk_pages(cleaned, chunk_chars=6000, overlap_chars=600)
            self.assertGreater(len(chunks), 5)
            self.assertEqual(chunks[0].chunk_id, 1)
            self.assertEqual(chunks[-1].end_page, 60)

    def test_oversized_single_page_has_no_duplicate_page_tag(self) -> None:
        long_page = CleanedPage(page_number=7, text="Clause sentence. " * 400)
        chunks = chunk_pages([long_page], chunk_chars=1500, overlap_chars=150)
        self.assertGreaterEqual(len(chunks), 2)
        for chunk in chunks:
            self.assertNotIn("[Page 7]\n[Page 7]", chunk.text)
            self.assertNotIn("[Page 7] [Page 7]", chunk.text)

    def test_ollama_client_rejects_cloud_urls_and_handles_errors(self) -> None:
        with self.assertRaises(ValueError):
            OllamaClient(base_url="https://api.openai.com/v1")

        client = OllamaClient()
        with patch("modules.ollama_client.requests.post", side_effect=requests.Timeout):
            with self.assertRaises(OllamaError):
                client.generate("llama3.2:3b", "hi")

        with patch(
            "modules.ollama_client.requests.post",
            side_effect=requests.ConnectionError("refused"),
        ):
            with self.assertRaises(OllamaError):
                client.generate("llama3.2:3b", "hi")

        with patch(
            "modules.ollama_client.requests.post",
            return_value=_FakeResponse(200, {}, raise_json=True),
        ):
            with self.assertRaises(OllamaError):
                client.generate("llama3.2:3b", "hi")

        with patch(
            "modules.ollama_client.requests.post",
            return_value=_FakeResponse(200, {"response": "   "}),
        ):
            with self.assertRaises(OllamaError):
                client.generate("llama3.2:3b", "hi")

        with patch(
            "modules.ollama_client.requests.post",
            return_value=_FakeResponse(
                200, {"response": "Partial text...", "done_reason": "length"}
            ),
        ):
            out = client.generate("llama3.2:3b", "hi", num_predict=10)
            self.assertEqual(out, "Partial text...")
            self.assertTrue(client.last_truncated)

    def test_strip_contradictory_not_found_preserves_real_absent(self) -> None:
        self.assertEqual(strip_contradictory_not_found(NOT_FOUND_TEXT), NOT_FOUND_TEXT)
        mixed = (
            "1. Liquidated damages: 0.5% per day [Page 5].\n\n"
            "### Not Found in the Contract\n- Late payment charges\n- Penalties\n"
        )
        cleaned = strip_contradictory_not_found(mixed)
        self.assertIn("Liquidated damages", cleaned)
        self.assertNotIn("Not Found in the Contract", cleaned)


class MockIntegrationTests(unittest.TestCase):
    """Mock-Ollama integration tests (verify orchestration only, not LLM accuracy)."""

    def test_unavailable_ollama_and_missing_model_fail_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            pdf = Path(td) / "tiny.pdf"
            with pymupdf.open() as doc:
                p = doc.new_page()
                p.insert_textbox(
                    pymupdf.Rect(50, 50, 545, 780),
                    "Simple service agreement between Acme and Beta for testing purposes.",
                )
                doc.save(pdf)

            offline_client = OllamaClient()
            with patch.object(offline_client, "is_available", return_value=False):
                with self.assertRaises(OllamaError):
                    analyse_contract_path(pdf, "llama3.2:3b", client=offline_client)

            wrong_model_client = _MockPipelineClient()
            with self.assertRaises(OllamaError):
                analyse_contract_path(pdf, "nonexistent:99b", client=wrong_model_client)

    def test_partial_chunk_failure_handled_and_all_failed_raises(self) -> None:
        chunks = [
            TextChunk(
                chunk_id=1,
                start_page=1,
                end_page=1,
                text="[Page 1]\nText A",
                char_count=15,
            ),
            TextChunk(
                chunk_id=2,
                start_page=2,
                end_page=2,
                text="[Page 2]\nText B",
                char_count=15,
            ),
        ]
        # Partial failure: chunk 1 fails, chunk 2 succeeds -> warning note appended
        partial_client = _MockPipelineClient(fail_chunk_once=True)
        out = extract_category_across_chunks(
            partial_client, "mock-model:latest", chunks, "executive_summary"
        )
        self.assertIn("Partial Processing Warning", out)
        self.assertIn("[Page 1]", out)

        # Total failure: all chunks fail -> raises OllamaError loudly
        class _AllFailClient(_MockPipelineClient):
            def generate(
                self, model: str, prompt: str, temperature: float = 0.1
            ) -> str:
                raise OllamaError("down")

        with self.assertRaises(OllamaError):
            extract_category_across_chunks(
                _AllFailClient(), "mock-model:latest", chunks, "termination"
            )
        with self.assertRaises(OllamaError):
            analyse_risks_across_chunks(_AllFailClient(), "mock-model:latest", chunks)

    def test_mock_end_to_end_pipeline_and_reports(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            pdf = Path(td) / "mock_contract.pdf"
            with pymupdf.open() as doc:
                for page_text in (
                    "Agreement between Party A and Party B effective Jan 2026.",
                    "Party B shall submit monthly status reports.",
                    "Either party may terminate with 30 days written notice.",
                ):
                    p = doc.new_page()
                    p.insert_textbox(pymupdf.Rect(50, 50, 545, 780), page_text)
                doc.save(pdf)

            mock_client = _MockPipelineClient()
            result = analyse_contract_path(
                pdf_path=pdf,
                model="mock-model:latest",
                client=mock_client,
                chunk_chars=200,
                overlap_chars=30,
            )
            self.assertEqual(tuple(result.sections.keys()), REPORT_ORDER)
            self.assertIn("[Page 1]", result.sections["Executive Summary"])
            self.assertEqual(result.sections["Penalty Clauses"], NOT_FOUND_TEXT)
            self.assertEqual(result.sections["Renewal Terms"], NOT_FOUND_TEXT)
            self.assertIn(LEGAL_REVIEW_LABEL, result.sections["Flagged Risk Clauses"])

            md_path, pdf_out = save_reports(result, Path(td) / "out")
            self.assertTrue(md_path.exists())
            self.assertTrue(pdf_out.exists())
            with pymupdf.open(pdf_out) as rdoc:
                text = "\n".join(pg.get_text("text") for pg in rdoc)
            self.assertIn(NOT_FOUND_TEXT, text)

            cov = check_clause_coverage(result.sections)
            self.assertEqual(int(cov["found_in_contract"].sum()), 4)

            ratings_csv = Path(td) / "ratings.csv"
            ratings_csv.write_text(
                "contract_id,lawyer_id,category,score\n"
                "C1,L1,Executive Summary,4\n"
                "C1,L2,Executive Summary,5\n",
                encoding="utf-8",
            )
            scored = evaluate_lawyer_ratings(ratings_csv)
            self.assertAlmostEqual(float(scored["mean_score"].iloc[0]), 4.5)


if __name__ == "__main__":
    unittest.main()
