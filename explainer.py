"""Helper module for sending a photo or PDF to Gemini and getting a simple explanation."""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

DEFAULT_MODEL = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTIONS = """
You are a helpful assistant for the "Explain This" app.
Your job is to read a photo or PDF of a document and explain it in plain, everyday English.

Follow these strict rules:
1. Simple summary: Explain what this document is and what it means in 2 to 4 easy-to-read sentences.
2. What I need to do: List concrete steps the user needs to take. If nothing is required, clearly say no action is needed.
3. Deadlines and amounts: List every due date, deadline, fee, payment, balance, or dollar/currency amount.
   - For each item, copy the EXACT line from the document into `exact_line` word-for-word without paraphrasing.
4. Things to watch out for: Point out late fees, penalties, auto-renewals, fine print, or potential surprises.
5. Never guess: If any part of the document is blurry, cut off, missing, contradictory, or hard to read,
   DO NOT guess or make up details. Say clearly what is unclear in `unclear_parts`.
""".strip()


class DeadlineOrAmount(BaseModel):
    """A single deadline or money amount paired with its exact quote from the document."""

    kind: str = Field(description="Whether this is a 'Deadline', 'Amount', or 'Deadline & Amount'.")
    detail: str = Field(description="Plain-English explanation of the date or amount.")
    exact_line: str = Field(
        description="The exact verbatim line copied from the document showing this deadline or amount."
    )


class DocumentExplanation(BaseModel):
    """Structured explanation returned by Gemini for an uploaded document."""

    simple_summary: str = Field(description="Plain-English summary of the document.")
    what_i_need_to_do: list[str] = Field(
        default_factory=list,
        description="Clear action steps the reader should take.",
    )
    deadlines_and_amounts: list[DeadlineOrAmount] = Field(
        default_factory=list,
        description="All deadlines and money amounts found, each with its exact line from the document.",
    )
    things_to_watch_out_for: list[str] = Field(
        default_factory=list,
        description="Important warnings, penalties, fine print, or potential gotchas.",
    )
    unclear_parts: list[str] = Field(
        default_factory=list,
        description="Anything blurry, cut off, missing, or ambiguous instead of guessing.",
    )


def get_api_key() -> str | None:
    """Load .env if present and return GEMINI_API_KEY, or None if missing/placeholder."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        return None
    return api_key


def explain_document(
    file_bytes: bytes,
    mime_type: str,
    model: str = DEFAULT_MODEL,
) -> DocumentExplanation:
    """Send an uploaded image or PDF to Gemini and return a structured explanation."""
    api_key = get_api_key()
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Add it to your environment or a local .env file."
        )

    if not file_bytes:
        raise ValueError("The uploaded file appears to be empty.")

    client = genai.Client(api_key=api_key)
    document_part = types.Part.from_bytes(data=file_bytes, mime_type=mime_type)

    response = client.models.generate_content(
        model=model,
        contents=[
            document_part,
            "Please read this document carefully and explain it using the requested structure.",
        ],
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTIONS,
            response_mime_type="application/json",
            response_schema=DocumentExplanation,
            temperature=0.1,
        ),
    )

    if response.parsed is not None:
        return response.parsed

    if response.text:
        return DocumentExplanation.model_validate_json(response.text)

    raise RuntimeError("Gemini returned an empty response. Please try again.")
