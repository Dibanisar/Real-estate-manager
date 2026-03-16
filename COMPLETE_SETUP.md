# 🎯 Complete Setup Guide - Real Estate Chatbot

## Overview
This guide walks you through setting up your real estate chatbot with your actual lease document.

---

## 📋 Prerequisites

- Python 3.8+ installed
- Virtual environment activated (`venv_manager`)
- OpenAI API key
- Docker (for Weaviate)
- Your lease PDF document

---

## 🚀 Setup Steps

### 1. Set Up OpenAI API Key

**Option A: Interactive Setup (Recommended)**
```bash
python setup_api_key.py
```
Enter your API key when prompted.

**Option B: Manual Setup**
Edit `.env` file:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

---

### 2. Add Your Lease PDF

**Step 1:** Place your PDF in the `data/` folder
```
Estate_Manager/
└── data/
    └── your_lease.pdf  ← Put it here
```

**Step 2:** Install PDF library
```bash
venv_manager\Scripts\activate
pip install pypdf
```

**Step 3:** Process your PDF
```bash
python scripts/process_lease_pdf.py data/your_lease.pdf
```

This will:
- Extract text from PDF
- Split into searchable chunks
- Prepare for Weaviate

---

### 3. Start Weaviate Database

**Start Weaviate with Docker:**
```bash
docker run -d -p 8080:8080 -p 50051:50051 ^
  -e AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED=true ^
  -e DEFAULT_VECTORIZER_MODULE=text2vec-openai ^
  -e ENABLE_MODULES=text2vec-openai ^
  -e OPENAI_APIKEY=sk-your-key-here ^
  semitechnologies/weaviate:latest
```

**Verify it's running:**
```bash
curl http://localhost:8080/v1/.well-known/ready
```

Should return: `{"status":"ok"}`

---

### 4. Load Lease Data into Weaviate

The PDF processor already does this, but if you need to reload:
```bash
python scripts/load_lease_data.py
```

---

### 5. Run the Chatbot

```bash
python src/cli_langgraph.py
```

Enter your tenant ID (e.g., T001) and start chatting!

---

## 🎮 Usage Examples

### Example 1: Lease Questions
```
You: What is the pet policy?
Bot: According to Section 4.0, pets are allowed with prior written 
     approval from the Landlord. A maximum of 2 pets per unit is 
     permitted, and pets must not exceed 25 pounds in weight...
```

### Example 2: Personal Information
```
You: When does my lease end?
Bot: Your lease end date is: March 15, 2027
     Payment amount: R1200.00 (monthly)
     Next payment due: March 01, 2026
     Payment method: Debit Order
```

### Example 3: File Complaint
```
You: I want to file a complaint
Bot: What type of complaint would you like to submit?
You: My neighbor plays loud music every night after 11pm
Bot: [Automatically extracts: noise, high urgency]
     How urgent is this issue?
You: high
Bot: Please confirm your complaint submission:
     Category: NOISE
     Urgency: HIGH
     Description: My neighbor plays loud music every night after 11pm
     Reply 'yes' to submit or 'no' to cancel.
You: yes
Bot: ✅ Your complaint has been submitted successfully.
```

### Example 4: Maintenance Request
```
You: The kitchen sink is leaking badly
Bot: [Automatically extracts: plumbing, kitchen, high urgency]
     Please confirm your maintenance request:
     Issue Type: PLUMBING
     Location: kitchen
     Urgency: HIGH
     Description: The kitchen sink is leaking badly
     Reply 'yes' to submit or 'no' to cancel.
You: yes
Bot: ✅ Your maintenance request has been submitted successfully.
```

---

## 📁 Project Structure

```
Estate_Manager/
├── data/
│   ├── README.md              # PDF setup instructions
│   ├── your_lease.pdf         # Your lease PDF
│   └── sample_lease.py        # Sample data
├── scripts/
│   ├── process_lease_pdf.py   # PDF processor
│   └── load_lease_data.py     # Data loader
├── src/
│   ├── agents/                # 7 agents
│   ├── api/                   # Fake customer API
│   ├── database/              # Weaviate client
│   ├── email/                 # Email router
│   ├── models/                # Pydantic models
│   ├── orchestrator.py        # LangGraph orchestration
│   ├── cli.py                 # Simple CLI
│   └── cli_langgraph.py       # Full CLI
├── tests/                     # 17 tests
├── .env                       # API keys
├── setup_api_key.py           # API key setup
├── QUICK_START.md             # Quick start guide
├── PDF_SETUP_GUIDE.md         # PDF setup guide
└── COMPLETE_SETUP.md          # This file
```

---

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Required
OPENAI_API_KEY=sk-your-key-here

# Weaviate (defaults shown)
WEAVIATE_URL=http://localhost:8080
WEAVIATE_API_KEY=

# Email (for testing)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=test@example.com
SMTP_PASSWORD=test_password
MANAGEMENT_EMAIL=management@example.com
MAINTENANCE_EMAIL=maintenance@example.com

# Logging
LOG_LEVEL=INFO
```

---

## 🧪 Testing

### Run All Tests
```bash
pytest -v
```

### Test Specific Components
```bash
# Customer API tests
pytest tests/test_fake_customer_api.py -v

# Email router tests
pytest tests/test_email_router.py -v

# Property-based tests only
pytest -m property
```

---

## 🐛 Troubleshooting

### Issue: "No OpenAI API key found"
**Solution:**
```bash
python setup_api_key.py
```

### Issue: "Weaviate connection failed"
**Solution:**
```bash
# Check if running
docker ps | findstr weaviate

# Start if not running
docker run -d -p 8080:8080 -p 50051:50051 ^
  -e AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED=true ^
  -e DEFAULT_VECTORIZER_MODULE=text2vec-openai ^
  -e ENABLE_MODULES=text2vec-openai ^
  -e OPENAI_APIKEY=sk-your-key-here ^
  semitechnologies/weaviate:latest
```

### Issue: "PDF extraction failed"
**Solutions:**
1. Check if PDF is password-protected
2. Upgrade pypdf: `pip install pypdf --upgrade`
3. For scanned PDFs, use OCR (see data/README.md)

### Issue: "No lease data found"
**Solution:**
```bash
python scripts/process_lease_pdf.py data/your_lease.pdf
```

### Issue: "Module not found"
**Solution:**
```bash
venv_manager\Scripts\activate
pip install -r requirements.txt
```

---

## 📊 System Features

### ✅ Implemented
- Multi-agent architecture (7 agents)
- LangGraph orchestration
- Intent recognition with few-shot prompting
- LLM-based data extraction
- Quality assurance (reviewer + corrector)
- Hybrid search (BM25 + vector)
- Email routing
- Conversation state management
- 17 passing tests

### 🎯 Key Capabilities
1. **Smart Intent Recognition** - Understands user intent with 15 few-shot examples
2. **Intelligent Extraction** - Extracts data from natural language
3. **Quality Control** - Reviews and corrects responses automatically
4. **Hybrid Search** - Combines keyword and semantic search
5. **Multi-Turn Conversations** - Maintains context across turns
6. **Email Integration** - Routes complaints and maintenance requests

---

## 📚 Documentation

- **Quick Start**: `QUICK_START.md`
- **PDF Setup**: `PDF_SETUP_GUIDE.md`
- **Enhancements**: `ENHANCEMENTS_COMPLETE.md`
- **Implementation**: `IMPLEMENTATION_COMPLETE.md`
- **Architecture**: `.kiro/specs/real-estate-chatbot/design.md`
- **Requirements**: `.kiro/specs/real-estate-chatbot/requirements.md`
- **Tasks**: `.kiro/specs/real-estate-chatbot/tasks.md`

---

## 🚀 Production Deployment

### Docker Deployment
```bash
# Build image
docker build -t estate-chatbot .

# Run container
docker run -d -p 8000:8000 ^
  -e OPENAI_API_KEY=sk-your-key ^
  -e WEAVIATE_URL=http://weaviate:8080 ^
  estate-chatbot
```

### Cloud Deployment
- AWS: Use ECS or Lambda
- GCP: Use Cloud Run
- Azure: Use Container Instances

---

## 📈 Next Steps

### Immediate
1. ✅ Set up OpenAI API key
2. ✅ Add your lease PDF
3. ✅ Start Weaviate
4. ✅ Test the chatbot

### Short Term
- Add more tenant data
- Customize email templates
- Add more lease sections
- Create web interface

### Long Term
- Deploy to production
- Add authentication
- Implement monitoring
- Scale with load balancer

---

## 💡 Tips for Best Results

### PDF Tips
- Use clear section headers
- Number your sections (1.0, 2.0, etc.)
- Keep sections focused (200-500 words)
- Include synonyms for better search

### Testing Tips
- Test with real tenant questions
- Try edge cases
- Test multi-turn conversations
- Verify email routing

### Performance Tips
- Use smaller chunks for faster search
- Cache common queries
- Monitor API usage
- Optimize embeddings

---

## 🆘 Getting Help

### Documentation
- Check `data/README.md` for PDF issues
- Check `QUICK_START.md` for setup issues
- Check `.kiro/specs/` for architecture

### Common Issues
- API key: Run `setup_api_key.py`
- Weaviate: Check Docker container
- PDF: Verify file format and location
- Tests: Run `pytest -v` to verify

---

## ✅ Checklist

Before running the chatbot, ensure:

- [ ] OpenAI API key is set in `.env`
- [ ] Virtual environment is activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Weaviate is running (Docker)
- [ ] Lease PDF is in `data/` folder
- [ ] PDF has been processed
- [ ] Tests pass (`pytest -v`)

---

## 🎉 You're Ready!

Run the chatbot:
```bash
python src/cli_langgraph.py
```

Enjoy your intelligent real estate management chatbot! 🏠🤖
