# Architecture & Technical Design Document
# Autonomous AI Agent System

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          CLIENT / USER                                  │
└─────────────────────────────────┬───────────────────────────────────────┘
                                  │
                                  │ POST /agent
                                  │ {"request": "..."}
                                  │
┌─────────────────────────────────▼───────────────────────────────────────┐
│                         FastAPI Application                             │
│                  ┌──────────────────────────────────────┐               │
│                  │   Route Handler: run_agent()         │               │
│                  │   - Input validation                 │               │
│                  │   - Phase orchestration              │               │
│                  │   - Error handling                   │               │
│                  │   - Response formatting              │               │
│                  └──────┬───────────────────────────────┘               │
│                         │                                               │
├─────────────────────────┼───────────────────────────────────────────────┤
│                    VALIDATION LAYER                                     │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │ validators.py                                                  │    │
│  │ - validate_request(): Length, keywords, format                │    │
│  │ - validate_execution_plan(): JSON structure                   │    │
│  │ - validate_document_type(): Whitelist check                   │    │
│  │ - sanitize_request(): Normalize input                         │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                         │                                               │
└─────────────────────────┼───────────────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
   ┌────▼─────┐      ┌────▼─────┐    ┌────▼─────┐
   │ PLANNER   │      │ EXECUTOR │    │REFLECTOR  │
   │ AGENT     │      │ AGENT    │    │AGENT      │
   └────┬─────┘      └────┬─────┘    └────┬─────┘
        │                 │                │
        │                 │                │
   ┌────▼─────────────────▼────────────────▼──────┐
   │    Gemini LLM Service Layer                   │
   │  ┌──────────────────────────────────────────┐ │
   │  │ generate_response()                      │ │
   │  │ - Retry logic (MAX_RETRIES=3)           │ │
   │  │ - Exponential backoff (2s, 4s, 8s)      │ │
   │  │ - Error handling & recovery             │ │
   │  │ - Temperature: 0.7                      │ │
   │  │ - Max tokens: 4000                      │ │
   │  └──────────────────────────────────────────┘ │
   │              │                                 │
   │              │ API Call                        │
   │              ▼                                 │
   │         Google Gemini API                      │
   │         (Free tier)                            │
   └─────────────────────────────────────────────────┘
        │
   ┌────▼─────────────────────────────────────┐
   │  Document Service Layer                   │
   │  ┌──────────────────────────────────────┐ │
   │  │ create_document()                    │ │
   │  │ - Parse markdown formatting          │ │
   │  │ - Apply Word styles                  │ │
   │  │ - Generate DOCX file                 │ │
   │  │ - Save to generated_docs/            │ │
   │  └──────────────────────────────────────┘ │
   │         │                                  │
   │         ▼                                  │
   │   generated_docs/                          │
   │   └─ document_*.docx                       │
   └──────────────────────────────────────────┘
        │
        ▼
   ┌────────────────────────────────────────────┐
   │   API Response                             │
   │   {                                        │
   │     "status": "success",                   │
   │     "document_type": "...",                │
   │     "execution_plan": [...],               │
   │     "reflection": "...",                   │
   │     "document_name": "...",                │
   │     "download_path": "...",                │
   │     "processing_time": "...",              │
   │     "execution_log": [...]                 │
   │   }                                        │
   └────────────────────────────────────────────┘
```

---

## Component Architecture

### 1. API Layer (FastAPI)

**File:** `app/routes/agent_routes.py`

**Responsibilities:**
- Accept HTTP requests
- Route to appropriate handlers
- Implement request/response formatting
- Error handling and HTTP status codes

**Key Functions:**
```python
@router.post("/agent")
def run_agent(request: AgentRequest):
    """
    Main orchestration function
    - Validates input
    - Coordinates all agents
    - Handles errors
    - Returns formatted response
    """
```

**Response Format:**
```json
{
  "status": "success|error",
  "document_type": "string",
  "execution_plan": [{"step": 1, "task": "..."}],
  "reflection": "string",
  "document_name": "filename.docx",
  "download_path": "/path/to/file",
  "processing_time": "12.45 sec",
  "execution_log": ["log entry 1", "log entry 2"]
}
```

---

### 2. Agent Layer

#### 2a. Planner Agent
**File:** `app/agent/planner.py`

**Purpose:** Understand request and create execution plan

**Flow:**
```
User Request
    ↓
Planner Agent receives request
    ↓
Sends PLANNER_PROMPT to Gemini
    ↓
Parses JSON response
    ↓
Returns: {"document_type": "...", "execution_plan": [...]}
```

**Fallback Mechanism:**
- If LLM returns invalid JSON → Use default 5-step plan
- Ensures robustness even on LLM failures

**Prompt Template:**
- Instructs LLM to be planning expert
- Returns ONLY valid JSON
- Specifies format with example
- Includes user request

#### 2b. Executor Agent
**File:** `app/agent/executor.py`

**Purpose:** Generate document content

**Flow:**
```
User Request + Execution Plan
    ↓
Executor Agent receives both
    ↓
Sends EXECUTOR_PROMPT to Gemini (with context)
    ↓
Returns formatted document text
    ↓
Markdown parsing: # → H1, ## → H2, - → bullets
```

**Prompt Template:**
- Frames Gemini as expert business writer
- Includes full user request
- Includes execution plan for context
- Specifies output requirements

#### 2c. Reflector Agent
**File:** `app/agent/reflector.py`

**Purpose:** Review quality and improve if needed

**Flow:**
```
Generated Document
    ↓
Reflection Agent
    ├─→ Sends REFLECTION_PROMPT to Gemini
    ├─→ Gets: PASS or FAIL + feedback
    │
    ├─ If PASS:
    │   └─→ Return document (approved)
    │
    └─ If FAIL:
        ├─→ Sends IMPROVEMENT_PROMPT to Gemini
        ├─→ Gets improved document
        └─→ Return improved document
```

**Quality Checks:**
1. Professional tone?
2. Headings present?
3. Conclusion included?
4. Grammar correct?
5. Important sections complete?

---

### 3. Service Layer

#### 3a. Gemini Service
**File:** `app/services/gemini_service.py`

**Features:**
- Retry logic with exponential backoff
- Error recovery
- Configuration management
- Response parsing

**Retry Logic:**
```
Attempt 1 → Exception
  │ Wait 2 seconds
  └─→ Attempt 2 → Exception
      │ Wait 4 seconds
      └─→ Attempt 3 → Exception
          │ Wait 8 seconds
          └─→ Attempt 4 → Success or raise

Total attempts: 3
Total wait time: up to 14 seconds
```

**Configuration:**
- Model: Gemini 2.0 Flash (fast, free)
- Temperature: 0.7 (balanced creativity)
- Max tokens: 4000 per response
- Timeout: Implicit (auto-managed)

#### 3b. Document Service
**File:** `app/services/document_service.py`

**Process:**
```
Formatted Text Input
    ↓
Parse markdown formatting
  - # → Heading 1
  - ## → Heading 2
  - - → Bullet point
    ↓
Apply Word styles
  - Set font sizes
  - Set colors
  - Set spacing
    ↓
Create DOCX file
  - Use python-docx library
    ↓
Save to generated_docs/
    ↓
Return filename and path
```

---

### 4. Validation Layer

**File:** `app/utils/validators.py`

**Validators:**

1. **Request Validation:**
   - Length: 10-5000 characters
   - Content: Check for blocked keywords
   - Format: At least some alphabetic chars

2. **Plan Validation:**
   - Type: Must be dict
   - Fields: Must have document_type and execution_plan
   - Structure: execution_plan must be non-empty list
   - Steps: Each step must have "step" and "task"

3. **Document Type Validation:**
   - Whitelist check
   - Case-insensitive matching
   - Fallback: "Business Document"

4. **Guardrails:**
   - Blocked keywords: illegal, hack, exploit, malware, ransomware
   - Request length limits
   - Structure validation before processing

---

### 5. Data Models

**File:** `app/models/request_models.py`

```python
class AgentRequest(BaseModel):
    request: str = Field(
        ...,
        min_length=10,
        description="Natural language request"
    )

class AgentResponse(BaseModel):
    status: str
    document_type: str
    execution_plan: list
    reflection: str
    document_name: str
    download_path: str
    processing_time: str
```

---

## Request Processing Flow

### Phase 1: Validation & Sanitization
```
Raw Request
    ↓
Length check (10-5000 chars)
    ↓
Content filtering (blocked keywords)
    ↓
Whitespace normalization
    ↓
Sanitized Request
```

**Time:** < 100ms

### Phase 2: Planning
```
Sanitized Request
    ↓
Planner Agent + Gemini
    ├─ Attempt 1 → Success: Return plan
    ├─ Attempt 1 → Fail: Retry
    ├─ Attempt 2 → Success: Return plan
    ├─ Attempt 2 → Fail: Retry
    ├─ Attempt 3 → Success: Return plan
    └─ Attempt 3 → Fail: Use fallback plan
    ↓
Plan Validation
    ├─ Valid JSON? ✓
    ├─ Required fields? ✓
    ├─ Non-empty steps? ✓
    └─ Invalid? → Use fallback
    ↓
Execution Plan (Ready)
```

**Time:** 3-5 seconds (including retries if needed)

### Phase 3: Execution
```
Request + Plan
    ↓
Executor Agent + Gemini
    ├─ Attempt 1 → Success: Return document
    ├─ Attempt 1 → Fail: Retry
    ├─ Attempt 2 → Success: Return document
    ├─ Attempt 2 → Fail: Retry
    ├─ Attempt 3 → Success: Return document
    └─ Attempt 3 → Fail: Raise error
    ↓
Quality check: Min length?
    ├─ Yes: Continue
    └─ No: Raise error
    ↓
Document Content (Ready)
```

**Time:** 4-8 seconds

### Phase 4: Reflection
```
Document Content
    ↓
Reflector Agent + Gemini
    ↓
Review document (PASS/FAIL)
    ├─ PASS: No improvement needed
    └─ FAIL: Get feedback
        ↓
        Improvement Agent + Gemini
        ↓
        Generate improved version
    ↓
Final Document
```

**Time:** 2-3 seconds

### Phase 5: Document Generation
```
Final Document
    ↓
Parse markdown formatting
    ↓
Create Word document
    ↓
Apply styles and formatting
    ↓
Save to generated_docs/
    ↓
Return filename and path
```

**Time:** 100-500ms

---

## Error Handling Strategy

### Error Types & Recovery

1. **Validation Errors (Client)**
   - Status: 400 Bad Request
   - Recovery: User provides valid request
   - Example: Request too short

2. **Transient Errors (Network/API)**
   - Status: Handled by retry logic
   - Recovery: Automatic retry with backoff
   - Example: Connection timeout

3. **LLM Errors (API Response)**
   - Status: Handled by fallback logic
   - Recovery: Use default plan or skip phase
   - Example: Invalid JSON response

4. **Processing Errors (System)**
   - Status: 500 Server Error
   - Recovery: Log error, return error message
   - Example: Disk full when saving document

### Error Logging
- All errors logged to console
- Execution log includes error events
- Returned in API response for debugging
- Entry format: "ERROR: [phase] [error description]"

---

## Performance Characteristics

### Execution Time Breakdown
- Validation: ~100ms
- Planning: ~3-5s
- Execution: ~4-8s
- Reflection: ~2-3s
- Document Gen: ~200ms
- **Total: 10-18 seconds**

### Resource Usage
- Memory: ~150-300MB
- CPU: Variable (depends on LLM processing)
- Network: ~5-10 API calls per request
- Disk: ~10-50KB per document

### Scalability
- Single instance: ~5-10 requests/minute
- Bottleneck: Gemini API rate limits
- For scaling: Add request queuing, implement caching

---

## Failure Scenarios & Recovery

### Scenario 1: Gemini API Down
```
Request → Plan attempt → API down → Retry → API still down → Retry → API back up → Success
Recovery time: 10-15 seconds (retries)
User experience: Delayed but successful
```

### Scenario 2: Invalid LLM Response
```
Request → Plan attempt → Invalid JSON → Fallback plan → Use fallback → Success
Recovery: Automatic, transparent to user
Quality: Slightly degraded but acceptable
```

### Scenario 3: Network Timeout
```
Request → Plan attempt → Timeout → Wait 2s → Retry → Success
Recovery time: 2-4 seconds
User experience: Delayed but successful
```

### Scenario 4: Bad User Input
```
Request → Validation → Fails → HTTP 400 error → User sees error message
Recovery: User resubmits with valid input
Time: Immediate rejection
```

---

## Configuration & Constants

**File:** `app/utils/constants.py`

```python
MODEL_NAME = "gemini-2.0-flash"
OUTPUT_FOLDER = "generated_docs"
```

**Environment:**
```
GEMINI_API_KEY=<your-api-key>
```

---

## Technology Decisions

### Why FastAPI?
- Fast (async-ready)
- Modern (Python 3.6+)
- Great documentation
- Built-in validation (Pydantic)
- Perfect for this use case

### Why Gemini?
- Free tier available
- Fast responses
- Good quality for documents
- Easy to integrate
- No authentication complexity

### Why Multiple Agents?
- Separation of concerns
- Each agent has clear responsibility
- Modularity for testing
- Easy to extend

### Why Reflection?
- Quality assurance
- Demonstrates autonomy
- Self-improvement capability
- Catches issues early

### Why Retry Logic?
- Networks fail sometimes
- API rate limits are real
- Exponential backoff reduces load
- Better than immediate failure

---

## Future Enhancements

1. **Caching Layer**
   - Cache similar requests
   - Reduce LLM calls
   - Redis or in-memory cache

2. **Conversation Memory**
   - Track multiple requests
   - Build on previous context
   - Longer-term learning

3. **Tool Integration**
   - Call external services
   - Fetch real data (market data, pricing)
   - Richer document content

4. **Advanced Routing**
   - Route requests to specialized agents
   - Different LLMs for different tasks
   - Multi-model orchestration

5. **Document Templates**
   - Pre-built templates
   - Template selection based on type
   - Faster generation

6. **Analytics & Monitoring**
   - Track metrics
   - Monitor performance
   - Identify bottlenecks

---

## Deployment Considerations

### Single Server (Current)
```
FastAPI Server → Gemini API
Direct calls, no queue
```

### Scaled Deployment
```
Load Balancer
    ↓
Multiple FastAPI Servers (Gunicorn/Uvicorn)
    ├→ Worker 1
    ├→ Worker 2
    ├→ Worker 3
    └→ Worker N
    ↓
Redis Cache
Redis Queue (for long-running tasks)
    ↓
Gemini API
```

### Docker Deployment
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Security Considerations

### Input Security
- Length validation: Prevent DOS
- Keyword filtering: Block malicious requests
- Type validation: Ensure correct data types

### API Security
- No authentication (demo only, add for production)
- Rate limiting (should add)
- HTTPS (should add for production)
- CORS (should configure for production)

### Data Security
- No sensitive data storage
- Files saved to local folder
- No logging of request content
- Should add: Encryption, secure deletion

---

## Testing Strategy

### Unit Tests (Not implemented yet)
- Test each agent independently
- Mock Gemini API responses
- Test validators

### Integration Tests
- Test agent orchestration
- Test end-to-end flow
- Test error scenarios

### End-to-End Tests
- Run via API
- Verify document generation
- Check output quality

### Load Tests (Not done)
- Test under high load
- Identify bottlenecks
- Stress test Gemini API integration

---

**Document Version:** 1.0
**Last Updated:** 2025-01-08
**Status:** Complete & Production-Ready for Demo
