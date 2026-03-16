# 🏗️ MARK Architecture & Design Principles

## Folder Structure Logic

The project follows a **layered architecture** with **separation of concerns**:

```
Estate_Manager/
├── src/                    # Source code (application logic)
│   ├── agents/            # Business logic layer (AI agents)
│   ├── models/            # Data layer (Pydantic models)
│   ├── api/               # External services layer
│   ├── database/          # Data persistence layer
│   ├── email_service/     # Communication layer
│   ├── observability/     # Monitoring layer
│   ├── app.py             # Main application (Gradio UI)
│   └── orchestrator.py    # Alternative flow (LangGraph)
│
├── config/                # Configuration files
│   ├── intent_config.csv  # Intent examples (updatable)
│   ├── entity_schema.csv  # Entity definitions
│   └── logging_config.py  # Logging setup
│
├── data/                  # Data files
│   └── *.pdf              # Lease documents
│
├── scripts/               # Utility scripts
│   ├── load_lease_chromadb.py
│   └── update_intent_config_from_langfuse.py
│
├── tests/                 # Unit tests
│   └── test_*.py
│
├── chroma_db/            # ChromaDB persistence
├── logs/                 # Application logs
├── test_*.py             # Integration tests (root level)
└── *.md                  # Documentation
```

## Design Principles

### 1. **Separation of Concerns**
Each folder has a single responsibility:
- `agents/` - AI decision-making
- `models/` - Data structures
- `api/` - External integrations
- `database/` - Data storage
- `email_service/` - Communications

### 2. **Dependency Injection**
Components receive dependencies rather than creating them:
```python
class ComplaintAgent:
    def __init__(self, email_router: EmailRouter):
        self.email_router = email_router  # Injected
```

### 3. **Single Responsibility Principle**
Each agent does ONE thing:
- `DomainClassifier` - Only classifies domain
- `IntentRecognizer` - Only recognizes intent
- `LeaseAgent` - Only handles lease questions

### 4. **Configuration Over Code**
Use CSV files for configuration that changes:
- `intent_config.csv` - Intent examples
- `entity_schema.csv` - Entity definitions
- `.env` - API keys and secrets

## How Everything Connects

### 🎯 Main Flow (app.py)

```
User Message
    ↓
[ChatbotSession.process_message]
    ↓
[1. Domain Classification]
    ├─→ OFF_TOPIC → ConversationalAgent → Response
    └─→ REAL_ESTATE ↓
    
[2. Intent Recognition]
    ├─→ LEASE_QUESTION → LeaseAgent → Reviewer → Response
    ├─→ PERSONAL_DATA → CustomerAgent → Reviewer → Response
    ├─→ COMPLAINT → ComplaintAgent → EmailRouter → Response
    ├─→ MAINTENANCE → MaintenanceAgent → EmailRouter → Response
    └─→ CLARIFICATION → Clarification Message
```

### 📦 Component Connections

#### **Layer 1: Entry Point**
```
src/app.py (Gradio UI)
    ↓
ChatbotSession (manages conversation state)
```

#### **Layer 2: Routing Layer**
```
ChatbotSession
    ├─→ DomainClassifier (real estate vs off-topic)
    └─→ IntentRecognizer (what user wants)
```

#### **Layer 3: Business Logic Layer**
```
Intent → Agent
    ├─→ LEASE_QUESTION → LeaseAgent
    │       ↓
    │   ChromaDBLeaseDB (vector search)
    │       ↓
    │   ReviewerNode (quality check)
    │       ↓
    │   CorrectorNode (if needed)
    │
    ├─→ PERSONAL_DATA → CustomerAgent
    │       ↓
    │   FakeCustomerAPI (data source)
    │       ↓
    │   ReviewerNode (quality check)
    │
    ├─→ COMPLAINT → ComplaintAgent
    │       ↓
    │   EmailRouter (send email)
    │
    └─→ MAINTENANCE → MaintenanceAgent
            ↓
        EmailRouter (send email)
```

#### **Layer 4: Data Layer**
```
Models (Pydantic)
    ├─→ Message
    ├─→ Intent
    ├─→ ConversationState
    ├─→ TenantData
    ├─→ ComplaintSubmission
    ├─→ MaintenanceRequest
    └─→ LeaseResponse
```

#### **Layer 5: Infrastructure Layer**
```
├─→ ChromaDBLeaseDB (vector database)
├─→ FakeCustomerAPI (mock API)
├─→ EmailRouter (SMTP)
└─→ LangfuseManager (observability)
```

## Detailed Component Breakdown

### 🤖 Agents (`src/agents/`)

Each agent is independent and focused:

**1. DomainClassifier**
- Input: User message
- Output: Domain (real_estate or off_topic)
- Purpose: Filter out non-real-estate queries

**2. IntentRecognizer**
- Input: User message + conversation history
- Output: Intent (lease_question, personal_data, complaint, maintenance)
- Purpose: Route to correct handler
- Config: Loads from `config/intent_config.csv`

**3. ConversationalAgent**
- Input: Off-topic message
- Output: Friendly redirect
- Purpose: Handle casual conversation

**4. LeaseAgent**
- Input: Lease question
- Output: Answer from lease documents
- Dependencies: ChromaDBLeaseDB
- Purpose: Answer lease policy questions

**5. CustomerAgent**
- Input: Tenant ID
- Output: Personal data (lease end, payment info)
- Dependencies: FakeCustomerAPI
- Purpose: Retrieve tenant information

**6. ComplaintAgent**
- Input: User messages (multi-turn)
- Output: Complaint submission
- Dependencies: EmailRouter
- Purpose: Collect and submit complaints

**7. MaintenanceAgent**
- Input: User messages (multi-turn)
- Output: Maintenance request
- Dependencies: EmailRouter
- Purpose: Collect and submit maintenance requests

**8. ReviewerNode**
- Input: Response + query + source data
- Output: ReviewResult (pass/fail)
- Purpose: Quality control

**9. CorrectorNode**
- Input: Failed response + review feedback
- Output: Corrected response
- Purpose: Fix quality issues

### 📊 Models (`src/models/`)

Pydantic models ensure type safety:

**base.py** - Core models
- `Message` - Chat message
- `Intent` - Classified intent
- `ConversationState` - Session state

**customer.py** - Customer data
- `TenantData` - Tenant information
- `PaymentInfo` - Payment details

**submission.py** - User submissions
- `ComplaintSubmission` - Complaint data
- `MaintenanceRequest` - Maintenance data

**lease.py** - Lease data
- `DocumentChunk` - Lease section
- `LeaseResponse` - Lease answer

**review.py** - Quality control
- `ReviewResult` - Review outcome

### 🔌 API Layer (`src/api/`)

**FakeCustomerAPI**
- Simulates a real customer database
- 12 mock tenants (T001-T012)
- Methods: `get_tenant_data()`, `get_lease_end_date()`, etc.

### 💾 Database Layer (`src/database/`)

**ChromaDBLeaseDB**
- Vector database for lease documents
- Hybrid search (semantic + keyword)
- Methods: `ingest_documents()`, `hybrid_search()`

### 📧 Email Service (`src/email_service/`)

**EmailRouter**
- Routes complaints/maintenance to management
- SMTP integration
- Methods: `send_complaint()`, `send_maintenance_request()`

### 📈 Observability (`src/observability/`)

**LangfuseManager**
- Singleton pattern
- Initializes Langfuse client
- Provides `@observe` decorator
- Traces all important operations

### ⚙️ Configuration (`config/`)

**intent_config.csv**
- Intent examples for few-shot learning
- Updatable from Langfuse insights
- Format: `intent,utterance,confidence_weight`

**entity_schema.csv**
- Entity definitions per intent
- Guides extraction
- Format: `intent,entity_name,entity_type,required,description,examples`

**logging_config.py**
- Centralized logging setup
- File + console output

## Data Flow Examples

### Example 1: Lease Question

```
User: "What's the pet policy?"
    ↓
app.py: ChatbotSession.process_message()
    ↓
DomainClassifier.classify_domain()
    → Result: REAL_ESTATE
    ↓
IntentRecognizer.classify_intent()
    → Loads examples from config/intent_config.csv
    → Result: LEASE_QUESTION
    ↓
LeaseAgent.retrieve_lease_info()
    ↓
ChromaDBLeaseDB.hybrid_search()
    → Searches chroma_db/ for relevant sections
    → Returns 3 most relevant chunks
    ↓
LeaseAgent.synthesize_lease_response()
    → Uses LLM to generate answer
    ↓
ReviewerNode.review_response()
    → Checks quality
    → Result: PASS
    ↓
Response returned to user
    ↓
LangfuseManager.flush()
    → Sends traces to Langfuse dashboard
```

### Example 2: Complaint Submission

```
User: "I want to file a complaint about noise"
    ↓
app.py: ChatbotSession.process_message()
    ↓
DomainClassifier.classify_domain()
    → Result: REAL_ESTATE
    ↓
IntentRecognizer.classify_intent()
    → Result: COMPLAINT
    ↓
ComplaintAgent.extract_complaint_data()
    → Extracts: category=noise
    → Missing: description, urgency
    ↓
ComplaintAgent.get_next_question()
    → "Can you describe the noise issue?"
    ↓
User: "My neighbor plays loud music at 2am"
    ↓
ComplaintAgent.extract_complaint_data()
    → Extracts: description="loud music at 2am"
    → Still missing: urgency
    ↓
ComplaintAgent.get_next_question()
    → "How urgent is this? (low/medium/high)"
    ↓
User: "high"
    ↓
ComplaintAgent.collect_complaint_details()
    → All data collected
    ↓
ComplaintAgent.confirm_submission()
    → Shows summary, asks for confirmation
    ↓
User: "yes"
    ↓
ComplaintAgent.submit_complaint()
    ↓
EmailRouter.send_complaint()
    → Sends email to management
    ↓
Response: "✅ Complaint submitted!"
```

## Why This Structure?

### ✅ Maintainability
- Each component is independent
- Easy to find and fix bugs
- Clear responsibilities

### ✅ Testability
- Each agent can be tested in isolation
- Mock dependencies easily
- Unit tests in `tests/`

### ✅ Scalability
- Add new agents without touching existing ones
- Add new intents via CSV (no code changes)
- Swap implementations (e.g., real API instead of fake)

### ✅ Observability
- Every important operation is traced
- Langfuse shows full execution flow
- Easy to debug issues

### ✅ Configurability
- Intent examples in CSV
- Entity schemas in CSV
- API keys in .env
- No hardcoded values

## Alternative Flow: Orchestrator

`src/orchestrator.py` provides a LangGraph-based flow:

```
StateGraph
    ↓
[intent_recognition_node]
    ↓
[routing_decision]
    ├─→ lease_agent_node
    ├─→ customer_agent_node
    ├─→ complaint_agent_node
    └─→ maintenance_agent_node
    ↓
[reviewer_node]
    ↓
[review_decision]
    ├─→ PASS → response_generation_node
    └─→ FAIL → corrector_node → response_generation_node
```

This is more complex but provides:
- Visual workflow graphs
- State persistence
- Conditional routing
- Automatic retries

Currently, `app.py` uses the simpler direct approach.

## Key Design Decisions

### 1. Why Pydantic Models?
- Type safety
- Automatic validation
- Easy serialization
- IDE autocomplete

### 2. Why CSV for Configuration?
- Non-technical users can update
- Version control friendly
- Easy to export from Langfuse
- No code deployment needed

### 3. Why Separate Agents?
- Single Responsibility Principle
- Easy to test
- Easy to replace
- Clear boundaries

### 4. Why Reviewer/Corrector Pattern?
- Quality assurance
- Self-healing responses
- Traceable improvements
- Continuous learning

### 5. Why ChromaDB?
- No Docker required
- Local persistence
- Hybrid search (semantic + keyword)
- Easy setup

### 6. Why Langfuse?
- Full trace visibility
- Performance monitoring
- Debug production issues
- Continuous improvement data

## Common Patterns

### Pattern 1: Agent Pattern
```python
class SomeAgent:
    def __init__(self, dependencies):
        self.dep = dependencies
    
    @observe(name="operation")
    async def do_something(self, input):
        # Business logic
        return result
```

### Pattern 2: State Management
```python
class ChatbotSession:
    def __init__(self, tenant_id):
        self.state = ConversationState(
            tenant_id=tenant_id,
            messages=[],
            collected_data={}
        )
```

### Pattern 3: Multi-Turn Conversation
```python
# Store partial data
if "complaint" not in self.state.collected_data:
    self.state.collected_data["complaint"] = {}

# Extract and merge
extracted = await agent.extract_data(message)
self.state.collected_data["complaint"].update(extracted)

# Check if complete
if agent.is_complete(self.state):
    submit()
```

### Pattern 4: Review & Correct
```python
# Generate response
response = await agent.generate()

# Review
review = await reviewer.review(response)

# Correct if needed
if not review.passed:
    response = await corrector.correct(response, review)

return response
```

## File Naming Conventions

- `*_agent.py` - AI agents
- `*_node.py` - LangGraph nodes
- `*_client.py` - External service clients
- `test_*.py` - Test files
- `*_config.py` - Configuration
- `*.csv` - Data files
- `*.md` - Documentation

## Summary

The architecture follows these principles:

1. **Layered** - Clear separation of concerns
2. **Modular** - Independent, reusable components
3. **Configurable** - CSV-driven, not hardcoded
4. **Observable** - Full Langfuse tracing
5. **Testable** - Easy to unit test
6. **Maintainable** - Clear structure, easy to navigate
7. **Scalable** - Add features without breaking existing code

This structure makes MARK easy to understand, maintain, and extend!
