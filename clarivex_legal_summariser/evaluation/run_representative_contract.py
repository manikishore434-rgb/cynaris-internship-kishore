"""Run the real local Ollama pipeline on a realistic anonymized multi-page commercial contract."""

import json
import os
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymupdf

from modules.ollama_client import OllamaClient
from modules.report_generator import generate_markdown_report
from modules.summariser import analyse_contract_path

# Realistic, anonymized, non-confidential commercial SaaS & Advisory Agreement
# modelled on standard public commercial contract structure (no client data).
REPRESENTATIVE_PAGES = [
    (
        "ANONYMIZED REPRESENTATIVE COMMERCIAL CONTRACT (NON-CONFIDENTIAL)\n"
        "Source: Original anonymized drafting based on standard public commercial MSA structure.\n\n"
        "ENTERPRISE SOFTWARE AND ADVISORY SERVICES AGREEMENT\n\n"
        "This Agreement ('Agreement') is made effective as of 01 April 2026 ('Effective Date') "
        "by and between:\n"
        "(1) Deccan Logistics Holdings Pvt. Ltd., a company incorporated under the Companies Act, 2013, "
        "having its registered office at Mumbai, Maharashtra ('Customer'); and\n"
        "(2) Crestline Analytics Solutions LLP, a limited liability partnership having its office "
        "at Bengaluru, Karnataka ('Provider').\n\n"
        "1. PURPOSE AND SCOPE\n"
        "Provider shall configure, deploy, and support an on-premise fleet-reporting software suite "
        "and provide quarterly advisory reviews for Customer's internal logistics operations. "
        "No Customer operational data shall be transmitted to any external cloud service.\n\n"
        "2. COMMERCIAL TERMS AND FEES\n"
        "Customer shall pay Provider an annual platform fee of INR 18,00,000 payable in four equal "
        "quarterly instalments of INR 4,50,000 each, plus applicable GST. Initial implementation "
        "services are billed as a one-time fixed fee of INR 3,00,000 upon milestone sign-off."
    ),
    (
        "3. DEFINITIONS AND INTERPRETATION\n"
        "'Confidential Information' means any non-public technical, commercial, pricing, or "
        "operational information disclosed by either party in written or electronic form. "
        "'Business Day' means any day other than Saturday, Sunday, or a public holiday in Mumbai.\n\n"
        "4. PROVIDER OBLIGATIONS AND SERVICE LEVELS\n"
        "4.1 Deployment: Provider shall complete installation and user acceptance testing within "
        "45 calendar days from the Effective Date.\n"
        "4.2 Support: Provider shall maintain telephone and email technical support from 09:00 to "
        "19:00 IST on Business Days, targeting 99.5% software availability measured monthly.\n"
        "4.3 Reporting: Provider shall deliver written performance and incident summary reports "
        "to Customer no later than the 5th Business Day of each calendar month.\n"
        "4.4 Security: Provider personnel shall adhere to Customer's written on-site security policy."
    ),
    (
        "5. CUSTOMER OBLIGATIONS\n"
        "5.1 Access and Hardware: Customer shall provision compliant local server hardware and "
        "facility access within 10 Business Days following the Effective Date.\n"
        "5.2 Payment: Customer shall pay all undisputed invoices within 30 calendar days from the "
        "date of invoice receipt via NEFT/RTGS transfer.\n"
        "5.3 Cooperation: Customer shall nominate one authorised project manager to provide timely "
        "feedback, review deliverables within 7 Business Days, and approve milestone certificates.\n"
        "5.4 Lawful Use: Customer shall use the software solely for its internal business operations "
        "and shall not sublicense, reverse-engineer, or redistribute the software to third parties."
    ),
    (
        "6. TERM AND RENEWAL\n"
        "6.1 Initial Term: This Agreement commences on the Effective Date and remains in force for "
        "an initial term of 24 months.\n"
        "6.2 Automatic Renewal: Upon expiration of the Initial Term, this Agreement shall automatically "
        "renew for successive 12-month renewal terms unless either party delivers written notice of "
        "non-renewal at least 60 calendar days prior to the end of the then-current term.\n"
        "6.3 Renewal Pricing: Provider may adjust annual platform fees upon any renewal term by up "
        "to 8% above the preceding term's fee, provided written notice of the revised fee is given "
        "at least 90 calendar days before renewal. If Customer objects in writing, the Agreement "
        "expires cleanly at the end of the current term.\n\n"
        "7. TERMINATION\n"
        "7.1 Termination for Cause: Either party may terminate this Agreement if the other party "
        "commits a material breach and fails to cure such breach within 30 calendar days after "
        "receiving written notice specifying the breach.\n"
        "7.2 Termination for Insolvency: Either party may terminate immediately upon written notice "
        "if the other party enters liquidation, insolvency proceedings, or ceases carrying on business.\n"
        "7.3 Termination for Convenience: Customer may terminate this Agreement for convenience upon "
        "90 calendar days' prior written notice, subject to payment of an early exit fee equal to "
        "25% of the remaining unpaid fee for the then-current term.\n"
        "7.4 Post-Termination Duties: Within 15 calendar days after termination or expiry, Provider "
        "shall export and return all Customer data in standard CSV format and certify permanent deletion "
        "of any temporary working copies. Accrued payment obligations survive termination."
    ),
    (
        "8. PENALTIES, LIQUIDATED DAMAGES AND LATE PAYMENT CHARGES\n"
        "8.1 Delivery Delay Damages: If Provider fails to complete deployment within 45 calendar days "
        "due to reasons attributable to Provider, Provider shall pay liquidated damages of 0.5% of "
        "the implementation fee (INR 1,500) per day of delay, capped at 10% of the implementation fee "
        "(INR 30,000).\n"
        "8.2 Service Credits: If monthly software availability falls below 99.5%, Customer is entitled "
        "to a service credit of 5% of the applicable monthly pro-rata platform fee for each full 1% "
        "shortfall, capped at 15% of the quarterly fee.\n"
        "8.3 Late Payment Interest: Undisputed amounts remaining unpaid past the 30-day due date shall "
        "accrue simple interest at 1.5% per month (or the maximum rate permitted by law, if lower) "
        "until paid in full.\n"
        "8.4 Breach Compensation: Nothing in Section 8.1 or 8.2 excludes claims for wilful misconduct "
        "or breach of confidentiality."
    ),
    (
        "9. LIABILITY, INDEMNITY, IP AND GOVERNING LAW\n"
        "9.1 Limitation of Liability: Except for breaches of confidentiality, third-party IP claims, "
        "and wilful misconduct, each party's aggregate liability shall not exceed total fees paid "
        "during the preceding 12 months. However, Provider bears uncapped liability for any indirect, "
        "special, or consequential loss alleged to arise from deployment defects.\n"
        "9.2 Unilateral Scope Changes: Customer may request additional custom reports or integrations "
        "at any time, and Provider shall implement reasonable additions without additional fee.\n"
        "9.3 Intellectual Property: Provider retains ownership of the pre-existing core platform. "
        "All custom scripts or templates created during engagement transfer solely to Customer upon "
        "payment without additional royalty.\n"
        "9.4 Confidentiality Survival: Confidentiality obligations survive expiry or termination "
        "for 3 years.\n"
        "9.5 Governing Law and Disputes: This Agreement is governed by the laws of India. Any dispute "
        "shall be subject to the exclusive jurisdiction of the courts at Mumbai, Maharashtra. "
        "No formal arbitration clause or escalation timeline is included."
    ),
]


def build_pdf(pdf_path: Path) -> None:
    """Create the anonymized representative commercial contract PDF."""
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open() as doc:
        for text in REPRESENTATIVE_PAGES:
            page = doc.new_page()
            page.insert_textbox(pymupdf.Rect(50, 52, 545, 785), text, fontsize=10.2)
        doc.save(pdf_path)


def main() -> None:
    """Run the full real Ollama pipeline on the representative 6-page contract."""
    temp_root = Path(
        os.environ.get("CLARIVEX_TEST_DIR", PROJECT_ROOT / "data" / "representative")
    )
    pdf_path = temp_root / "representative_commercial_msa.pdf"
    build_pdf(pdf_path)

    class BoundedOllamaClient(OllamaClient):
        """Local Ollama client with bounded output tokens for CPU efficiency."""

        def generate(
            self,
            model: str,
            prompt: str,
            temperature: float = 0.1,
            num_predict: int | None = 384,
        ) -> str:
            return super().generate(
                model=model,
                prompt=prompt,
                temperature=temperature,
                num_predict=num_predict,
            )

    client = BoundedOllamaClient(timeout_seconds=300)
    print(f"Ollama available={client.is_available()} models={client.list_models()}")

    t0 = time.perf_counter()
    result = analyse_contract_path(
        pdf_path=pdf_path,
        model="llama3.2:3b",
        client=client,
        # Force 2 overlapping chunks so multi-chunk consolidation runs live.
        chunk_chars=4200,
        overlap_chars=400,
        progress_callback=lambda msg, frac: print(f"[{frac*100:3.0f}%] {msg}"),
    )
    elapsed = round(time.perf_counter() - t0, 2)

    out_dir = PROJECT_ROOT / "evaluation" / "actual_outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    md_text = generate_markdown_report(result)
    md_path = out_dir / "representative_commercial_msa_analysis.md"
    md_path.write_text(md_text, encoding="utf-8")

    meta_path = out_dir / "representative_run_metadata.json"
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
                "elapsed_seconds": elapsed,
                "prompts_version": "post-grounding-refinement",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"DONE in {elapsed}s | chunks={result.chunk_count} | saved={md_path}")


if __name__ == "__main__":
    main()
