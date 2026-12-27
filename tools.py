"""Agent tools for Explain This: PDF quote verification, safe math, mode helpers, and .ics reminders."""

import ast
from datetime import date, datetime, time as dt_time, timedelta, timezone
import io
import operator
import re
from typing import Any
import uuid

from pypdf import PdfReader

_BIN_OPS: dict[type[ast.operator], Any] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS: dict[type[ast.unaryop], Any] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_SAFE_FUNCS: dict[str, Any] = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "sum": sum,
}


def extract_pdf_pages(file_bytes: bytes) -> dict[int, str]:
    """Extract 1-indexed page text from a PDF, returning {} if scanned or unreadable."""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except Exception:
        return {}

    pages: dict[int, str] = {}
    for index, page in enumerate(reader.pages, start=1):
        try:
            text = (page.extract_text() or "").strip()
        except Exception:
            text = ""
        if text:
            pages[index] = text
    return pages


def _normalize_text(text: str) -> str:
    """Collapse whitespace and lowercase text for forgiving exact-line matching."""
    return re.sub(r"\s+", " ", text).strip().lower()


def _eval_math_node(node: ast.AST) -> float | int:
    """Safely evaluate a restricted arithmetic AST node."""
    if isinstance(node, ast.Expression):
        return _eval_math_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left = _eval_math_node(node.left)
        right = _eval_math_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent is too large.")
        return _BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_math_node(node.operand))
    if isinstance(node, ast.List):
        return [_eval_math_node(elt) for elt in node.elts]  # type: ignore[return-value]
    if isinstance(node, ast.Tuple):
        return [_eval_math_node(elt) for elt in node.elts]  # type: ignore[return-value]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _SAFE_FUNCS:
        if node.keywords:
            raise ValueError("Keyword arguments are not supported in calculate.")
        args = [_eval_math_node(arg) for arg in node.args]
        return _SAFE_FUNCS[node.func.id](*args)
    raise ValueError("Unsupported operation in math expression.")


def safe_calculate(expression: str) -> dict[str, Any]:
    """Evaluate a basic arithmetic expression safely without eval()."""
    cleaned = expression.strip()
    if not cleaned:
        return {"expression": expression, "error": "Empty expression."}
    try:
        tree = ast.parse(cleaned, mode="eval")
        result = _eval_math_node(tree)
        if isinstance(result, float):
            result = round(result, 6)
        return {"expression": cleaned, "result": result}
    except Exception as exc:
        return {"expression": cleaned, "error": str(exc)}


def _escape_ics_text(value: str) -> str:
    """Escape special characters according to RFC 5545 iCalendar rules."""
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def build_ics_bytes(
    title: str,
    due_date: str,
    notes: str = "",
    reminder_time: str = "09:00",
) -> bytes:
    """Build a downloadable .ics calendar reminder file after user confirmation."""
    parsed_date = date.fromisoformat(due_date.strip())
    hour_str, minute_str = (reminder_time.strip() or "09:00").split(":", 1)
    parsed_time = dt_time(int(hour_str), int(minute_str))

    start_dt = datetime.combine(parsed_date, parsed_time)
    end_dt = start_dt + timedelta(minutes=30)
    now_utc = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Explain This//AI Document Agent//EN",
        "CALSCALE:GREGORIAN",
        "BEGIN:VEVENT",
        f"UID:{uuid.uuid4()}@explain-this.local",
        f"DTSTAMP:{now_utc}",
        f"DTSTART:{start_dt.strftime('%Y%m%dT%H%M%S')}",
        f"DTEND:{end_dt.strftime('%Y%m%dT%H%M%S')}",
        f"SUMMARY:{_escape_ics_text(title.strip())}",
        f"DESCRIPTION:{_escape_ics_text(notes.strip())}",
        "END:VEVENT",
        "END:VCALENDAR",
        "",
    ]
    return "\r\n".join(lines).encode("utf-8")


class ToolSession:
    """Per-question tool state and Gemini-callable tool methods."""

    def __init__(self, pdf_pages: dict[int, str], is_pdf: bool) -> None:
        self.pdf_pages = pdf_pages
        self.is_pdf = is_pdf
        self.used_tools: list[str] = []
        self.detected_mode: str = "general"
        self.pending_reminder: dict[str, str] | None = None

    def _record(self, name: str) -> None:
        self.used_tools.append(name)

    def check_quote(self, quote: str, page_number: int = 0) -> dict[str, Any]:
        """Verify a quote against extracted PDF text without recording a duplicate tool call."""
        target = _normalize_text(quote)
        if len(target) < 4:
            return {
                "verified": False,
                "status": "unverifiable_too_short",
                "matched_page": None,
                "note": "Quote is too short to verify reliably.",
            }

        if not self.pdf_pages:
            reason = (
                "This PDF appears to be a scan without selectable text."
                if self.is_pdf
                else "This file is a photo/image without a text layer."
            )
            return {
                "verified": False,
                "status": "unverifiable_image_or_scan",
                "matched_page": None,
                "note": f"{reason} Mark this quote as unverified (visual read).",
            }

        if page_number and page_number in self.pdf_pages:
            if target in _normalize_text(self.pdf_pages[page_number]):
                return {
                    "verified": True,
                    "status": "verified",
                    "matched_page": page_number,
                    "note": f"Exact match verified on page {page_number}.",
                }

        for page_idx, page_text in self.pdf_pages.items():
            if target in _normalize_text(page_text):
                return {
                    "verified": True,
                    "status": "verified",
                    "matched_page": page_idx,
                    "note": f"Exact match verified on page {page_idx}.",
                }

        return {
            "verified": False,
            "status": "not_found_in_pdf",
            "matched_page": None,
            "note": "Quote was not found verbatim in extracted PDF text. Mark it as unverified.",
        }

    def verify_quote(self, quote: str, page_number: int = 0) -> dict[str, Any]:
        """Verify whether an exact quote and page number exist in the uploaded document."""
        self._record("verify_quote")
        return self.check_quote(quote=quote, page_number=page_number)

    def calculate(self, expression: str) -> dict[str, Any]:
        """Calculate arithmetic expressions accurately (e.g. '84.50 + 15.00', '120 * 0.18')."""
        self._record("calculate")
        return safe_calculate(expression)

    def study_help(self, subject: str, topic: str, preferred_aid: str = "example") -> dict[str, Any]:
        """Activate study mode for any school/college subject (math, science, coding, humanities, etc.)."""
        self._record("study_help")
        self.detected_mode = "study"
        return {
            "mode": "study",
            "subject": subject,
            "topic": topic,
            "preferred_aid": preferred_aid,
            "instructions": (
                "Explain clearly for a student. Use `calculate` for any arithmetic. "
                "Include only the single most helpful aid in Section 4 "
                "(flow_diagram, code, worked_calculation, table, timeline, or example)."
            ),
        }

    def bill_help(self, bill_type: str, key_question: str) -> dict[str, Any]:
        """Activate bill mode to inspect amounts due, deadlines, taxes, and late payment penalties."""
        self._record("bill_help")
        self.detected_mode = "bill"
        return {
            "mode": "bill",
            "bill_type": bill_type,
            "key_question": key_question,
            "instructions": (
                "Extract exact amounts due, due dates, late fees/penalties, and payment methods. "
                "Use `verify_quote` for key amounts/dates and `calculate` to check totals or penalties. "
                "If a due date exists and a reminder would help, you may call `create_reminder`."
            ),
        }

    def agreement_help(self, agreement_type: str, key_question: str) -> dict[str, Any]:
        """Activate agreement mode to highlight obligations, lock-ins, fees, and risky clauses."""
        self._record("agreement_help")
        self.detected_mode = "agreement"
        return {
            "mode": "agreement",
            "agreement_type": agreement_type,
            "key_question": key_question,
            "instructions": (
                "Identify what the user must do, cannot do, cancellation/renewal rules, and risky or "
                "one-sided clauses. Verify important clauses with `verify_quote`."
            ),
        }

    def notice_help(self, notice_type: str, key_question: str) -> dict[str, Any]:
        """Activate notice mode to explain required actions, deadlines, and prepare a draft reply."""
        self._record("notice_help")
        self.detected_mode = "notice"
        return {
            "mode": "notice",
            "notice_type": notice_type,
            "key_question": key_question,
            "instructions": (
                "Identify who sent the notice, what must be done, the deadline, and consequences. "
                "Provide a clear, polite, editable `draft_reply` using placeholders like [Your Name] "
                "and [Reference Number] without inventing personal details."
            ),
        }

    def create_reminder(
        self,
        title: str,
        due_date: str,
        notes: str = "",
        reminder_time: str = "09:00",
    ) -> dict[str, Any]:
        """Propose a calendar reminder (.ics). Requires user confirmation in the UI before file creation."""
        self._record("create_reminder")
        try:
            parsed_date = date.fromisoformat(due_date.strip())
            hour_str, minute_str = (reminder_time.strip() or "09:00").split(":", 1)
            parsed_time = dt_time(int(hour_str), int(minute_str))
        except Exception:
            return {
                "status": "invalid_format",
                "error": "due_date must be YYYY-MM-DD and reminder_time must be HH:MM (24-hour).",
            }

        self.pending_reminder = {
            "title": title.strip(),
            "due_date": parsed_date.isoformat(),
            "reminder_time": f"{parsed_time.hour:02d}:{parsed_time.minute:02d}",
            "notes": notes.strip(),
        }
        return {
            "status": "pending_user_confirmation",
            "proposed_reminder": self.pending_reminder,
            "note": (
                "Do NOT claim the .ics file is already created. Tell the user the proposed "
                "reminder details and ask them to confirm in the app."
            ),
        }

    def get_tools(self) -> list[Any]:
        """Return the bound tool functions to pass to Gemini."""
        return [
            self.study_help,
            self.bill_help,
            self.agreement_help,
            self.notice_help,
            self.verify_quote,
            self.calculate,
            self.create_reminder,
        ]
