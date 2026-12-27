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
    max-width: 760px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Top bar icon badges */
.et-topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.5rem;
}

.et-topbar-right {
    display: flex;
    gap: 10px;
    align-items: center;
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
    margin: 1.25rem 0 0.75rem 0;
    letter-spacing: -0.01em;
}

/* Neo-brutalist styling for Streamlit File Uploader */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
    background-color: #FFFFFF !important;
    border: 2.5px solid #111111 !important;
    border-radius: 14px !important;
    box-shadow: 4px 4px 0 #111111 !important;
    padding: 1rem 1.15rem !important;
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

/* Bright yellow primary action button */
div.stButton > button[kind="primary"],
[data-testid="stBaseButton-primary"] {
    background-color: #FFD426 !important;
    color: #111111 !important;
    border: 2.5px solid #111111 !important;
    border-radius: 14px !important;
    font-weight: 800 !important;
    font-size: 1rem !important;
    padding: 0.65rem 1.25rem !important;
    box-shadow: 4px 4px 0 #111111 !important;
    transition: transform 0.08s ease, box-shadow 0.08s ease !important;
}

div.stButton > button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover {
    background-color: #FFE055 !important;
    color: #111111 !important;
    border-color: #111111 !important;
}

div.stButton > button[kind="primary"]:active,
[data-testid="stBaseButton-primary"]:active {
    transform: translate(2px, 2px) !important;
    box-shadow: 2px 2px 0 #111111 !important;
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

.et-card-title {
    font-size: 1.05rem;
    font-weight: 800;
    color: #111111;
    margin-bottom: 8px;
    letter-spacing: -0.01em;
}

.et-card-body {
    font-size: 0.94rem;
    line-height: 1.5;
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

.et-kind-tag {
    display: inline-block;
    background: #A3E635;
    color: #111111;
    border: 1.5px solid #111111;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 800;
    padding: 1px 7px;
    margin-bottom: 5px;
    text-transform: uppercase;
}

.et-quote-detail {
    font-weight: 600;
    color: #111111;
    margin-bottom: 6px;
}

.et-exact-label {
    font-size: 0.75rem;
    font-weight: 700;
    color: #555555;
    margin-bottom: 3px;
}

.et-exact-line {
    background: #FFFFFF;
    border-left: 3px solid #111111;
    padding: 5px 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.83rem;
    color: #111111;
    word-break: break-word;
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


def render_hero() -> None:
    """Render the bold tight hero heading."""
    st.markdown(
        '<h1 class="et-hero">Explain this.<br>Know what matters.</h1>'
        '<p class="et-subtitle">Upload a photo or PDF of any confusing letter, bill, or form '
        'for a plain-English breakdown.</p>',
        unsafe_allow_html=True,
    )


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
