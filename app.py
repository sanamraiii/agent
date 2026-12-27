"""Streamlit web app for 'Explain This' — AI document agent with neo-brutalist UI."""

import hashlib
import html
from pathlib import Path
import re
import streamlit as st

from agent import (
    ANSWER_MODES,
    AgentAnswer,
    AgentRunResult,
    DocumentQuote,
    SUPPORTED_LANGUAGES,
    build_study_extra_question,
    run_agent,
)
from explainer import get_api_key
from styles import (
    apply_theme,
    format_bullets_html,
    render_disclaimer,
    render_folder_card,
    render_front_hero,
    render_hero,
    render_three_steps,
    render_tools_bar,
    render_topbar,
)
from tools import build_ics_bytes

EXTENSION_TO_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
}

MAX_INLINE_BYTES = 20 * 1024 * 1024  # 20 MB limit for inline Gemini requests

AID_LABELS = {
    "flow_diagram": "Flow Diagram",
    "code": "Code Example",
    "worked_calculation": "Worked Calculation",
    "table": "Comparison Table",
    "timeline": "Timeline",
    "example": "Helpful Example",
}


def infer_mime_type(filename: str, uploaded_mime: str | None) -> str:
    """Return a valid MIME type from Streamlit's upload metadata or file extension."""
    if uploaded_mime and uploaded_mime != "application/octet-stream":
        return uploaded_mime
    return EXTENSION_TO_MIME.get(Path(filename).suffix.lower(), "application/octet-stream")


def compute_file_key(filename: str, file_bytes: bytes) -> str:
    """Create a stable key for the currently uploaded file."""
    digest = hashlib.sha256(file_bytes).hexdigest()[:16]
    return f"{digest}:{filename}"


def reset_document_state(file_key: str | None) -> None:
    """Clear follow-up history, results, and reminder state when a new file is uploaded."""
    st.session_state["active_file_key"] = file_key
    st.session_state["chat_history"] = []
    st.session_state["latest_run"] = None
    st.session_state["pending_reminder"] = None
    st.session_state["confirmed_ics"] = None


def format_quotes_html(quotes: list[DocumentQuote]) -> str:
    """Render Section 2 quotes with page numbers and verified/unverified tags."""
    if not quotes:
        return '<p class="et-empty">No matching lines were found in the document.</p>'

    blocks: list[str] = []
    for q in quotes:
        if q.verification_status == "verified":
            badge = '<span class="et-badge-green">Verified</span>'
        elif q.verification_status == "unverified_not_found":
            badge = '<span class="et-badge-warn">Unverified (not matched in PDF text)</span>'
        else:
            badge = '<span class="et-badge-warn">Unverified (visual read)</span>'

        blocks.append(
            '<div class="et-quote-item">'
            '<div class="et-quote-head">'
            f'<span class="et-page-tag">{html.escape(q.page_number or "Unknown")}</span>'
            f'{badge}'
            '</div>'
            f'<div class="et-exact-line">{html.escape(q.exact_line)}</div>'
            '</div>'
        )
    return "".join(blocks)


def _strip_code_fence(text: str) -> str:
    """Remove surrounding markdown code fences when rendering inside st.code."""
    stripped = text.strip()
    match = re.match(r"^```[a-zA-Z0-9_-]*\n(.*)\n```$", stripped, flags=re.DOTALL)
    return match.group(1) if match else stripped


def render_preview_grid() -> None:
    """Show the 2-column feature cards listing only features that actually work."""
    st.markdown('<div class="et-section-label">What Works Inside</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2, gap="medium")
    with col1:
        render_folder_card(
            title="Study Helper",
            color="#FFE08A",
            icon_name="book",
            meta_text="All subjects",
            body_html=(
                '<p class="et-empty">Diagrams, code, worked math, plus Quiz me, Explain simpler, '
                '2/5/10-mark answers &amp; Revision sheet buttons.</p>'
            ),
        )
        render_folder_card(
            title="Agreements & Notices",
            color="#FF4D6D",
            icon_name="alert",
            meta_text="Clauses &amp; replies",
            body_html=(
                '<p class="et-empty">Finds obligations, risky clauses, required actions, and writes '
                'an editable draft reply for notices.</p>'
            ),
        )
    with col2:
        render_folder_card(
            title="Bills & .ics Reminders",
            color="#A3E635",
            icon_name="calendar",
            meta_text="Verified quotes",
            body_html=(
                '<p class="et-empty">Checks totals and penalties with a safe calculator, verifies '
                'PDF quotes, and creates .ics reminders after you confirm.</p>'
            ),
        )
        render_folder_card(
            title="Quick or Detailed + 3 Languages",
            color="#34D349",
            icon_name="bolt",
            meta_text="EN · KN · HI",
            body_html=(
                '<p class="et-empty">Start with a 1–2 line Quick answer or switch to Detailed '
                'mode in English, Kannada, or Hindi with follow-up memory.</p>'
            ),
        )


def render_helpful_aid(answer: AgentAnswer) -> None:
    """Render Section 4 only when a helpful diagram, code, math, table, timeline, or example exists."""
    aid_type = (answer.helpful_aid_type or "none").strip().lower()
    content = (answer.helpful_aid_content or "").strip()
    if aid_type == "none" or not content:
        return

    aid_label = AID_LABELS.get(aid_type, "Helpful Aid")
    title = answer.helpful_aid_title.strip() or aid_label

    if aid_type in ("flow_diagram", "worked_calculation"):
        body_html = f'<pre class="et-pre">{html.escape(_strip_code_fence(content))}</pre>'
        render_folder_card(
            title=f"4. {title}",
            color="#7DD3FC",
            icon_name="spark",
            meta_text=aid_label,
            body_html=body_html,
        )
    elif aid_type == "code":
        render_folder_card(
            title=f"4. {title}",
            color="#7DD3FC",
            icon_name="spark",
            meta_text=aid_label,
            body_html='<p class="et-empty">Code snippet shown below:</p>',
        )
        st.code(_strip_code_fence(content))
    elif aid_type == "table":
        render_folder_card(
            title=f"4. {title}",
            color="#7DD3FC",
            icon_name="spark",
            meta_text=aid_label,
            body_html='<p class="et-empty">Structured table shown below:</p>',
        )
        st.markdown(content)
    else:
        body_html = f"<p>{html.escape(content).replace(chr(10), '<br>')}</p>"
        render_folder_card(
            title=f"4. {title}",
            color="#7DD3FC",
            icon_name="spark",
            meta_text=aid_label,
            body_html=body_html,
        )


def render_quick_result(
    run: AgentRunResult,
    file_bytes: bytes,
    mime_type: str,
    language: str,
) -> None:
    """Render the concise Quick mode answer with an 'Explain in detail' button."""
    answer = run.answer
    st.markdown('<div class="et-section-label">Quick Answer</div>', unsafe_allow_html=True)
    render_tools_bar(
        mode=answer.detected_mode,
        tools_used=run.tools_used,
        steps_used=run.tool_steps_used,
    )

    gk_badge = "GENERAL KNOWLEDGE" if answer.is_general_knowledge else ""
    gk_prefix = ""
    if answer.not_in_document_note.strip():
        gk_prefix = (
            f'<p><strong>Not in document:</strong> '
            f'{html.escape(answer.not_in_document_note.strip())}</p>'
        )
    quick_text = answer.quick_answer.strip() or answer.simple_explanation.strip()
    quick_html = gk_prefix + f"<p>{html.escape(quick_text).replace(chr(10), '<br>')}</p>"

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        render_folder_card(
            title="Direct Answer",
            color="#34D349",
            icon_name="bolt",
            meta_text="Quick mode",
            badge_text=gk_badge,
            body_html=quick_html,
        )
        if answer.formula_symbols:
            render_folder_card(
                title="Formula Symbols",
                color="#FFE08A",
                icon_name="book",
                meta_text=f"{len(answer.formula_symbols)} symbol(s)",
                body_html=format_bullets_html(answer.formula_symbols, ""),
            )

    with col2:
        render_folder_card(
            title="Supporting Line",
            color="#A3E635",
            icon_name="doc",
            meta_text=f"{len(answer.document_quotes)} quote(s)",
            body_html=format_quotes_html(answer.document_quotes),
        )
        warning_items: list[str] = []
        if answer.essential_warning.strip():
            warning_items.append(answer.essential_warning.strip())
        warning_items.extend(answer.unreadable_parts)
        if warning_items:
            render_folder_card(
                title="Essential Warning",
                color="#FF4D6D",
                icon_name="alert",
                meta_text="Check this",
                badge_text="WATCH OUT",
                body_html=format_bullets_html(warning_items, ""),
            )

    if answer.draft_reply.strip():
        render_folder_card(
            title="Draft Reply (Review & Edit Before Sending)",
            color="#FFE08A",
            icon_name="mail",
            meta_text="Notice helper",
            body_html='<p class="et-empty">Copy and fill in any bracketed placeholders below:</p>',
        )
        st.code(answer.draft_reply.strip(), language=None)

    if st.button("Explain in detail", type="primary", width="stretch"):
        st.session_state["next_answer_mode"] = "Detailed"
        execute_agent_query(
            file_bytes=file_bytes,
            mime_type=mime_type,
            question=run.question,
            language=language,
            answer_mode="Detailed",
        )
        st.rerun()


def render_agent_result(run: AgentRunResult) -> None:
    """Render the 5-part agent answer, tools strip, optional draft reply, and unreadable notes."""
    answer = run.answer
    st.markdown('<div class="et-section-label">Agent Answer</div>', unsafe_allow_html=True)
    render_tools_bar(
        mode=answer.detected_mode,
        tools_used=run.tools_used,
        steps_used=run.tool_steps_used,
    )

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        render_folder_card(
            title="1. What I Asked",
            color="#FFE08A",
            icon_name="search",
            meta_text="Your question",
            body_html=f"<p>{html.escape(answer.what_i_asked)}</p>",
        )
        render_folder_card(
            title="2. What the Document Says",
            color="#A3E635",
            icon_name="doc",
            meta_text=f"{len(answer.document_quotes)} quote(s)",
            body_html=format_quotes_html(answer.document_quotes),
        )

    with col2:
        gk_badge = "GENERAL KNOWLEDGE" if answer.is_general_knowledge else ""
        gk_prefix = ""
        if answer.not_in_document_note.strip():
            gk_prefix = (
                f'<p><strong>Not in document:</strong> '
                f'{html.escape(answer.not_in_document_note.strip())}</p>'
            )
        explanation_html = (
            gk_prefix
            + f"<p>{html.escape(answer.simple_explanation).replace(chr(10), '<br>')}</p>"
        )
        render_folder_card(
            title="3. Simple Explanation",
            color="#34D349",
            icon_name="book",
            meta_text="General knowledge" if answer.is_general_knowledge else "From document",
            badge_text=gk_badge,
            body_html=explanation_html,
        )
        render_folder_card(
            title="5. How It Works / What to Do Next",
            color="#FF4D6D",
            icon_name="bolt",
            meta_text=f"{len(answer.next_steps_or_how_it_works)} item(s)",
            body_html=format_bullets_html(
                answer.next_steps_or_how_it_works,
                "No additional steps needed.",
            ),
        )

    render_helpful_aid(answer)

    if answer.draft_reply.strip():
        render_folder_card(
            title="Draft Reply (Review & Edit Before Sending)",
            color="#FFE08A",
            icon_name="mail",
            meta_text="Notice helper",
            body_html='<p class="et-empty">Copy and fill in any bracketed placeholders below:</p>',
        )
        st.code(answer.draft_reply.strip(), language=None)

    if answer.unreadable_parts:
        render_folder_card(
            title="Unreadable or Unclear Parts",
            color="#8B74F6",
            icon_name="alert",
            meta_text=f"{len(answer.unreadable_parts)} note(s)",
            badge_text="CHECK",
            body_html=format_bullets_html(answer.unreadable_parts, ""),
        )


def render_reminder_confirmation() -> None:
    """Ask the user to confirm before creating a downloadable .ics reminder file."""
    pending = st.session_state.get("pending_reminder")
    if pending:
        details_html = (
            f"<p><strong>Title:</strong> {html.escape(pending['title'])}<br>"
            f"<strong>Date:</strong> {html.escape(pending['due_date'])} at "
            f"{html.escape(pending['reminder_time'])}<br>"
            f"<strong>Notes:</strong> {html.escape(pending.get('notes') or 'None')}</p>"
        )
        render_folder_card(
            title="Confirm Calendar Reminder (.ics)",
            color="#A3E635",
            icon_name="calendar",
            meta_text="Confirmation required",
            badge_text="CONFIRM",
            body_html=details_html,
        )
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Confirm & Create Reminder (.ics)", type="primary", width="stretch"):
                ics_bytes = build_ics_bytes(
                    title=pending["title"],
                    due_date=pending["due_date"],
                    notes=pending.get("notes", ""),
                    reminder_time=pending.get("reminder_time", "09:00"),
                )
                safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", pending["title"]).strip("_") or "reminder"
                st.session_state["confirmed_ics"] = {
                    "bytes": ics_bytes,
                    "filename": f"{safe_name}.ics",
                }
                st.session_state["pending_reminder"] = None
                st.rerun()
        with c2:
            if st.button("Cancel Reminder", type="secondary", width="stretch"):
                st.session_state["pending_reminder"] = None
                st.rerun()

    confirmed = st.session_state.get("confirmed_ics")
    if confirmed:
        st.success(f"Reminder ready: `{confirmed['filename']}`")
        st.download_button(
            label="Download .ics Calendar File",
            data=confirmed["bytes"],
            file_name=confirmed["filename"],
            mime="text/calendar",
            width="stretch",
        )


def execute_agent_query(
    file_bytes: bytes,
    mime_type: str,
    question: str,
    language: str,
    answer_mode: str = "Quick",
) -> None:
    """Run the agent, update session history, and capture any proposed reminder."""
    history = st.session_state.get("chat_history", [])
    with st.spinner("Thinking with Explain This agent..."):
        try:
            result = run_agent(
                file_bytes=file_bytes,
                mime_type=mime_type,
                question=question,
                language=language,
                answer_mode=answer_mode,
                history=history,
            )
        except Exception as exc:
            st.error(f"Could not complete your request: {exc}")
            return

    st.session_state["latest_run"] = result
    st.session_state["pending_reminder"] = result.pending_reminder
    st.session_state["confirmed_ics"] = None
    history.append(
        {
            "question": question,
            "summary": result.answer.simple_explanation[:350],
        }
    )
    st.session_state["chat_history"] = history


def render_study_extras(file_bytes: bytes, mime_type: str, language: str) -> None:
    """Render the Study Extras action buttons (Quiz, Simpler, 2/5/10-mark, Revision sheet)."""
    st.markdown('<div class="et-section-label">Study Extras</div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns([1.1, 1.2, 0.85, 1.25, 1.2], gap="small")

    with c1:
        if st.button("Quiz me", type="secondary", width="stretch"):
            execute_agent_query(
                file_bytes, mime_type, build_study_extra_question("quiz"), language, "Detailed"
            )
            st.rerun()
    with c2:
        if st.button("Explain simpler", type="secondary", width="stretch"):
            execute_agent_query(
                file_bytes, mime_type, build_study_extra_question("simpler"), language, "Detailed"
            )
            st.rerun()
    with c3:
        marks = st.selectbox(
            "Marks",
            [2, 5, 10],
            index=1,
            label_visibility="collapsed",
        )
    with c4:
        if st.button(f"{marks}-mark answer", type="secondary", width="stretch"):
            execute_agent_query(
                file_bytes,
                mime_type,
                build_study_extra_question("marks", marks=marks),
                language,
                "Detailed",
            )
            st.rerun()
    with c5:
        if st.button("Revision sheet", type="secondary", width="stretch"):
            execute_agent_query(
                file_bytes, mime_type, build_study_extra_question("revision"), language, "Detailed"
            )
            st.rerun()


def render_front_page(api_ready: bool) -> None:
    """Render the mobile-ready Front Page with 3 steps, feature cards, and Try the agent."""
    render_topbar(api_ready=api_ready)
    render_front_hero()

    if st.button("Try the agent", type="primary", width="stretch"):
        st.session_state["page"] = "app"
        st.rerun()

    render_three_steps()
    render_preview_grid()
    render_disclaimer()


def main() -> None:
    """Run the upgraded Explain This AI agent interface."""
    st.set_page_config(page_title="Explain This", page_icon="📄", layout="centered")
    apply_theme()

    st.session_state.setdefault("page", "front")
    st.session_state.setdefault("answer_mode", "Quick")
    if "next_answer_mode" in st.session_state:
        st.session_state["answer_mode"] = st.session_state.pop("next_answer_mode")

    api_ready = bool(get_api_key())

    if st.session_state["page"] == "front":
        render_front_page(api_ready=api_ready)
        return

    back_col, _ = st.columns([1, 4])
    with back_col:
        if st.button("← Back", type="secondary", width="stretch"):
            st.session_state["page"] = "front"
            st.rerun()

    render_topbar(api_ready=api_ready)
    render_hero()

    if not api_ready:
        st.warning(
            "**GEMINI_API_KEY is not set yet.**\n\n"
            "Copy `.env.example` to a new file named `.env`, paste your Gemini API key inside it, "
            "or set `GEMINI_API_KEY` as an environment variable, then refresh this page."
        )

    up_col, mode_col, lang_col = st.columns([2.5, 1.05, 1.15], gap="small")
    with up_col:
        uploaded_file = st.file_uploader(
            "Upload a photo or PDF",
            type=["jpg", "jpeg", "png", "webp", "pdf"],
            label_visibility="collapsed",
        )
    with mode_col:
        answer_mode = st.selectbox(
            "Answer mode",
            list(ANSWER_MODES),
            key="answer_mode",
        )
    with lang_col:
        language = st.selectbox(
            "Output language",
            list(SUPPORTED_LANGUAGES),
            index=0,
        )

    if uploaded_file is None:
        if st.session_state.get("active_file_key") is not None:
            reset_document_state(None)
        render_preview_grid()
        render_disclaimer()
        return

    file_bytes = uploaded_file.getvalue()
    file_key = compute_file_key(uploaded_file.name, file_bytes)
    if st.session_state.get("active_file_key") != file_key:
        reset_document_state(file_key)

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
            body_html='<p class="et-empty">Document loaded. Type a question or press Enter below.</p>',
        )

    if len(file_bytes) > MAX_INLINE_BYTES:
        st.error("This file is larger than 20 MB. Please upload a smaller photo or PDF.")
        render_disclaimer()
        return

    with st.form("question_form", clear_on_submit=False, border=False):
        q_col, btn_col = st.columns([4.2, 1], gap="small")
        with q_col:
            question = st.text_input(
                "Ask a question about this document",
                placeholder="Ask a question (or leave blank & press Enter to explain)",
                label_visibility="collapsed",
            )
        with btn_col:
            submitted = st.form_submit_button("Enter ↵", type="primary", width="stretch")

    if submitted:
        prompt = question.strip() or (
            "Explain this document clearly: what it is, the most important lines, "
            "and what I need to understand or do next."
        )
        execute_agent_query(file_bytes, mime_type, prompt, language, answer_mode)

    latest_run: AgentRunResult | None = st.session_state.get("latest_run")
    if latest_run is not None:
        if latest_run.answer.answer_mode == "Quick":
            render_quick_result(latest_run, file_bytes, mime_type, language)
        else:
            render_agent_result(latest_run)

        render_reminder_confirmation()
        render_study_extras(file_bytes, mime_type, language)

        history = st.session_state.get("chat_history", [])
        if len(history) > 1:
            with st.expander(f"Previous questions on this file ({len(history) - 1})"):
                for idx, turn in enumerate(history[:-1], start=1):
                    st.markdown(f"**Q{idx}:** {turn['question']}")
                    st.caption(turn["summary"])

    render_disclaimer()


if __name__ == "__main__":
    main()
