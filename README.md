# Real Estate Management Chatbot

A multi-agent conversational system built with LangGraph that enables tenants to interact with lease information, submit complaints, and log maintenance requests.

## Features

- **Lease Q&A**: Ask questions about lease rules using ChromaDB semantic search + GPT-4 synthesis
- **Personal Data Access**: Check lease end dates, payment info, and debit order status
- **Complaint Submission**: Submit complaints via conversational interface with email routing
- **Maintenance Requests**: Log maintenance issues with automatic email routing
- **Multi-Agent Architecture**: Intelligent intent recognition and routing using LangGraph
- **Quality Assurance**: Reviewer and Corrector nodes ensure response accuracy
- **Web Interface**: User-friendly Gradio interface for easy interaction

## Quick Start

### 1. Setup Environment

```bash
# Create and activate virtual environment
python -m venv venv_manager

# Windows
venv_manager\Scripts\activate

# Linux/Mac
source venv_manager/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
# Copy example and edit with your keys
cp .env.example .env
```

Required configuration in `.env`:
- `OPENAI_API_KEY`: Your OpenAI API key (required for LLM features)
- `SMTP_*`: Email configuration (optional, for actual email sending)
- `WEAVIATE_URL`: Weaviate instance URL (optional, for lease Q&A)

### 3. Run Tests

```bash
# Run all tests
pytest -v

# Run specific test suite
pytest tests/test_fake_customer_api.py -v
pytest tests/test_email_router.py -v
```

### 4. Load Lease Document (Optional)

For lease Q&A functionality, load your lease PDF into ChromaDB:

```bash
# Load lease document
python scripts/load_lease_chromadb.py "data/Africrest Lease And House Rules.pdf"

# Test ChromaDB setup
python test_chromadb.py

# Test lease Q&A
python test_lease_qa.py
```

See `CHROMADB_SETUP.md` for detailed instructions.

### 5. Run the Application

```bash
# Web interface (recommended)
python src/app.py

# Simple CLI (without LangGraph)
python src/cli.py

# Full LangGraph orchestrator
python src/cli_langgraph.py
```

The Gradio web interface will open at http://127.0.0.1:7861

## Usage Examples

### Personal Data Query
```
You: When does my lease end?
Bot: Your lease end date is: March 15, 2027
     Payment amount: R1200.00 (monthly)
     Next payment due: March 01, 2026
```

### Lease Question (with ChromaDB)
```
You: What is the pet policy?
Bot: The pet policy in your lease agreement is outlined in Section 16.1.16 
     and Section 16.1.17. If pets are permitted on the premises (as indicated 
     in item 1.11 of the schedule), the tenant must ensure that the pets do 
     not cause any damage to the property...
```

### Complaint Submission
```
You: I want to file a complaint about noise
Bot: What type of complaint would you like to submit?
You: noise
Bot: Please describe your complaint in detail:
You: My neighbor plays loud music late at night
Bot: How urgent is this issue? (low, medium, or high)
You: high
Bot: [Confirmation and submission]
```

## Project Structure

```
Estate_Manager/
├── src/
│   ├── agents/              # All agent implementations
│   │   ├── intent_recognizer.py
│   │   ├── lease_agent.py
│   │   ├── customer_agent.py
│   │   ├── complaint_agent.py
│   │   ├── maintenance_agent.py
│   │   ├── reviewer_node.py
│   │   └── corrector_node.py
│   ├── api/                 # API clients
│   │   └── fake_customer_api.py
│   ├── database/            # Database integrations
│   │   ├── chromadb_client.py    # ChromaDB (active)
│   │   └── weaviate_client.py    # Weaviate (alternative)
│   ├── email_service/       # Email routing
│   │   └── email_router.py
│   ├── models/              # Pydantic data models
│   ├── orchestrator.py      # LangGraph orchestrator
│   ├── app.py              # Gradio web interface
│   ├── cli.py              # Simple CLI
│   └── cli_langgraph.py    # LangGraph CLI
├── scripts/                 # Utility scripts
│   ├── load_lease_chromadb.py
│   └── process_lease_pdf.py
├── tests/                   # Test files
├── data/                    # Sample data & PDFs
├── chroma_db/              # ChromaDB persistent storage
├── config/                  # Configuration
└── .kiro/specs/            # Specification documents
```

## Testing

The project includes comprehensive testing:

- **Unit Tests**: Test individual components
- **Property-Based Tests**: Validate correctness properties across many inputs
- **17 tests total** - all passing

```bash
# Run with coverage
pytest --cov=src --cov-report=html

# Run only unit tests
pytest -m unit

# Run only property tests
pytest -m property
```

## Architecture

The system uses a **supervisor multi-agent pattern** with LangGraph:

1. **Intent Recognizer**: Classifies user intent
2. **Specialized Agents**: Handle specific domains (lease, customer data, complaints, maintenance)
3. **Reviewer Node**: Validates response quality
4. **Corrector Node**: Fixes issues if review fails
5. **Response Generation**: Delivers final response

## Documentation

See `.kiro/specs/real-estate-chatbot/` for detailed:
- **requirements.md**: User stories and acceptance criteria
- **design.md**: Technical architecture and design decisions
- **tasks.md**: Implementation task breakdown
- **PROGRESS.md**: Current implementation status

## Troubleshooting

### ChromaDB Issues
- Ensure OpenAI API key is set in `.env`
- Run `python test_chromadb.py` to verify setup
- Check `./chroma_db/` directory exists and has data
- See `CHROMADB_SETUP.md` for detailed troubleshooting

### Weaviate Connection Issues (Alternative)
- ChromaDB is now the default (no Docker required)
- For Weaviate: Ensure Docker is running with `docker ps`
- Check URL in `.env` matches your Weaviate instance
- Verify OpenAI API key is set for embeddings

### Email Not Sending
- Email functionality requires valid SMTP credentials
- For testing, emails are mocked in unit tests
- Check SMTP settings in `.env`

### OpenAI API Errors
- Verify `OPENAI_API_KEY` is set in `.env`
- Check API key has sufficient credits
- Review rate limits if getting 429 errors

## Contributing

This project follows the specification-driven development approach:
1. Requirements defined in `requirements.md`
2. Design documented in `design.md`
3. Tasks tracked in `tasks.md`
4. Implementation with tests

## License

MIT License
