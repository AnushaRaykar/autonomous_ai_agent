from datetime import datetime
import json

from fastapi import APIRouter, HTTPException

from app.agent.executor import execute_request
from app.agent.planner import create_plan
from app.agent.reflector import (
    improve_document,
    review_document,
)
from app.models.request_models import AgentRequest
from app.services.document_service import create_document
from app.utils.validators import (
    validate_request,
    sanitize_request,
    validate_execution_plan,
    validate_document_type,
)

router = APIRouter()


@router.post("/agent")
def run_agent(request: AgentRequest):
    """
    Main agent endpoint with comprehensive error handling,
    validation, and recovery logic.
    """

    start = datetime.now()
    
    # Sanitize the request
    sanitized_request = sanitize_request(request.request)
    
    # Validate the request against guardrails
    is_valid, error_msg = validate_request(sanitized_request)
    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail=f"Request validation failed: {error_msg}"
        )

    execution_log = []
    reflection_status = "Not completed"
    plan = None
    document = None

    try:
        # Phase 1: Planning
        print("Phase 1: Planning - Creating execution plan...")
        execution_log.append("Planning: Analyzing request and creating execution plan")
        
        try:
            plan = create_plan(sanitized_request)
            
            # Validate the execution plan
            is_valid_plan, plan_error = validate_execution_plan(plan)
            if not is_valid_plan:
                print(f"Plan validation failed: {plan_error}")
                execution_log.append(f"Planning validation failed: {plan_error}")
                # Use fallback plan if generated plan is invalid
                plan = _get_fallback_plan()
                execution_log.append("Using fallback plan")
            
            # Validate and normalize document type
            is_valid_doc_type, normalized_type = validate_document_type(
                plan.get("document_type", "Business Document")
            )
            plan["document_type"] = normalized_type
            
            print(f"✓ Planning complete: {plan['document_type']}")
            print(f"  Steps: {len(plan['execution_plan'])}")
            execution_log.append(f"✓ Plan created with {len(plan['execution_plan'])} steps")
            
        except json.JSONDecodeError as e:
            print(f"Plan JSON parsing failed: {e}")
            execution_log.append(f"Plan parsing error: {e}")
            plan = _get_fallback_plan()
            execution_log.append("Using fallback plan")
            
        except Exception as e:
            print(f"Planning error: {str(e)}")
            execution_log.append(f"Planning error: {str(e)}")
            plan = _get_fallback_plan()
            execution_log.append("Using fallback plan")

        # Phase 2: Execution
        print("Phase 2: Execution - Generating document...")
        execution_log.append("Execution: Generating business document")
        
        try:
            document = execute_request(sanitized_request, plan)
            
            if not document or len(document.strip()) < 20:
                raise Exception("Generated document is too short or empty")
            
            print(f"✓ Execution complete: {len(document)} characters")
            execution_log.append(f"✓ Document generated: {len(document)} characters")
            
        except Exception as e:
            print(f"Execution error: {str(e)}")
            execution_log.append(f"Execution error: {str(e)}")
            raise

        # Phase 3: Reflection & Improvement
        print("Phase 3: Reflection - Reviewing document quality...")
        execution_log.append("Reflection: Reviewing document quality")
        
        try:
            status, feedback = review_document(document)
            
            if status == "FAIL":
                print(f"Document review failed: {feedback}")
                execution_log.append(f"Initial review: FAIL - {feedback[:100]}...")
                
                print("Improving document...")
                try:
                    document = improve_document(document, feedback)
                    reflection_status = "Improved after reflection"
                    execution_log.append("✓ Document improved after review")
                    
                except Exception as improve_error:
                    print(f"Improvement failed: {str(improve_error)}")
                    execution_log.append(f"Improvement attempt failed: {str(improve_error)}")
                    reflection_status = "Failed but using generated document"
            else:
                reflection_status = "Passed quality checks"
                execution_log.append("✓ Document passed quality checks")
                
        except Exception as e:
            print(f"Reflection error: {str(e)}")
            execution_log.append(f"Reflection error (non-critical): {str(e)}")
            reflection_status = "Reflection skipped due to error"

        # Phase 4: Document Generation
        print("Phase 4: Document Generation - Creating Word document...")
        execution_log.append("Document Generation: Creating DOCX file")
        
        try:
            filename, filepath = create_document(document)
            print(f"✓ DOCX generated: {filename}")
            execution_log.append(f"✓ DOCX file generated: {filename}")
            
        except Exception as e:
            print(f"Document generation error: {str(e)}")
            execution_log.append(f"Document generation error: {str(e)}")
            raise

    except Exception as e:
        # Critical error - return error response
        processing_time = round(
            (datetime.now() - start).total_seconds(),
            2
        )
        
        raise HTTPException(
            status_code=500,
            detail={
                "error": str(e),
                "phase": "Agent processing",
                "execution_log": execution_log,
                "processing_time": f"{processing_time} sec"
            }
        )

    # Success response
    processing_time = round(
        (datetime.now() - start).total_seconds(),
        2
    )

    return {
        "status": "success",
        "document_type": plan.get("document_type", "Business Document"),
        "execution_plan": plan.get("execution_plan", []),
        "reflection": reflection_status,
        "document_name": filename,
        "download_path": filepath,
        "processing_time": f"{processing_time} sec",
        "execution_log": execution_log
    }


def _get_fallback_plan():
    """
    Returns a fallback execution plan when plan generation fails.
    """
    return {
        "document_type": "Business Document",
        "execution_plan": [
            {
                "step": 1,
                "task": "Analyze requirements and define structure"
            },
            {
                "step": 2,
                "task": "Create executive summary"
            },
            {
                "step": 3,
                "task": "Develop main content sections"
            },
            {
                "step": 4,
                "task": "Add conclusions and recommendations"
            },
            {
                "step": 5,
                "task": "Review and finalize document"
            }
        ]
    }