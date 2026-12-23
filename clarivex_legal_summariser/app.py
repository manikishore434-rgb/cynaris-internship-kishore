"""Streamlit dashboard: CLARIVEX – AI LEGAL CONTRACT ANALYSER."""

import streamlit as st

from modules.ollama_client import OllamaClient, OllamaError
from modules.pdf_extractor import extract_pdf_from_bytes
from modules.report_generator import (
    REPORT_ORDER,
    generate_markdown_report,
    generate_pdf_bytes,
)
from modules.summariser import AnalysisResult, analyse_contract_bytes
from modules.text_chunker import DEFAULT_CHUNK_CHARS, DEFAULT_OVERLAP_CHARS

st.set_page_config(
    page_title="CLARIVEX – AI LEGAL CONTRACT ANALYSER",
    page_icon="⚖️",
    layout="wide",
)


def apply_legal_theme() -> None:
    """Apply clean dark-navy legal-tech styling on a white dashboard."""
    st.markdown(
        """
        <style>
          .clarivex-header {
            background: #1B365D;
            color: #FFFFFF;
            padding: 1.1rem 1.4rem;
            border-radius: 6px;
            margin-bottom: 1rem;
          }
          .clarivex-header h1 {
            margin: 0;
            font-size: 1.6rem;
            letter-spacing: 0.4px;
            color: #FFFFFF;
          }
          .clarivex-header p {
            margin: 0.25rem 0 0 0;
            font-size: 0.92rem;
            color: #DCE6F2;
          }
          .section-card {
            border-left: 4px solid #1B365D;
            background: #F8FAFC;
            padding: 0.8rem 1rem;
            border-radius: 4px;
            margin-bottom: 0.8rem;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(client: OllamaClient) -> tuple[str, int, int, bool]:
    """Render Ollama status, model selection, and chunking settings."""
    st.sidebar.header("Local LLM Status")
    is_online = client.is_available()
    installed_models: list[str] = []

    if is_online:
        st.sidebar.success("Ollama connected (localhost)")
        try:
            installed_models = client.list_models()
        except OllamaError as exc:
            st.sidebar.warning(str(exc))
    else:
        st.sidebar.error("Ollama not running on 127.0.0.1:11434")
        st.sidebar.caption(
            "Install Ollama locally and run `ollama serve` before analysis. "
            "No cloud API is used."
        )

    fallback_models = ["mistral", "llama3", "llama3.2:3b"]
    options = installed_models if installed_models else fallback_models
    selected_model = st.sidebar.selectbox("Local Model", options=options)

    st.sidebar.divider()
    st.sidebar.subheader("Chunking Settings")
    chunk_chars = st.sidebar.slider(
        "Chunk Size (characters)",
        min_value=2000,
        max_value=12000,
        value=DEFAULT_CHUNK_CHARS,
        step=500,
    )
    overlap_chars = st.sidebar.slider(
        "Chunk Overlap (characters)",
        min_value=0,
        max_value=2000,
        value=DEFAULT_OVERLAP_CHARS,
        step=100,
    )
    st.sidebar.info(
        "Strict Offline Mode: Contract text stays on this machine. "
        "Zero external API calls."
    )
    return selected_model, chunk_chars, overlap_chars, is_online


def render_results(result: AnalysisResult) -> None:
    """Display the six structured sections and download buttons."""
    st.success(
        f"Analysis completed in {result.elapsed_seconds:.2f}s using "
        f"`{result.model}` ({result.chunk_count} chunk(s))."
    )
    st.warning(
        "AI-generated output is intended to assist first-pass review only "
        "and requires professional legal review before reliance."
    )

    tabs = st.tabs(list(REPORT_ORDER))
    for tab, section_name in zip(tabs, REPORT_ORDER):
        with tab:
            st.markdown(f"### {section_name}")
            content = result.sections.get(section_name, "Not Found in the Contract.")
            st.markdown(content)

    st.divider()
    st.subheader("Export Analysis Report")
    stem = result.filename.rsplit(".", 1)[0]
    md_report = generate_markdown_report(result)
    pdf_report = generate_pdf_bytes(result)

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="Download Report (Markdown)",
            data=md_report,
            file_name=f"{stem}_analysis.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            label="Download Report (PDF)",
            data=pdf_report,
            file_name=f"{stem}_analysis.pdf",
            mime="application/pdf",
            use_container_width=True,
        )


def main() -> None:
    """Run the Streamlit legal contract analyser dashboard."""
    apply_legal_theme()
    st.markdown(
        """
        <div class="clarivex-header">
          <h1>CLARIVEX – AI LEGAL CONTRACT ANALYSER</h1>
          <p>Offline AI-Powered Contract Summarisation &amp; Risk Flagging (Ollama Local LLM)</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    client = OllamaClient()
    selected_model, chunk_chars, overlap_chars, is_online = render_sidebar(client)

    st.subheader("1. Upload Legal Contract (PDF)")
    uploaded_file = st.file_uploader(
        "Upload a digital-text PDF contract (50–100 pages supported). Files remain local.",
        type=["pdf"],
    )

    if uploaded_file is not None:
        pdf_bytes = uploaded_file.getvalue()
        try:
            preview = extract_pdf_from_bytes(pdf_bytes, uploaded_file.name)
        except ValueError as exc:
            st.error(str(exc))
            return

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Pages", preview.page_count)
        c2.metric("Empty Pages", len(preview.empty_pages))
        c3.metric("Extracted Chars", f"{preview.total_chars:,}")
        c4.metric(
            "Scan Status",
            "Likely Scanned" if preview.is_likely_scanned else "Digital Text",
        )

        if preview.is_likely_scanned:
            st.error(
                "This PDF appears to be scanned/image-only. Standard PyMuPDF extraction "
                "cannot read scanned pages without OCR."
            )

        if st.button(
            "Analyse Contract",
            type="primary",
            disabled=preview.is_likely_scanned or not is_online,
            use_container_width=True,
        ):
            progress_bar = st.progress(0.0, text="Starting offline analysis...")

            def update_progress(message: str, fraction: float) -> None:
                progress_bar.progress(fraction, text=message)

            try:
                result = analyse_contract_bytes(
                    pdf_bytes=pdf_bytes,
                    filename=uploaded_file.name,
                    model=selected_model,
                    client=client,
                    chunk_chars=chunk_chars,
                    overlap_chars=overlap_chars,
                    progress_callback=update_progress,
                )
                st.session_state["last_result"] = result
            except (ValueError, OllamaError) as exc:
                progress_bar.empty()
                st.error(f"Analysis failed: {exc}")

    if "last_result" in st.session_state:
        st.divider()
        st.subheader("2. Structured Analysis Results")
        render_results(st.session_state["last_result"])


if __name__ == "__main__":
    main()
