# Design Document: Real Estate Management Chatbot

## Overview

The Real Estate Management Chatbot is a multi-agent conversational system built using [LangGraph](https://langchain-ai.github.io/langgraph/), a framework for orchestrating multiple AI agents in a state machine architecture. The system enables tenants to interact naturally with lease information, access personal data, and submit complaints or maintenance requests.

The architecture follows a supervisor pattern where an intent recognition agent routes conversations to specialized agents based on user intent. Each agent is responsible for a specific domain (lease retrieval, API data access, complaint handling, maintenance handling), and agents communicate through a shared conversation state managed by LangGraph.

**Key Technologies:**
- **LangGraph**: Multi-agent orchestration framework (state machine-based workflow)
- **Weaviate**: Vector database for semantic search over lease documents
- **Python**: Implementation language
- **LLM Integration**: For natural language understanding and generation
- **Email**: For routing complaints and maintenance requests

## Architecture

### High-Level Architecture

The system uses a **supervisor multi-agent pattern** where:
1. User messages enter through a conversation interface
2. An **Intent Recognizer Agent** classifies the user's intent
3. Based on intent, the system routes to specialized agents:
   - **Lease Retrieval Agent**: Queries Weaviate for lease information
   - **Customer Data Agent**: Queries fake API for tenant-specific data
   - **Complaint Agent**: Collects and routes complaints via email
   - **Maintenance Agent**: Collects and routes maintenance requests via email
4. Agents update shared conversation state
5. Responses flow back to the user

### LangGraph State Machine

```
┌─────────────┐
│   START     │
└──────┬──────┘
       │
       v
┌─────────────────────┐
│ Intent Recognizer   │
│     Agent           │
└──────┬──────────────┘
       │
       ├──────────────┬──────────────┬──────────────┐
       v              v              v              v
┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
│  Lease   │   │ Customer │   │Complaint │   │Mainten-  │
│Retrieval │   │   Data   │   │  Agent   │   │ance Agent│
│  Agent   │   │  Agent   │   │          │   │          │
└────┬─────┘   └────┬─────┘   └────┬─────┘   └────┬─────┘
     │              │              │              │
     └──────────────┴──────────────┴──────────────┘
                    │
                    v
            ┌───────────────┐
            │   Reviewer    │
            │     Node      │
            └───────┬───────┘
                    │
                    ├─────────────┐
                    │             │
                    v             v
            ┌───────────┐   ┌───────────┐
            │ Response  │   │ Corrector │
            │Generation │   │   Node    │
            └─────┬─────┘   └─────┬─────┘
                  │               │
                  │               v
                  │         ┌───────────┐
                  │         │ Response  │
                  │         │Generation │
                  │         └─────┬─────┘
                  │               │
                  └───────────────┘
                          │
                          v
                  ┌───────────────┐
                  │      END      │
                  └───────────────┘
```

### Data Flow

1. **User Input** → Intent Recognizer
2. **Intent Classification** → Route to appropriate agent
3. **Agent Processing**:
   - Lease Agent → Weaviate query → Semantic search results
   - Customer Agent → Fake API call → Tenant data
   - Complaint Agent → Collect details → Email router
   - Maintenance Agent → Collect details → Email router
4. **Reviewer Node** → Validate response quality and correctness
5. **Decision Point**:
   - If response is correct → Response Generation → User
   - If response needs correction → Corrector Node → Response Generation → User
6. **State Update** → Shared conversation state

## Components and Interfaces

### 1. Intent Recognizer Agent

**Purpose**: Classify user intent and route to appropriate specialized agent.

**Interface**:
```python
class IntentRecognizerAgent:
    def classify_intent(self, message: str, conversation_history: List[Message]) -> Intent
    def route_to_agent(self, intent: Intent) -> str  # Returns agent name
```

**Intent Types**:
- `LEASE_QUESTION`: Questions about lease rules and policies
- `PERSONAL_DATA`: Requests for tenant-specific information
- `COMPLAINT`: Complaint submission
- `MAINTENANCE_REQUEST`: Maintenance request submission
- `CLARIFICATION_NEEDED`: Ambiguous intent requiring clarification

**Implementation Approach**:
- Use LLM with few-shot prompting to classify intent
- Maintain conversation context for multi-turn disambiguation
- Return confidence score with classification
- If confidence < 0.7, request clarification

### 2. Lease Retrieval Agent

**Purpose**: Answer questions about lease rules using semantic search over lease documents.

**Interface**:
```python
class LeaseRetrievalAgent:
    def __init__(self, weaviate_client: WeaviateClient)
    def retrieve_lease_info(self, query: str) -> LeaseResponse
    def format_response(self, chunks: List[DocumentChunk]) -> str
```

**Weaviate Integration**:
- Collection name: `LeaseDocuments`
- Vector embedding: Use OpenAI embeddings or similar
- Search method: **Hybrid search** combining BM25 (keyword-based) and vector search (semantic)
- Ranking: Use **Reciprocal Rank Fusion (RRF)** to combine results from both search methods
- Return top 3 most relevant chunks after RRF ranking

**Hybrid Search Approach**:
1. Perform BM25 keyword search on lease documents
2. Perform vector semantic search using embeddings
3. Apply RRF to merge and rank results from both methods
4. RRF formula: `RRF_score = Σ(1 / (k + rank_i))` where k=60 (standard constant)
5. Return top-ranked chunks based on combined RRF scores

**Response Generation**:
- Synthesize retrieved chunks into coherent answer
- Cite document sections when possible
- Handle cases where no relevant information found

### 3. Customer Data Agent

**Purpose**: Retrieve tenant-specific data from simulated API.

**Interface**:
```python
class CustomerDataAgent:
    def __init__(self, api_client: FakeCustomerAPI)
    def get_tenant_data(self, tenant_id: str, data_type: str) -> CustomerData
    def format_data_response(self, data: CustomerData) -> str
```

**Fake API Structure**:
```python
class FakeCustomerAPI:
    def get_lease_end_date(self, tenant_id: str) -> datetime
    def get_payment_info(self, tenant_id: str) -> PaymentInfo
    def get_debit_order_status(self, tenant_id: str) -> DebitOrderStatus
```

**Data Types**:
- Lease end date
- Payment information (amount, frequency, next payment)
- Debit order status (active/inactive, bank details)
- Tenant contact information

### 4. Complaint Agent

**Purpose**: Collect complaint details through conversation and route via email.

**Interface**:
```python
class ComplaintAgent:
    def __init__(self, email_router: EmailRouter)
    def collect_complaint_details(self, state: ConversationState) -> Complaint
    def confirm_submission(self, complaint: Complaint) -> bool
    def submit_complaint(self, complaint: Complaint) -> SubmissionResult
```

**Complaint Data Model**:
```python
class Complaint(BaseModel):
    tenant_id: str
    category: Literal["noise", "maintenance", "neighbor", "billing", "other"]
    description: str = Field(min_length=10, max_length=1000)
    urgency: Literal["low", "medium", "high"]
    timestamp: datetime = Field(default_factory=datetime.now)
```

**Collection Flow**:
1. Ask for complaint category
2. Ask for detailed description
3. Ask for urgency level
4. Confirm all details with tenant
5. Submit via email if confirmed

### 5. Maintenance Agent

**Purpose**: Collect maintenance request details and route via email.

**Interface**:
```python
class MaintenanceAgent:
    def __init__(self, email_router: EmailRouter)
    def collect_maintenance_details(self, state: ConversationState) -> MaintenanceRequest
    def confirm_submission(self, request: MaintenanceRequest) -> bool
    def submit_request(self, request: MaintenanceRequest) -> SubmissionResult
```

**Maintenance Request Data Model**:
```python
class MaintenanceRequest(BaseModel):
    tenant_id: str
    issue_type: Literal["plumbing", "electrical", "hvac", "appliance", "structural", "other"]
    location: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=10, max_length=1000)
    urgency: Literal["low", "medium", "high", "emergency"]
    timestamp: datetime = Field(default_factory=datetime.now)
```

**Collection Flow**:
1. Ask for issue type
2. Ask for location
3. Ask for detailed description
4. Ask for urgency level
5. Confirm all details with tenant
6. Submit via email if confirmed

### 6. Email Router

**Purpose**: Send complaints and maintenance requests via email.

**Interface**:
```python
class EmailRouter:
    def __init__(self, smtp_config: SMTPConfig)
    def send_complaint(self, complaint: Complaint) -> EmailResult
    def send_maintenance_request(self, request: MaintenanceRequest) -> EmailResult
    def format_email(self, data: Union[Complaint, MaintenanceRequest]) -> Email
```

**Email Configuration**:
- Management email: Configurable via environment variable
- Maintenance email: Configurable via environment variable
- SMTP settings: Host, port, credentials

**Email Format**:
- Subject: `[COMPLAINT] {category}` or `[MAINTENANCE] {issue_type}`
- Body: Structured format with all details
- Include tenant ID, timestamp, urgency, description

### 7. Reviewer Node

**Purpose**: Validate response quality and correctness before sending to the user.

**Interface**:
```python
class ReviewerNode:
    def __init__(self, llm_client: LLMClient)
    def review_response(self, response: str, context: ConversationState) -> ReviewResult
    def check_accuracy(self, response: str, source_data: Any) -> bool
    def check_completeness(self, response: str, user_query: str) -> bool
```

**Review Criteria**:
1. **Accuracy**: Response matches source data (Weaviate chunks, API data)
2. **Completeness**: Response addresses all parts of user query
3. **Relevance**: Response is relevant to the user's intent
4. **Tone**: Response maintains professional, helpful tone
5. **No Hallucination**: Response doesn't include information not in source data

**Review Process**:
- Use LLM to evaluate response against each criterion
- Score each criterion (0.0 to 1.0)
- Return pass/fail decision with detailed reasoning
- **If pass**: Include `pass_reason` explaining why response meets quality standards
- **If fail**: Include `fail_reason` explaining specific quality issues and which criteria failed
- Include individual `criteria_scores` for traceability
- If pass → Route to Response Generation
- If fail → Route to Corrector Node with identified issues

**Review Result Model**:
```python
class ReviewResult(BaseModel):
    passed: bool
    issues: list[str] = Field(default_factory=list)  # Specific issues found
    suggestions: list[str] = Field(default_factory=list)  # How to fix issues
    confidence: float = Field(ge=0.0, le=1.0)  # Overall confidence in review
    pass_reason: str | None = None  # Detailed explanation when review passes
    fail_reason: str | None = None  # Detailed explanation when review fails
    criteria_scores: Dict[str, float] = Field(default_factory=dict)  # Score per criterion
```

**Example Pass Result**:
```python
ReviewResult(
    passed=True,
    confidence=0.92,
    pass_reason="Response accurately cites lease section 4.2 regarding pet policy, "
                "addresses all parts of user's question about breed restrictions, "
                "maintains professional tone, and contains no unsupported claims.",
    criteria_scores={
        "accuracy": 0.95,
        "completeness": 0.90,
        "relevance": 0.93,
        "tone": 0.88,
        "no_hallucination": 1.0
    }
)
```

**Example Fail Result**:
```python
ReviewResult(
    passed=False,
    confidence=0.85,
    fail_reason="Response fails accuracy criterion (score: 0.45). The response states "
                "pets under 20lbs are allowed, but source document specifies 25lbs. "
                "Also fails completeness (score: 0.60) by not addressing the user's "
                "question about registration requirements.",
    issues=[
        "Incorrect weight limit stated (20lbs vs 25lbs in source)",
        "Missing information about pet registration requirements"
    ],
    suggestions=[
        "Correct weight limit to 25lbs as stated in lease section 4.2",
        "Add information about registration from lease section 4.3"
    ],
    criteria_scores={
        "accuracy": 0.45,
        "completeness": 0.60,
        "relevance": 0.85,
        "tone": 0.90,
        "no_hallucination": 0.80
    }
)
```

### 8. Corrector Node

**Purpose**: Fix identified issues in responses before sending to user.

**Interface**:
```python
class CorrectorNode:
    def __init__(self, llm_client: LLMClient)
    def correct_response(self, response: str, review_result: ReviewResult, context: ConversationState) -> str
    def apply_corrections(self, response: str, issues: list[str]) -> str
```

**Correction Strategies**:
1. **Accuracy Issues**: Re-query source data and regenerate response
2. **Completeness Issues**: Add missing information from context
3. **Relevance Issues**: Refocus response on user's actual question
4. **Tone Issues**: Rephrase to be more professional/helpful
5. **Hallucination Issues**: Remove unsupported claims, stick to source data

**Correction Process**:
- Receive response and review result with detailed fail_reason, issues, and suggestions
- Use criteria_scores to prioritize which issues to address first (lowest scores)
- Apply targeted corrections based on issue types and suggestions
- Generate corrected response
- Route back to Response Generation (no re-review to avoid loops)

**Logging for Traceability**:
- Log original response
- Log complete ReviewResult (including pass_reason or fail_reason)
- Log corrected response
- Log correction strategy applied
- This enables full tracing of why responses were accepted or corrected

**Safeguards**:
- Maximum 1 correction attempt per response (prevent infinite loops)
- If correction fails, return fallback message with apology
- Log all corrections for quality monitoring

### 9. LangGraph Orchestrator

**Purpose**: Manage state machine and agent transitions.

**Interface**:
```python
class ChatbotOrchestrator:
    def __init__(self, agents: Dict[str, Agent])
    def create_graph(self) -> StateGraph
    def process_message(self, message: str, session_id: str) -> str
```

**State Definition**:
```python
class ConversationState(BaseModel):
    messages: list[Message] = Field(default_factory=list)
    current_intent: Intent | None = None
    current_agent: str | None = None
    collected_data: Dict[str, Any] = Field(default_factory=dict)
    tenant_id: str
    session_id: str
```

**Graph Edges**:
- START → Intent Recognizer
- Intent Recognizer → Lease Agent (if LEASE_QUESTION)
- Intent Recognizer → Customer Agent (if PERSONAL_DATA)
- Intent Recognizer → Complaint Agent (if COMPLAINT)
- Intent Recognizer → Maintenance Agent (if MAINTENANCE_REQUEST)
- All agents → Reviewer Node
- Reviewer Node → Response Generation (if review passed)
- Reviewer Node → Corrector Node (if review failed)
- Corrector Node → Response Generation
- Response Generation → END

## Data Models

All data models use Pydantic's `BaseModel` for validation, serialization, and type safety.

### Message
```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
```

### Intent
```python
from enum import Enum
from typing import Dict, Any

class IntentType(str, Enum):
    LEASE_QUESTION = "lease_question"
    PERSONAL_DATA = "personal_data"
    COMPLAINT = "complaint"
    MAINTENANCE_REQUEST = "maintenance_request"
    CLARIFICATION_NEEDED = "clarification_needed"

class Intent(BaseModel):
    type: IntentType
    confidence: float = Field(ge=0.0, le=1.0)
    entities: Dict[str, Any] = Field(default_factory=dict)
```

### LeaseResponse
```python
class LeaseResponse(BaseModel):
    answer: str
    source_chunks: list["DocumentChunk"]
    confidence: float = Field(ge=0.0, le=1.0)
```

### DocumentChunk
```python
class DocumentChunk(BaseModel):
    content: str
    section: str
    similarity_score: float = Field(ge=0.0, le=1.0)
    bm25_score: float = Field(default=0.0)
    rrf_score: float = Field(default=0.0)
```

### CustomerData
```python
class CustomerData(BaseModel):
    tenant_id: str
    lease_end_date: datetime | None = None
    payment_info: "PaymentInfo | None" = None
    debit_order_status: "DebitOrderStatus | None" = None
```

### PaymentInfo
```python
class PaymentInfo(BaseModel):
    amount: float = Field(gt=0)
    frequency: Literal["monthly", "quarterly"]
    next_payment_date: datetime
    payment_method: str
```

### DebitOrderStatus
```python
class DebitOrderStatus(BaseModel):
    active: bool
    bank_name: str
    account_last_four: str = Field(min_length=4, max_length=4)
```

### Complaint
```python
class Complaint(BaseModel):
    tenant_id: str
    category: Literal["noise", "maintenance", "neighbor", "billing", "other"]
    description: str = Field(min_length=10, max_length=1000)
    urgency: Literal["low", "medium", "high"]
    timestamp: datetime = Field(default_factory=datetime.now)
```

### MaintenanceRequest
```python
class MaintenanceRequest(BaseModel):
    tenant_id: str
    issue_type: Literal["plumbing", "electrical", "hvac", "appliance", "structural", "other"]
    location: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=10, max_length=1000)
    urgency: Literal["low", "medium", "high", "emergency"]
    timestamp: datetime = Field(default_factory=datetime.now)
```

### EmailResult
```python
class EmailResult(BaseModel):
    success: bool
    message: str
    error: str | None = None
```

### ConversationState
```python
class ConversationState(BaseModel):
    messages: list[Message] = Field(default_factory=list)
    current_intent: Intent | None = None
    current_agent: str | None = None
    collected_data: Dict[str, Any] = Field(default_factory=dict)
    tenant_id: str
    session_id: str
```

### ReviewResult
```python
class ReviewResult(BaseModel):
    passed: bool
    issues: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    pass_reason: str | None = None  # Explanation when review passes
    fail_reason: str | None = None  # Explanation when review fails
    criteria_scores: Dict[str, float] = Field(default_factory=dict)  # Individual criterion scores
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Before defining the correctness properties, let me analyze each acceptance criterion for testability:



### Property 1: Lease Question Retrieval
*For any* valid lease-related question, the system should query the Weaviate database and return search results.
**Validates: Requirements 1.1**

### Property 2: Search Result Ranking
*For any* Weaviate search results, the returned document chunks should be ordered by similarity score in descending order.
**Validates: Requirements 1.4**

### Property 3: Conversation History Persistence
*For any* conversation session, all messages exchanged should be stored in the conversation state and remain accessible throughout the session.
**Validates: Requirements 1.5, 10.1**

### Property 4: Intent-Based Routing
*For any* classified intent (lease_question, personal_data, complaint, maintenance_request), the system should route to the corresponding agent (lease agent, customer agent, complaint agent, maintenance agent respectively).
**Validates: Requirements 2.1, 5.2, 5.3, 5.4, 5.5**

### Property 5: Intent Classification Coverage
*For any* user message, the intent recognizer should classify it into one of the defined intent types or request clarification.
**Validates: Requirements 5.1**

### Property 6: Required Field Collection
*For any* submission type (complaint or maintenance request), all required fields (category/issue_type, description, urgency, and location for maintenance) must be collected before submission is allowed.
**Validates: Requirements 3.1, 3.4, 4.1, 4.4**

### Property 7: Submission Confirmation Flow
*For any* submission (complaint or maintenance request), after all required fields are collected, a confirmation message must be presented to the tenant before the submission is sent.
**Validates: Requirements 3.2, 4.2**

### Property 8: Email Sending on Confirmation
*For any* confirmed submission (complaint or maintenance request), the email router should send an email with the submission details to the appropriate recipient.
**Validates: Requirements 3.3, 4.3, 9.1, 9.2**

### Property 9: Success Confirmation Message
*For any* successfully submitted complaint or maintenance request, the system should return a confirmation message to the tenant.
**Validates: Requirements 3.5, 4.5**

### Property 10: Email Content Completeness
*For any* email sent by the email router, it should include tenant identifier, timestamp, issue type/category, description, urgency, and have a properly formatted subject line.
**Validates: Requirements 9.3, 9.4**

### Property 11: State Persistence Across Transitions
*For any* agent transition in the state machine, the conversation state (including collected data and message history) should be preserved and accessible to the next agent.
**Validates: Requirements 6.3, 6.4, 10.3**

### Property 12: Session Isolation
*For any* two different session IDs, their conversation states should be completely independent and not interfere with each other.
**Validates: Requirements 6.6, 10.5**

### Property 13: Topic Switch Detection
*For any* conversation where the user switches from one intent type to another, the system should reclassify the intent and route to the appropriate new agent.
**Validates: Requirements 10.4**

### Property 14: Weaviate Hybrid Search Usage
*For any* lease information retrieval request, the system should use Weaviate's hybrid search combining BM25 keyword search and vector semantic search with RRF ranking.
**Validates: Requirements 7.2**

### Property 15: Search Result Format
*For any* Weaviate search results, each returned document chunk should include content, section information, and a similarity score.
**Validates: Requirements 7.3**

### Property 16: Top-K Result Retrieval
*For any* lease question, the system should retrieve at most 3 document chunks from Weaviate (or fewer if less than 3 relevant chunks exist).
**Validates: Requirements 7.4**

### Property 17: Response Synthesis Completeness
*For any* set of retrieved document chunks, the generated response should incorporate information from all retrieved chunks.
**Validates: Requirements 7.5**

### Property 18: API Data Consistency
*For any* tenant ID, querying the Customer API multiple times should return identical data each time.
**Validates: Requirements 8.2**

### Property 19: API Response Time Simulation
*For any* Customer API call, the response time should be between 100ms and 500ms.
**Validates: Requirements 8.3**

### Property 20: Response Review Before Delivery
*For any* response generated by an agent, it should pass through the Reviewer Node before being sent to the user.
**Validates: Requirements (Quality Assurance)**

### Property 21: Correction on Review Failure
*For any* response that fails review, it should be routed to the Corrector Node and a corrected version should be generated.
**Validates: Requirements (Quality Assurance)**

### Property 22: Single Correction Attempt
*For any* response requiring correction, the system should attempt correction at most once to prevent infinite loops.
**Validates: Requirements (Quality Assurance)**

## Error Handling

### 1. No Relevant Lease Information Found
**Scenario**: Weaviate returns no results or all results have similarity scores below threshold (0.7).

**Handling**:
- Return a fallback message: "I couldn't find specific information about that in the lease documents. I recommend contacting property management at [contact info] for clarification."
- Log the query for analysis of knowledge gaps
- Do not hallucinate or make up information

### 2. Customer API Unavailable or Returns Error
**Scenario**: API call fails or returns error status.

**Handling**:
- Inform tenant: "I'm having trouble accessing your account information right now. Please try again in a moment or contact management at [contact info]."
- Log the error with details
- Do not expose technical error details to tenant

### 3. Unknown Tenant ID
**Scenario**: Customer API returns not-found for tenant ID.

**Handling**:
- Return message: "I couldn't find your account information. Please verify your tenant ID or contact management for assistance."
- Suggest alternative contact methods

### 4. Email Delivery Failure
**Scenario**: Email router fails to send complaint or maintenance request.

**Handling**:
- Inform tenant: "I encountered an issue submitting your [complaint/maintenance request]. Please contact management directly at [email/phone] or try again later."
- Log the error with full details
- Store the submission data for manual retry
- Return failure status to calling agent

### 5. Ambiguous Intent
**Scenario**: Intent classifier confidence score below 0.7.

**Handling**:
- Ask clarifying question: "I want to make sure I help you correctly. Are you asking about: [option A] or [option B]?"
- Provide 2-3 most likely intent options
- Wait for user clarification before routing

### 6. Agent Execution Error
**Scenario**: An agent encounters an unexpected error during execution.

**Handling**:
- Catch exception at agent level
- Log full error details with stack trace
- Return graceful error message to user: "I encountered an unexpected issue. Please try rephrasing your request or contact support."
- Reset conversation state to safe point (intent recognition)

### 7. Incomplete Data Collection
**Scenario**: User abandons complaint/maintenance flow before providing all required fields.

**Handling**:
- If user switches topics, save partial data in session state
- If user returns to same flow, offer to resume: "I see you were submitting a [complaint/maintenance request] earlier. Would you like to continue?"
- Allow user to cancel explicitly

### 8. Weaviate Connection Failure
**Scenario**: Cannot connect to Weaviate database.

**Handling**:
- Inform tenant: "I'm having trouble accessing the lease documents right now. Please try again shortly or contact management."
- Log connection error
- Implement retry logic with exponential backoff (3 attempts)

### 9. LLM API Failure
**Scenario**: LLM service (OpenAI, etc.) is unavailable or returns error.

**Handling**:
- Implement retry logic (3 attempts with backoff)
- If all retries fail, return: "I'm experiencing technical difficulties. Please try again in a few moments."
- Log error details
- Consider fallback to simpler rule-based responses for critical paths

### 10. Session State Corruption
**Scenario**: Conversation state becomes invalid or corrupted.

**Handling**:
- Detect invalid state through validation
- Log corruption details
- Reset to clean state
- Inform user: "I need to restart our conversation. How can I help you today?"

## Testing Strategy

### Overview
The testing strategy employs both unit tests and property-based tests to ensure comprehensive coverage. Unit tests verify specific examples and edge cases, while property-based tests validate universal properties across many generated inputs.

### Property-Based Testing

**Framework**: Use [Hypothesis](https://hypothesis.readthedocs.io/) for Python property-based testing.

**Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with format: `# Feature: real-estate-chatbot, Property {N}: {property_text}`
- Use custom generators for domain objects (Intent, Complaint, MaintenanceRequest, etc.)

**Property Test Coverage**:
Each of the 22 correctness properties defined above must have a corresponding property-based test:

1. **Property 1 Test**: Generate random lease questions, verify Weaviate query is made
2. **Property 2 Test**: Generate random search results, verify descending similarity score order
3. **Property 3 Test**: Generate random message sequences, verify all stored in state
4. **Property 4 Test**: Generate random intents, verify correct agent routing
5. **Property 5 Test**: Generate random user messages, verify intent classification or clarification
6. **Property 6 Test**: Generate random submission flows, verify all required fields collected
7. **Property 7 Test**: Generate random submissions, verify confirmation before sending
8. **Property 8 Test**: Generate random confirmed submissions, verify email sent
9. **Property 9 Test**: Generate random successful submissions, verify confirmation message
10. **Property 10 Test**: Generate random emails, verify all required fields present
11. **Property 11 Test**: Generate random agent transitions, verify state preserved
12. **Property 12 Test**: Generate random concurrent sessions, verify isolation
13. **Property 13 Test**: Generate random topic switches, verify reclassification
14. **Property 14 Test**: Generate random lease queries, verify hybrid search (BM25 + vector) with RRF ranking is used
15. **Property 15 Test**: Generate random search results, verify format includes score
16. **Property 16 Test**: Generate random lease queries, verify ≤3 chunks returned
17. **Property 17 Test**: Generate random chunk sets, verify all incorporated in response
18. **Property 18 Test**: Generate random tenant IDs, verify consistency across calls
19. **Property 19 Test**: Generate random API calls, verify response time in range
20. **Property 20 Test**: Generate random agent responses, verify all pass through Reviewer Node
21. **Property 21 Test**: Generate random failed reviews, verify routing to Corrector Node
22. **Property 22 Test**: Generate random corrections, verify maximum one correction attempt

**Custom Generators**:
```python
from hypothesis import strategies as st

# Generate valid intents
intent_strategy = st.sampled_from([
    IntentType.LEASE_QUESTION,
    IntentType.PERSONAL_DATA,
    IntentType.COMPLAINT,
    IntentType.MAINTENANCE_REQUEST
])

# Generate complaints with all required fields
complaint_strategy = st.builds(
    Complaint,
    tenant_id=st.text(min_size=5, max_size=20),
    category=st.sampled_from(['noise', 'maintenance', 'neighbor', 'billing', 'other']),
    description=st.text(min_size=10, max_size=500),
    urgency=st.sampled_from(['low', 'medium', 'high']),
    timestamp=st.datetimes()
)

# Similar generators for MaintenanceRequest, Message, etc.
```

### Unit Testing

**Framework**: Use `pytest` for unit testing.

**Unit Test Coverage**:

1. **Intent Recognition**:
   - Test specific example messages for each intent type
   - Test ambiguous messages that should trigger clarification
   - Test edge case: empty message
   - Test edge case: very long message (>1000 chars)

2. **Lease Retrieval**:
   - Test example: "What is the pet policy?" → Should retrieve pet-related sections
   - Test example: Query with no results → Should return fallback message
   - Test edge case: Weaviate connection failure
   - Test hybrid search returns combined BM25 and vector results
   - Test RRF ranking produces correct score ordering

3. **Customer API**:
   - Test example: Valid tenant ID → Returns data
   - Test example: Invalid tenant ID → Returns not-found error
   - Test example: Each data type (lease end date, payment info, debit order)
   - Test that at least 10 tenant IDs have data

4. **Complaint Submission**:
   - Test example: Complete complaint flow → Email sent
   - Test example: Email failure → Error message returned
   - Test edge case: User abandons flow mid-way

5. **Maintenance Submission**:
   - Test example: Complete maintenance flow → Email sent
   - Test example: Email failure → Error message returned
   - Test edge case: Missing required field → Prompts for field

6. **Email Router**:
   - Test example: Send complaint email → Correct recipient and format
   - Test example: Send maintenance email → Correct recipient and format
   - Test example: SMTP failure → Returns error status
   - Test email subject line format
   - Test email body contains all required fields

7. **LangGraph Orchestration**:
   - Test that all required agents exist (Intent, Lease, Customer, Complaint, Maintenance, Reviewer, Corrector)
   - Test example: Lease question flow → Intent → Lease Agent → Reviewer → Response
   - Test example: Complaint flow → Intent → Complaint Agent → Email → Reviewer → Response
   - Test agent error handling → Graceful error message

8. **Reviewer Node**:
   - Test example: Accurate response → Review passes
   - Test example: Inaccurate response → Review fails with specific issues
   - Test example: Incomplete response → Review fails with completeness issue
   - Test edge case: Response with hallucinated information → Review fails

9. **Corrector Node**:
   - Test example: Failed review → Corrector generates improved response
   - Test example: Accuracy issue → Corrector re-queries source data
   - Test example: Completeness issue → Corrector adds missing information
   - Test edge case: Correction attempt limit (max 1 attempt)

10. **Session Management**:
   - Test concurrent sessions maintain separate states
   - Test session state persists across agent transitions
   - Test session cleanup after completion

### Integration Testing

**Scope**: Test complete flows end-to-end with all components integrated.

**Test Cases**:
1. Complete lease question flow (user input → Weaviate → response)
2. Complete personal data flow (user input → API → response)
3. Complete complaint submission flow (user input → collection → email → confirmation)
4. Complete maintenance flow (user input → collection → email → confirmation)
5. Topic switch flow (lease question → complaint submission)
6. Multi-turn conversation with context

**Mocking Strategy**:
- Mock LLM API calls for deterministic testing
- Mock Weaviate for controlled search results
- Mock SMTP for email testing (use `pytest-mock` or similar)
- Use fake Customer API (already simulated)

### Test Data

**Lease Documents**:
- Create sample lease document with 10-15 sections covering common topics:
  - Pet policy
  - Noise regulations
  - Maintenance responsibilities
  - Payment terms
  - Lease termination
  - Guest policy
  - Parking rules
  - etc.

**Tenant Data**:
- Create 10 simulated tenants with varied data:
  - Different lease end dates
  - Different payment amounts and frequencies
  - Active and inactive debit orders
  - Different contact information

**Test Messages**:
- Create corpus of example messages for each intent type
- Include ambiguous messages
- Include edge cases (very short, very long, special characters)

### Performance Testing

**Metrics to Track**:
- Intent classification latency (target: <500ms)
- Weaviate query latency (target: <1s)
- Customer API latency (100-500ms as per requirements)
- End-to-end conversation turn latency (target: <3s)

**Load Testing**:
- Test concurrent sessions (target: 50+ concurrent users)
- Verify session isolation under load
- Monitor memory usage with multiple active sessions

### Continuous Integration

**CI Pipeline**:
1. Run all unit tests
2. Run all property-based tests (100 iterations each)
3. Run integration tests
4. Generate coverage report (target: >80% coverage)
5. Run linting (flake8, black, mypy)
6. Build Docker image if all tests pass

**Test Execution Time**:
- Unit tests: <2 minutes
- Property tests: <5 minutes
- Integration tests: <3 minutes
- Total CI time: <10 minutes

## Implementation Notes

### Technology Stack Details

**Python Version**: 3.10+

**Key Dependencies**:
- `langgraph`: Multi-agent orchestration
- `langchain`: LLM integration utilities
- `weaviate-client`: Weaviate Python client
- `openai`: For embeddings and LLM calls (or alternative like Anthropic)
- `pydantic`: Data validation and models
- `pytest`: Unit testing
- `hypothesis`: Property-based testing
- `python-dotenv`: Environment configuration
- `smtplib`: Email sending (standard library)

### Configuration Management

**Environment Variables**:
```
# LLM Configuration
OPENAI_API_KEY=<key>
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0.7

# Weaviate Configuration
WEAVIATE_URL=<url>
WEAVIATE_API_KEY=<key>
WEAVIATE_COLLECTION=LeaseDocuments

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=<username>
SMTP_PASSWORD=<password>
MANAGEMENT_EMAIL=management@property.com
MAINTENANCE_EMAIL=maintenance@property.com

# Application Configuration
LOG_LEVEL=INFO
SESSION_TIMEOUT_MINUTES=30
```

### Deployment Considerations

**Containerization**:
- Use Docker for consistent deployment
- Multi-stage build for smaller image size
- Include health check endpoint

**Scalability**:
- Stateless design allows horizontal scaling
- Session state can be moved to Redis for distributed deployment
- Weaviate can be scaled independently

**Monitoring**:
- Log all errors with context
- Track key metrics: intent classification accuracy, response times, email success rate
- Set up alerts for error rate thresholds

### Security Considerations

**Data Privacy**:
- Tenant IDs should be anonymized or hashed in logs
- Email credentials stored securely (environment variables, secrets manager)
- Weaviate API key protected

**Input Validation**:
- Validate all user inputs before processing
- Sanitize inputs before including in emails
- Limit message length to prevent abuse

**Rate Limiting**:
- Implement per-session rate limiting to prevent abuse
- Limit number of concurrent sessions per tenant

### Future Enhancements

**Potential Improvements**:
1. Add authentication/authorization for tenant identification
2. Implement complaint/maintenance ticket tracking system
3. Add support for file attachments in complaints/maintenance
4. Implement multi-language support
5. Add voice interface support
6. Implement analytics dashboard for property managers
7. Add automated follow-up for unresolved issues
8. Integrate with real property management systems (replace fake API)
9. Add support for lease renewal workflows
10. Implement chatbot training from conversation logs
