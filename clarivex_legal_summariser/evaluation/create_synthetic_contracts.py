"""Generate clearly labelled synthetic non-confidential contract PDFs for Week 3 testing."""

from pathlib import Path

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SYNTHETIC_DIR = PROJECT_ROOT / "data" / "synthetic"

DEV_PAGES = [
    (
        "SYNTHETIC TEST CONTRACT (NON-CONFIDENTIAL) - DEVELOPMENT SET\n"
        "MASTER SERVICES AGREEMENT\n\n"
        "This Agreement is entered into on 15 January 2026 (the 'Effective Date') "
        "between Meridian Retail Pvt. Ltd. ('Client') and Northstar Tech Solutions LLP "
        "('Vendor').\n\n"
        "1. PURPOSE AND COMMERCIAL TERMS\n"
        "Vendor shall develop and maintain an offline desktop analytics utility for "
        "Client's internal operations. Client shall pay Vendor a fixed fee of "
        "INR 4,50,000 per quarter for the services described in this Agreement. "
        "This document is a synthetic fixture prepared solely for software testing."
    ),
    (
        "2. PARTY-WISE OBLIGATIONS\n\n"
        "2.1 Vendor Obligations\n"
        "- Deliver the offline desktop analytics software and user documentation.\n"
        "- Submit written monthly status reports by the 5th business day of each month.\n"
        "- Provide technical support targeting 99.5% application availability during business hours.\n\n"
        "2.2 Client Obligations\n"
        "- Supply sanitised sample datasets within 10 business days of request.\n"
        "- Pay undisputed quarterly invoices within 30 days of invoice receipt.\n"
        "- Designate one project coordinator to approve milestones."
    ),
    (
        "3. TERMINATION CLAUSES\n\n"
        "3.1 Termination for Cause\n"
        "Either party may terminate this Agreement for material breach upon 30 days "
        "written notice, provided the breaching party fails to cure the breach within "
        "a 15-day cure period.\n\n"
        "3.2 Termination for Convenience\n"
        "Client may terminate this Agreement for convenience upon 60 days prior written notice.\n\n"
        "3.3 Consequences of Termination\n"
        "Upon termination, Vendor shall return or permanently delete all Client datasets "
        "within 10 calendar days, and Client shall pay all fees accrued up to the termination date."
    ),
    (
        "4. RENEWAL TERMS\n"
        "The initial term of this Agreement is 12 months from the Effective Date. "
        "This Agreement shall automatically renew for successive 12-month periods unless "
        "either party issues written notice of non-renewal at least 45 days before the "
        "end of the then-current term. Fees on renewal may be reviewed by mutual written agreement.\n\n"
        "5. LIABILITY AND SCOPE PROVISIONS\n"
        "Vendor assumes uncapped liability for all indirect, special, and consequential "
        "damages arising out of or relating to this Agreement. Client may unilaterally "
        "modify the service scope at any time without additional fees or written change order."
    ),
]

HELDOUT_PAGES = [
    (
        "SYNTHETIC TEST CONTRACT (NON-CONFIDENTIAL) - HELD-OUT EVALUATION SET\n"
        "EQUIPMENT SUPPLY AGREEMENT\n\n"
        "This Equipment Supply Agreement is executed on 01 March 2026 between "
        "Kaveri Manufacturing Ltd. ('Buyer') and Zenith Precision Instruments Pvt. Ltd. "
        "('Supplier').\n\n"
        "1. PURPOSE AND CONTRACT VALUE\n"
        "Supplier agrees to manufacture, calibrate, and deliver 20 industrial sensor units "
        "to Buyer's Pune facility for a total fixed contract value of INR 12,00,000. "
        "This document is a synthetic fixture prepared solely for independent evaluation."
    ),
    (
        "2. PARTY-WISE OBLIGATIONS\n\n"
        "2.1 Supplier Obligations\n"
        "- Deliver all 20 calibrated sensor units on or before 30 April 2026.\n"
        "- Include a calibration certificate and a 12-month hardware warranty with each unit.\n"
        "- Replace defective units within 14 business days of defect notification.\n\n"
        "2.2 Buyer Obligations\n"
        "- Provide safe warehouse unloading access on the scheduled delivery date.\n"
        "- Pay 50% advance (INR 6,00,000) upon signing this Agreement.\n"
        "- Pay the remaining 50% balance within 20 days after written acceptance of the goods."
    ),
    (
        "3. TERMINATION CLAUSES\n"
        "Buyer may terminate this Agreement immediately upon written notice if Supplier "
        "becomes insolvent or fails to deliver the equipment within 21 days after the "
        "30 April 2026 deadline. Upon termination for Supplier default, Supplier shall "
        "refund all unfulfilled advance payments within 14 calendar days.\n\n"
        "4. PENALTY CLAUSES\n"
        "If Supplier delays delivery past 30 April 2026, Supplier shall pay liquidated "
        "damages equal to 1% of the delayed goods value per week of delay, capped at 10% "
        "of the total contract value. Late undisputed payments by Buyer shall accrue "
        "simple interest at 1.5% per month until paid in full."
    ),
    (
        "5. INTELLECTUAL PROPERTY AND DISPUTES\n"
        "All intellectual property rights in any custom calibration scripts or fixtures "
        "created during installation shall transfer solely and permanently to Buyer without "
        "any additional compensation to Supplier.\n\n"
        "Any dispute arising under this Agreement shall be brought before a mutually "
        "convenient court. Governing law and arbitration procedures are not specified."
    ),
]


def write_synthetic_pdf(output_path: Path, page_texts: list[str]) -> None:
    """Create a multi-page digital text PDF from a list of page strings."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open() as doc:
        for text in page_texts:
            page = doc.new_page()
            page.insert_textbox(pymupdf.Rect(50, 55, 545, 780), text, fontsize=10.5)
        doc.save(output_path)


def main(target_dir: Path = SYNTHETIC_DIR) -> None:
    """Generate both development and held-out synthetic contract PDFs."""
    write_synthetic_pdf(target_dir / "synthetic_dev_msa.pdf", DEV_PAGES)
    write_synthetic_pdf(target_dir / "synthetic_heldout_supply.pdf", HELDOUT_PAGES)


if __name__ == "__main__":
    main()
