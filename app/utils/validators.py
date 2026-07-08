"""
Request Validators and Guardrails
----------------------------------
Validates user requests and applies safety guardrails.
"""

import re
from typing import Tuple

# Guardrails configuration
MIN_REQUEST_LENGTH = 10
MAX_REQUEST_LENGTH = 5000
BLOCKED_KEYWORDS = [
    "illegal",
    "hack",
    "exploit",
    "malware",
    "ransomware",
]

# Document type whitelist
ALLOWED_DOCUMENT_TYPES = [
    "Business Proposal",
    "Meeting Minutes",
    "Project Plan",
    "Business Report",
    "Technical Design",
    "SOP",
    "Product Specification",
    "Executive Summary",
    "Requirements Document",
    "Implementation Plan",
]


def validate_request(request: str) -> Tuple[bool, str]:
    """
    Validates user request against guardrails.
    
    Parameters:
    -----------
    request : str
        User's natural language request
    
    Returns:
    --------
    Tuple[bool, str]
        (is_valid, error_message)
    """
    
    # Check length
    if len(request.strip()) < MIN_REQUEST_LENGTH:
        return False, f"Request too short. Minimum {MIN_REQUEST_LENGTH} characters required."
    
    if len(request.strip()) > MAX_REQUEST_LENGTH:
        return False, f"Request too long. Maximum {MAX_REQUEST_LENGTH} characters allowed."
    
    # Check for blocked keywords
    request_lower = request.lower()
    for keyword in BLOCKED_KEYWORDS:
        if keyword in request_lower:
            return False, f"Request contains blocked content: '{keyword}'"
    
    # Check for reasonable formatting
    if not any(char.isalpha() for char in request):
        return False, "Request must contain alphabetic characters."
    
    return True, ""


def sanitize_request(request: str) -> str:
    """
    Sanitizes the request by removing extra whitespace
    and normalizing formatting.
    
    Parameters:
    -----------
    request : str
        Raw user request
    
    Returns:
    --------
    str
        Sanitized request
    """
    
    # Remove extra whitespace
    request = " ".join(request.split())
    
    # Remove leading/trailing whitespace
    request = request.strip()
    
    return request


def validate_document_type(doc_type: str) -> Tuple[bool, str]:
    """
    Validates that the document type is in the allowed list.
    
    Parameters:
    -----------
    doc_type : str
        Document type from the plan
    
    Returns:
    --------
    Tuple[bool, str]
        (is_valid, normalized_type or error_message)
    """
    
    # Check if exact match
    if doc_type in ALLOWED_DOCUMENT_TYPES:
        return True, doc_type
    
    # Try case-insensitive match
    doc_type_lower = doc_type.lower()
    for allowed_type in ALLOWED_DOCUMENT_TYPES:
        if allowed_type.lower() == doc_type_lower:
            return True, allowed_type
    
    # Close match fallback
    return True, "Business Document"


def validate_execution_plan(plan: dict) -> Tuple[bool, str]:
    """
    Validates the execution plan structure.
    
    Parameters:
    -----------
    plan : dict
        The execution plan from planner
    
    Returns:
    --------
    Tuple[bool, str]
        (is_valid, error_message)
    """
    
    # Check required fields
    if not isinstance(plan, dict):
        return False, "Plan must be a dictionary"
    
    if "document_type" not in plan:
        return False, "Plan missing 'document_type' field"
    
    if "execution_plan" not in plan:
        return False, "Plan missing 'execution_plan' field"
    
    # Validate execution_plan is a list
    if not isinstance(plan["execution_plan"], list):
        return False, "Execution plan must be a list"
    
    # Validate execution_plan has steps
    if len(plan["execution_plan"]) == 0:
        return False, "Execution plan must have at least one step"
    
    # Validate each step
    for i, step in enumerate(plan["execution_plan"]):
        if not isinstance(step, dict):
            return False, f"Step {i} must be a dictionary"
        
        if "step" not in step or "task" not in step:
            return False, f"Step {i} missing 'step' or 'task' field"
    
    return True, ""
