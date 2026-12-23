"""Command-line entry point for the Clarivex offline contract summariser."""

import argparse
import logging
from pathlib import Path

from modules.ollama_client import OllamaClient, OllamaError
from modules.report_generator import save_reports
from modules.summariser import analyse_contract_path
from modules.text_chunker import DEFAULT_CHUNK_CHARS, DEFAULT_OVERLAP_CHARS

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs"


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="CLARIVEX offline legal contract summariser (Ollama localhost only)."
    )
    parser.add_argument(
        "--pdf",
        type=Path,
        help="Path to the local contract PDF file (50-100 pages supported).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="mistral",
        help="Installed local Ollama model name (e.g., mistral, llama3, llama3.2:3b).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory where Markdown and PDF reports will be saved.",
    )
    parser.add_argument(
        "--chunk-chars",
        type=int,
        default=DEFAULT_CHUNK_CHARS,
        help="Maximum characters per chunk sent to the local LLM.",
    )
    parser.add_argument(
        "--overlap-chars",
        type=int,
        default=DEFAULT_OVERLAP_CHARS,
        help="Character overlap carried between consecutive chunks.",
    )
    parser.add_argument(
        "--check-ollama",
        action="store_true",
        help="Check local Ollama availability and list installed models, then exit.",
    )
    return parser


def main() -> None:
    """Parse arguments and run Ollama check or full contract analysis."""
    args = build_parser().parse_args()
    client = OllamaClient()

    if args.check_ollama:
        if not client.is_available():
            logger.error("Ollama is NOT reachable at %s.", client.base_url)
            raise SystemExit(1)
        models = client.list_models()
        logger.info("Ollama is running at %s. Models: %s", client.base_url, models)
        return

    if args.pdf is None:
        logger.error("Provide --pdf <path> or use --check-ollama.")
        raise SystemExit(1)

    def log_progress(message: str, fraction: float) -> None:
        logger.info("[%3.0f%%] %s", fraction * 100, message)

    try:
        result = analyse_contract_path(
            pdf_path=args.pdf,
            model=args.model,
            client=client,
            chunk_chars=args.chunk_chars,
            overlap_chars=args.overlap_chars,
            progress_callback=log_progress,
        )
        md_path, pdf_path = save_reports(result, args.output_dir)
    except (FileNotFoundError, ValueError, OllamaError) as exc:
        logger.error("Analysis failed: %s", exc)
        raise SystemExit(1) from exc

    logger.info("Saved Markdown report: %s", md_path)
    logger.info("Saved PDF report:      %s", pdf_path)


if __name__ == "__main__":
    main()
