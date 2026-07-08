"""
Executor Agent
--------------
Generates the business document using both the user's request
and the execution plan created by the Planner.
"""

import json

from app.prompts.prompts import EXECUTOR_PROMPT
from app.services.gemini_service import generate_response


def execute_request(user_request: str, plan: dict) -> str:
    """
    Generates the business document using the execution plan.

    Parameters
    ----------
    user_request : str
        Original user request.

    plan : dict
        Structured execution plan returned by the planner.

    Returns
    -------
    str
        Generated business document.
    """

    execution_plan = json.dumps(
        plan,
        indent=2
    )

    prompt = EXECUTOR_PROMPT.format(
        request=user_request,
        plan=execution_plan
    )

    document = generate_response(prompt)

    return document
    