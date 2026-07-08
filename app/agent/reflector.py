"""
Reflection Agent
----------------
Reviews the generated document and decides whether it is good
enough or should be improved.
"""

from app.prompts.prompts import (
    IMPROVEMENT_PROMPT,
    REFLECTION_PROMPT
)
from app.services.gemini_service import generate_response


def review_document(document: str) -> tuple[str, str]:
    """
    Reviews the generated document.

    Returns
    -------
    ("PASS", "")

    or

    ("FAIL", feedback)
    """

    prompt = REFLECTION_PROMPT.format(
        document=document
    )

    result = generate_response(prompt).strip()

    if result.upper().startswith("PASS"):
        return "PASS", ""

    return "FAIL", result


def improve_document(
    document: str,
    feedback: str
) -> str:
    """
    Improves the document based on reflection feedback.
    """

    prompt = IMPROVEMENT_PROMPT.format(
        document=document,
        feedback=feedback
    )

    return generate_response(prompt)