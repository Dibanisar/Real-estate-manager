# Quick Start Guide - Real Estate Chatbot

## 🚀 Get Started in 5 Minutes

### Step 1: Set Up OpenAI API Key
```bash
python setup_api_key.py
```
Enter your OpenAI API key when prompted (get one from https://platform.openai.com/api-keys)

### Step 2: Add Your Lease PDF

1. **Place your PDF** in the `data/` folder:
   ```
   data/
   └── your_lease_document.pdf  ← Put it here
   ```

2. **Install PDF library**:
   ```bash
   venv_manager\Scripts\activate
   pip install pypdf
   ```

3. **Process your PDF**:
   ```bash
   python scripts/process_lease_pdf.py data/your_lease_document.pdf
   ```

### Step 3: Start Weaviate (for Lease Q&A)

```bash
docker run -d -p 8080:8080 -p 50051:50051 ^
  -e AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED=true ^
  -e DEFAULT_VECTORIZER_MODULE=text2vec-openai ^
  -e ENABLE_MODULES=text2vec-openai ^
  -e OPENAI_APIKEY=your-openai-key-here ^
  semitechnologies/weaviate:latest
```

### Step 4: Run the Chatbot

```bash
python src/cli_langgraph.py
```

## 🎯 What You Can Do

### 1. Ask About Lease Rules
```
You: What is the pet policy?
Bot: According to Section 4.0, pets are allowed with prior written 
     approval from the Landlord. A maximum of 2 pets per unit is 
     permitted...
```

### 2. Check Personal Information
```
You: When does my lease end?
Bot: Your lease end date is: March 15, 2027
     Payment amount: R1200.00 (monthly)
     Next payment due: March 01, 2026
```

### 3. File Complaints
```
You: I want to file a complaint about noise
Bot: What type of complaint would you like to submit?
You: My neighbor plays loud music every night
Bot: [Automatically extracts: category=noise, urgency=high]
     Please confirm your complaint submission...
```

### 4. Request Maintenance
```
You: The kitchen sink is leaking
Bot: [Automatically extracts: issue_type=plumbing, location=kitchen]
     Please confirm your maintenance request...
```

## 📁 Where to Put Your Files

```
Estate_Manager/
├── data/
│   └── your_lease.pdf          ← Your lease PDF goes here
├── .env                         ← Your OpenAI API key goes here
└── src/
    └── cli_langgraph.py        ← Run this to start chatbot
```

## 🔧 Troubleshooting

### "No OpenAI API key found"
Run: `python setup_api_key.py`

### "Weaviate connection failed"
Make sure Weaviate is running:
```bash
curl http://localhost:8080/v1/.well-known/ready
```

### "PDF extraction failed"
- Check if PDF is password-protected
- Try: `pip install pypdf --upgrade`
- For scanned PDFs, you need OCR (see data/README.md)

### "No lease data found"
Run the PDF processor:
```bash
python scripts/process_lease_pdf.py data/your_lease.pdf
```

## 🧪 Testing Without Your PDF

You can test the system with sample data:
```bash
# Load sample lease data
python scripts/load_lease_data.py

# Run chatbot
python src/cli_langgraph.py
```

## 📊 System Features

✅ **Smart Intent Recognition** - Understands what you want  
✅ **LLM-Based Extraction** - Extracts info from natural language  
✅ **Quality Assurance** - Reviews and corrects responses  
✅ **Hybrid Search** - Combines keyword + semantic search  
✅ **Multi-Turn Conversations** - Remembers context  
✅ **Email Routing** - Sends complaints/maintenance to management  

## 🎓 Example Conversations

### Lease Question
```
You: Can I paint my walls?
Bot: According to Section 5.0, alterations to the property require 
     prior written consent from the Landlord. This includes painting 
     walls. Please submit a request to management for approval.
```

### Personal Data
```
You: What's my payment info?
Bot: Payment amount: R1200.00 (monthly)
     Next payment due: March 01, 2026
     Payment method: Debit Order
     Debit order status: Active
     Bank: Standard Bank (****5678)
```

### Complaint Flow
```
You: I have a complaint
Bot: What type of complaint would you like to submit?
You: My neighbor is too loud
Bot: [Extracts: noise complaint, high urgency]
     Please describe your complaint in detail:
You: They play loud music every night after 11pm
Bot: Please confirm your complaint submission:
     Category: NOISE
     Urgency: HIGH
     Description: They play loud music every night after 11pm
     Reply 'yes' to submit or 'no' to cancel.
You: yes
Bot: ✅ Your complaint has been submitted successfully.
```

## 🚀 Next Steps

1. **Add your lease PDF** to `data/` folder
2. **Process it** with the PDF script
3. **Test the chatbot** with real lease questions
4. **Customize** the sample data for your tenants
5. **Deploy** to production (see IMPLEMENTATION_COMPLETE.md)

## 📚 More Information

- **Full Documentation**: See IMPLEMENTATION_COMPLETE.md
- **Enhancements**: See ENHANCEMENTS_COMPLETE.md
- **PDF Processing**: See data/README.md
- **Architecture**: See .kiro/specs/real-estate-chatbot/design.md

## 💡 Tips

1. **Better PDF Results**: Structure your lease with clear section headers
2. **Faster Responses**: Use smaller chunks (200-400 words)
3. **Better Search**: Include synonyms in your lease document
4. **Testing**: Try edge cases and unusual questions

## 🆘 Need Help?

Check the troubleshooting sections in:
- data/README.md (PDF issues)
- IMPLEMENTATION_COMPLETE.md (System issues)
- .kiro/specs/ (Design documentation)

---

**Ready to go?** Just run:
```bash
python setup_api_key.py
# Then place your PDF in data/ folder
python scripts/process_lease_pdf.py data/your_lease.pdf
python src/cli_langgraph.py
```
