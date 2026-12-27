"""Streamlit web app for 'Explain This' — upload a document photo or PDF for a plain-English breakdown."""

import html
from pathlib import Path
import streamlit as st

from explainer import DeadlineOrAmount, DocumentExplanation, explain_document, get_api_key
from styles import (
    apply_theme,
    format_bullets_html,
    render_folder_card,
    render_hero,
    render_topbar,
)

EXTENSION_TO_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
}

MAX_INLINE_BYTES = 20 * 1024 * 1024  # 20 MB limit for inline Gemini requests


def infer_mime_type(filename: str, uploaded_mime: str | None) -> str:
    """Return a valid MIME type from Streamlit's upload metadata or file extension."""
    if uploaded_mime and uploaded_mime != "application/octet-stream":
        return uploaded_mime
    return EXTENSION_TO_MIME.get(Path(filename).suffix.lower(), "application/octet-stream")


def format_deadlines_html(items: list[DeadlineOrAmount]) -> str:
    """Build escaped HTML cards for each deadline or amount with its exact quote."""
    if not items:
        return '<p class="et-empty">No deadlines or money amounts were found in this document.</p>'

    blocks = []
    for entry in items:
        blocks.append(
            '<div class="et-quote-item">'
            f'<div class="et-kind-tag">{html.escape(entry.kind)}</div>'
            f'<div class="et-quote-detail">{html.escape(entry.detail)}</div>'
            '<div class="et-exact-label">Exact line from document:</div>'
            f'<div class="et-exact-line">{html.escape(entry.exact_line)}</div>'
            '</div>'
        )
    return "".join(blocks)


def render_preview_grid() -> None:
    """Show the 2-column folder-card preview before a document is analyzed."""
    st.markdown('<div class="et-section-label">What I\'ll Explain</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2, gap="medium")
    with col1:
        render_folder_card(
            title="Simple Summary",
            color="#FFE08A",
            icon_name="book",
            meta_text="Plain English",
            body_html='<p class="et-empty">What the document is and why it matters in a few easy sentences.</p>',
        )
        render_folder_card(
            title="Deadlines and Amounts",
            color="#A3E635",
            icon_name="calendar",
            meta_text="Exact quotes",
            body_html='<p class="et-empty">Every due date and fee paired with the exact line from the document.</p>',
        )
    with col2:
        render_folder_card(
            title="What I Need to Do",
            color="#34D349",
            icon_name="bolt",
            meta_text="Next steps",
            body_html='<p class="et-empty">Clear action items so you know what to pay, sign, or reply to.</p>',
        )
        render_folder_card(
            title="Things to Watch Out For",
            color="#FF4D6D",
            icon_name="alert",
            meta_text="Fine print",
            body_html='<p class="et-empty">Late fees, penalties, auto-renewals, or hidden surprises.</p>',
        )


def render_explanation(result: DocumentExplanation) -> None:
    """Display the structured Gemini explanation in the 2-column folder-card layout."""
    st.markdown('<div class="et-section-label">Your Breakdown</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        render_folder_card(
            title="Simple Summary",
            color="#FFE08A",
            icon_name="book",
            meta_text="Plain English",
            body_html=f"<p>{html.escape(result.simple_summary)}</p>",
        )
        deadlines_count = len(result.deadlines_and_amounts)
        render_folder_card(
            title="Deadlines and Amounts",
            color="#A3E635",
            icon_name="calendar",
            meta_text=f"{deadlines_count} found" if deadlines_count else "None found",
            body_html=format_deadlines_html(result.deadlines_and_amounts),
        )

    with col2:
        actions_count = len(result.what_i_need_to_do)
        render_folder_card(
            title="What I Need to Do",
            color="#34D349",
            icon_name="bolt",
            meta_text=f"{actions_count} step{'s' if actions_count != 1 else ''}",
            body_html=format_bullets_html(
                result.what_i_need_to_do,
                "No specific action appears to be required.",
            ),
        )
        watch_count = len(result.things_to_watch_out_for)
        render_folder_card(
            title="Things to Watch Out For",
            color="#FF4D6D",
            icon_name="alert",
            meta_text=f"{watch_count} note{'s' if watch_count != 1 else ''}",
            body_html=format_bullets_html(
                result.things_to_watch_out_for,
                "No specific warnings or gotchas stood out.",
            ),
        )

    if result.unclear_parts:
        unclear_count = len(result.unclear_parts)
        render_folder_card(
            title="Unclear or Hard-to-Read Parts",
            color="#8B74F6",
            icon_name="search",
            meta_text=f"{unclear_count} item{'s' if unclear_count != 1 else ''}",
            badge_text="CHECK",
            body_html=format_bullets_html(result.unclear_parts, ""),
        )


def main() -> None:
    """Run the Explain This Streamlit interface."""
    st.set_page_config(page_title="Explain This", page_icon="📄", layout="centered")
    apply_theme()

    api_ready = bool(get_api_key())
    render_topbar(api_ready=api_ready)
    render_hero()

    if not api_ready:
        st.warning(
            "**GEMINI_API_KEY is not set yet.**\n\n"
            "Copy `.env.example` to a new file named `.env`, paste your Gemini API key inside it, "
            "or set `GEMINI_API_KEY` as an environment variable, then refresh this page."
        )

    uploaded_file = st.file_uploader(
        "Upload a photo or PDF",
        type=["jpg", "jpeg", "png", "webp", "pdf"],
        label_visibility="collapsed",
    )

    if uploaded_file is None:
        render_preview_grid()
        return

    file_bytes = uploaded_file.getvalue()
    mime_type = infer_mime_type(uploaded_file.name, uploaded_file.type)

    if mime_type.startswith("image/"):
        st.image(file_bytes, caption=uploaded_file.name, width="stretch")
    else:
        size_kb = len(file_bytes) / 1024
        render_folder_card(
            title=uploaded_file.name,
            color="#B8B8B8",
            icon_name="folder",
            meta_text=f"PDF · {size_kb:.1f} KB",
            body_html='<p class="et-empty">Ready to analyze.</p>',
        )

    if len(file_bytes) > MAX_INLINE_BYTES:
        st.error("This file is larger than 20 MB. Please upload a smaller photo or PDF.")
        return

    if st.button("Explain This Document", type="primary", width="stretch"):
        with st.spinner("Reading your document with Gemini..."):
            try:
                explanation = explain_document(file_bytes=file_bytes, mime_type=mime_type)
            except Exception as exc:
                st.error(f"Could not explain this document: {exc}")
                return

        render_explanation(explanation)


if __name__ == "__main__":
    main()
