"""
Planner Agent
-------------
Creates a structured execution plan for the user's request.
"""

import json

from app.prompts.prompts import PLANNER_PROMPT
from app.services.gemini_service import generate_response


def create_plan(user_request: str) -> dict:
    """
    Creates a structured execution plan.

    Returns:
    {
        "document_type": "...",
        "execution_plan": [
            {
                "step": 1,
                "task": "..."
            }
        ]
    }
    """

    prompt = PLANNER_PROMPT.format(request=user_request)

    response = generate_response(prompt)

    try:
        plan = json.loads(response)
        return plan

    except Exception:

        # Fallback plan if the LLM does not return valid JSON
        return {
            "document_type": "Business Document",
            "execution_plan": [
                {
                    "step": 1,
                    "task": "Understand the user request"
                },
                {
                    "step": 2,
                    "task": "Identify the document type"
                },
                {
                    "step": 3,
                    "task": "Generate document content"
                },
                {
                    "step": 4,
                    "task": "Review document"
                },
                {
                    "step": 5,
                    "task": "Prepare final output"
                }
            ]
        }