"""Neo-brutalist visual theme and folder-card rendering helpers for Explain This."""

import html
import streamlit as st

ICONS = {
    "book": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#111111" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>'
        '<path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>'
    ),
    "bolt": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="#111111" '
        'stroke="#111111" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
        '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>'
    ),
    "calendar": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#111111" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3" y="4" width="18" height="18" rx="2"/>'
        '<line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/>'
        '<line x1="3" y1="10" x2="21" y2="10"/></svg>'
    ),
    "alert": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#111111" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
        '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>'
    ),
    "search": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#111111" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'
    ),
    "folder": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
        'stroke="#111111" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>'
    ),
    "doc": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
        'stroke="#111111" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
        '<polyline points="14 2 14 8 20 8"/></svg>'
    ),
    "spark": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#111111" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6 2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/></svg>'
    ),
    "mail": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#111111" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="2" y="4" width="20" height="16" rx="2"/>'
        '<path d="m22 7-10 6L2 7"/></svg>'
    ),
}

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background-color: #FAF8F3;
    color: #111111;
}

.stApp {
    background-color: #FAF8F3;
}

.block-container {
    max-width: 820px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Top bar icon badges */
.et-topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.4rem;
    flex-wrap: wrap;
    gap: 8px;
}

.et-topbar-right {
    display: flex;
    gap: 10px;
    align-items: center;
    flex-wrap: wrap;
}

.et-icon-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #FFFFFF;
    color: #111111;
    border: 2px solid #111111;
    border-radius: 10px;
    padding: 7px 11px;
    font-size: 0.8rem;
    font-weight: 700;
    box-shadow: 3px 3px 0 #111111;
}

.et-icon-square {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    background: #FFFFFF;
    border: 2px solid #111111;
    border-radius: 10px;
    box-shadow: 3px 3px 0 #111111;
}

.et-status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
    border: 1.5px solid #111111;
}

/* Big tight hero headline */
.et-hero {
    font-size: clamp(2.1rem, 5vw, 3rem);
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: -0.04em;
    color: #111111;
    margin: 0 0 0.5rem 0;
}

.et-subtitle {
    font-size: 0.98rem;
    color: #4B4B4B;
    font-weight: 500;
    margin: 0 0 1.25rem 0;
}

.et-section-label {
    font-size: 1rem;
    font-weight: 800;
    color: #111111;
    margin: 1.2rem 0 0.7rem 0;
    letter-spacing: -0.01em;
}

/* Force high-contrast dark text across Streamlit labels and inputs */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] *,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stCaptionContainer"] {
    color: #111111 !important;
}

/* Remove extra border around the question form */
[data-testid="stForm"] {
    border: none !important;
    padding: 0 !important;
    background: transparent !important;
}

/* Neo-brutalist styling for Streamlit File Uploader */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
    background-color: #FFFFFF !important;
    border: 2.5px solid #111111 !important;
    border-radius: 14px !important;
    box-shadow: 4px 4px 0 #111111 !important;
    padding: 0.9rem 1.1rem !important;
    color: #111111 !important;
}

[data-testid="stFileUploaderDropzone"] *,
[data-testid="stFileUploaderFile"] * {
    color: #111111 !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background-color: #FFD426 !important;
    color: #111111 !important;
    border: 2px solid #111111 !important;
    border-radius: 10px !important;
    font-weight: 800 !important;
    box-shadow: 2px 2px 0 #111111 !important;
}

[data-testid="stFileUploaderDropzone"] button:hover {
    background-color: #FFE055 !important;
}

/* Neo-brutalist inputs & selectbox */
[data-testid="stTextInput"] [data-baseweb="input"] {
    background-color: #FFFFFF !important;
    border: 2.5px solid #111111 !important;
    border-radius: 14px !important;
    box-shadow: 4px 4px 0 #111111 !important;
}

[data-testid="stTextInput"] [data-baseweb="base-input"] {
    background-color: transparent !important;
    border: none !important;
}

[data-testid="stTextInput"] input {
    background-color: #FFFFFF !important;
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
    caret-color: #111111 !important;
    font-weight: 600 !important;
    font-size: 0.96rem !important;
    padding: 0.65rem 0.9rem !important;
}

[data-testid="stTextInput"] input::placeholder {
    color: #555555 !important;
    -webkit-text-fill-color: #555555 !important;
    opacity: 1 !important;
}

[data-testid="stSelectbox"] > div > div {
    background-color: #FFFFFF !important;
    color: #111111 !important;
    border: 2.5px solid #111111 !important;
    border-radius: 12px !important;
    box-shadow: 3px 3px 0 #111111 !important;
    font-weight: 700 !important;
}

[data-testid="stSelectbox"] * {
    color: #111111 !important;
}

/* Bright yellow primary action button & form Enter button */
div.stButton > button[kind="primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stFormSubmitButton"] button {
    background-color: #FFD426 !important;
    color: #111111 !important;
    border: 2.5px solid #111111 !important;
    border-radius: 14px !important;
    font-weight: 800 !important;
    font-size: 0.98rem !important;
    padding: 0.65rem 1.1rem !important;
    box-shadow: 4px 4px 0 #111111 !important;
    transition: transform 0.08s ease, box-shadow 0.08s ease !important;
}

div.stButton > button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stFormSubmitButton"] button:hover {
    background-color: #FFE055 !important;
    color: #111111 !important;
    border-color: #111111 !important;
}

div.stButton > button[kind="primary"]:active,
[data-testid="stBaseButton-primary"]:active,
[data-testid="stFormSubmitButton"] button:active {
    transform: translate(2px, 2px) !important;
    box-shadow: 2px 2px 0 #111111 !important;
}

/* Secondary & Download buttons */
div.stButton > button[kind="secondary"],
[data-testid="stBaseButton-secondary"],
[data-testid="stDownloadButton"] button {
    background-color: #FFFFFF !important;
    color: #111111 !important;
    border: 2px solid #111111 !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    box-shadow: 3px 3px 0 #111111 !important;
    transition: transform 0.08s ease, box-shadow 0.08s ease !important;
}

div.stButton > button[kind="secondary"]:hover,
[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stDownloadButton"] button:hover {
    background-color: #FFE08A !important;
    color: #111111 !important;
}

/* Neo-brutalist alerts */
[data-testid="stAlert"] {
    border: 2px solid #111111 !important;
    border-radius: 12px !important;
    box-shadow: 3px 3px 0 #111111 !important;
    color: #111111 !important;
}

/* Uploaded image preview frame */
[data-testid="stImage"] img {
    border: 2.5px solid #111111;
    border-radius: 14px;
    box-shadow: 4px 4px 0 #111111;
    background: #FFFFFF;
}

/* Tool & mode strip */
.et-tools-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    margin: 0.6rem 0 1rem 0;
}

.et-tool-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: #FFFFFF;
    border: 1.5px solid #111111;
    border-radius: 8px;
    padding: 3px 9px;
    font-size: 0.78rem;
    font-weight: 700;
    box-shadow: 2px 2px 0 #111111;
}

.et-mode-chip {
    background: #FFD426;
    border: 1.5px solid #111111;
    border-radius: 8px;
    padding: 3px 10px;
    font-size: 0.78rem;
    font-weight: 800;
    text-transform: uppercase;
    box-shadow: 2px 2px 0 #111111;
}

/* Folder-tab card matching the reference UI */
.et-folder-wrap {
    margin-bottom: 1.1rem;
}

.et-folder-tab {
    width: 96px;
    height: 14px;
    border: 2px solid #111111;
    border-bottom: none;
    border-radius: 10px 10px 0 0;
    margin-left: 12px;
    margin-bottom: -2px;
    position: relative;
    z-index: 2;
}

.et-folder-card {
    background: #FFFFFF;
    border: 2.5px solid #111111;
    border-radius: 14px;
    box-shadow: 4px 4px 0 #111111;
    padding: 16px 18px;
    position: relative;
    z-index: 1;
}

.et-card-top {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}

.et-icon-box {
    width: 44px;
    height: 44px;
    border-radius: 10px;
    border: 2px solid #111111;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.et-meta {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    font-size: 0.82rem;
    color: #555555;
    font-weight: 600;
}

.et-badge-pink {
    background: #FF4D6D;
    color: #FFFFFF;
    font-size: 0.7rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 6px;
    letter-spacing: 0.03em;
}

.et-badge-green {
    background: #34D349;
    color: #111111;
    border: 1.5px solid #111111;
    font-size: 0.7rem;
    font-weight: 800;
    padding: 1px 7px;
    border-radius: 6px;
}

.et-badge-warn {
    background: #FFE08A;
    color: #111111;
    border: 1.5px solid #111111;
    font-size: 0.7rem;
    font-weight: 800;
    padding: 1px 7px;
    border-radius: 6px;
}

.et-card-title {
    font-size: 1.05rem;
    font-weight: 800;
    color: #111111;
    margin-bottom: 8px;
    letter-spacing: -0.01em;
}

.et-card-body {
    font-size: 0.94rem;
    line-height: 1.55;
    color: #222222;
}

.et-list {
    margin: 0;
    padding-left: 1.15rem;
}

.et-list li {
    margin-bottom: 6px;
}

.et-empty {
    color: #666666;
    font-size: 0.9rem;
    margin: 0;
}

.et-quote-item {
    background: #FAF8F3;
    border: 1.5px solid #111111;
    border-radius: 10px;
    padding: 10px 12px;
    margin-bottom: 10px;
}

.et-quote-item:last-child {
    margin-bottom: 0;
}

.et-quote-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
    flex-wrap: wrap;
}

.et-page-tag {
    display: inline-block;
    background: #A3E635;
    color: #111111;
    border: 1.5px solid #111111;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 800;
    padding: 1px 7px;
}

.et-exact-line {
    background: #FFFFFF;
    border-left: 3px solid #111111;
    padding: 6px 9px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.83rem;
    color: #111111;
    word-break: break-word;
}

.et-pre {
    background: #FAF8F3;
    border: 1.5px solid #111111;
    border-radius: 10px;
    padding: 10px 12px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.84rem;
    white-space: pre-wrap;
    word-break: break-word;
    margin: 0;
}

.et-disclaimer {
    margin-top: 1.25rem;
    background: #FFFFFF;
    border: 2px solid #111111;
    border-radius: 12px;
    padding: 10px 14px;
    font-size: 0.82rem;
    color: #444444;
    font-weight: 600;
    box-shadow: 3px 3px 0 #111111;
}

/* Front page 3-step cards */
.et-steps-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin: 1rem 0 1.4rem 0;
}

.et-step-box {
    background: #FFFFFF;
    border: 2.5px solid #111111;
    border-radius: 14px;
    box-shadow: 4px 4px 0 #111111;
    padding: 14px 14px;
}

.et-step-num {
    display: inline-block;
    background: #FFD426;
    color: #111111;
    border: 2px solid #111111;
    border-radius: 8px;
    font-size: 0.78rem;
    font-weight: 800;
    padding: 2px 8px;
    margin-bottom: 8px;
}

.et-step-title {
    font-size: 1rem;
    font-weight: 800;
    color: #111111;
    margin-bottom: 4px;
}

.et-step-desc {
    font-size: 0.86rem;
    color: #333333;
    line-height: 1.4;
    margin: 0;
}

/* Mobile responsiveness */
@media (max-width: 640px) {
    .block-container {
        padding-top: 1rem;
        padding-left: 0.85rem;
        padding-right: 0.85rem;
        padding-bottom: 2rem;
    }

    .et-hero {
        font-size: 2rem;
    }

    .et-steps-row {
        grid-template-columns: 1fr;
    }

    .et-folder-card {
        padding: 13px 14px;
    }

    div.stButton > button,
    [data-testid="stFormSubmitButton"] button,
    [data-testid="stDownloadButton"] button {
        min-height: 44px !important;
    }

    .et-exact-line,
    .et-pre {
        overflow-x: auto;
    }
}
</style>
"""


def apply_theme() -> None:
    """Inject the neo-brutalist CSS theme into the Streamlit app."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_topbar(api_ready: bool) -> None:
    """Render the top icon and status bar matching the reference header."""
    dot_color = "#34D349" if api_ready else "#FF4D6D"
    status_text = "API Ready" if api_ready else "Add API Key"
    markup = (
        '<div class="et-topbar">'
        f'<div class="et-icon-square" title="Explain This">{ICONS["doc"]}</div>'
        '<div class="et-topbar-right">'
        f'<div class="et-icon-pill"><span class="et-status-dot" style="background:{dot_color};"></span>{status_text}</div>'
        f'<div class="et-icon-pill">{ICONS["folder"]} JPG · PNG · PDF</div>'
        '</div>'
        '</div>'
    )
    st.markdown(markup, unsafe_allow_html=True)


def render_front_hero() -> None:
    """Render the front-page app name and required tagline."""
    st.markdown(
        '<h1 class="et-hero">Explain This</h1>'
        '<p class="et-subtitle">Understand any document in simple words</p>',
        unsafe_allow_html=True,
    )


def render_three_steps() -> None:
    """Render the 3-step guide: Upload, Ask, Understand."""
    markup = (
        '<div class="et-steps-row">'
        '<div class="et-step-box">'
        '<span class="et-step-num">STEP 1</span>'
        '<div class="et-step-title">Upload</div>'
        '<p class="et-step-desc">Drop a photo or PDF of any bill, notice, agreement, or study page.</p>'
        '</div>'
        '<div class="et-step-box">'
        '<span class="et-step-num">STEP 2</span>'
        '<div class="et-step-title">Ask</div>'
        '<p class="et-step-desc">Type a question or press Enter for a Quick or Detailed breakdown.</p>'
        '</div>'
        '<div class="et-step-box">'
        '<span class="et-step-num">STEP 3</span>'
        '<div class="et-step-title">Understand</div>'
        '<p class="et-step-desc">Get plain-English answers with verified quotes, calculations, and extras.</p>'
        '</div>'
        '</div>'
    )
    st.markdown(markup, unsafe_allow_html=True)


def render_hero() -> None:
    """Render the bold tight hero heading inside the agent view."""
    st.markdown(
        '<h1 class="et-hero">Explain this.<br>Know what matters.</h1>'
        '<p class="et-subtitle">Upload a photo or PDF, then type a question or press Enter '
        'to explain it in English, Kannada, or Hindi.</p>',
        unsafe_allow_html=True,
    )


def render_tools_bar(mode: str, tools_used: list[str], steps_used: int) -> None:
    """Render detected mode and tool-used badges."""
    tools_html = (
        "".join(f'<span class="et-tool-chip">🔧 {html.escape(t)}</span>' for t in tools_used)
        if tools_used
        else '<span class="et-tool-chip">Direct read (0 tools)</span>'
    )
    markup = (
        '<div class="et-tools-bar">'
        f'<span class="et-mode-chip">Mode: {html.escape(mode)}</span>'
        f'{tools_html}'
        f'<span class="et-tool-chip">Steps: {steps_used}/5</span>'
        '</div>'
    )
    st.markdown(markup, unsafe_allow_html=True)


def render_folder_card(
    title: str,
    color: str,
    icon_name: str,
    body_html: str,
    meta_text: str = "",
    badge_text: str = "",
) -> None:
    """Render a colored folder-tab card with a hard black border and shadow."""
    badge_html = f'<span class="et-badge-pink">{html.escape(badge_text)}</span>' if badge_text else ""
    meta_part = f"<span>{html.escape(meta_text)}</span>" if meta_text else ""
    icon_svg = ICONS.get(icon_name, ICONS["doc"])
    card_html = (
        '<div class="et-folder-wrap">'
        f'<div class="et-folder-tab" style="background:{color};"></div>'
        '<div class="et-folder-card">'
        '<div class="et-card-top">'
        f'<div class="et-icon-box" style="background:{color};">{icon_svg}</div>'
        f'<div class="et-meta">{meta_part}{badge_html}</div>'
        '</div>'
        f'<div class="et-card-title">{html.escape(title)}</div>'
        f'<div class="et-card-body">{body_html}</div>'
        '</div>'
        '</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)


def format_bullets_html(items: list[str], empty_message: str) -> str:
    """Convert a list of plain strings into an escaped HTML bullet list."""
    if not items:
        return f'<p class="et-empty">{html.escape(empty_message)}</p>'
    bullets = "".join(f"<li>{html.escape(item)}</li>" for item in items)
    return f'<ul class="et-list">{bullets}</ul>'


def render_disclaimer() -> None:
    """Render a persistent note reminding users to double-check AI answers."""
    st.markdown(
        '<div class="et-disclaimer">'
        '⚠️ Note: AI answers can be wrong. Always double-check important amounts, dates, '
        'legal clauses, and exam answers against the original document.'
        '</div>',
        unsafe_allow_html=True,
    )
