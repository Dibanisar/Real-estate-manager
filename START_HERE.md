# 🚀 Quick Start Guide

## Start the Chatbot (Recommended Method)

```bash
python start_chatbot.py
```

This will:
- ✅ Check all prerequisites
- ✅ Verify ChromaDB is set up
- ✅ Start the Gradio interface at http://127.0.0.1:7861

## Alternative Methods

### Method 1: Direct App Launch
```bash
python src/app.py
```

### Method 2: CLI Interface
```bash
python src/cli_langgraph.py
```

## Important Files

- `src/app.py` - Main Gradio interface (USE THIS ONE) ⭐
- `src/gradio_simple.py` - Simplified version (older)
- `src/gradio_app.py` - Alternative version (older)
- `src/cli.py` - Command-line interface
- `src/cli_langgraph.py` - LangGraph CLI

## If You See "Weaviate Setup" Message

This means you're running an old version. Make sure to:

1. Stop all running Python processes
2. Run: `python start_chatbot.py`
3. Or run: `python src/app.py` directly

## Test Features

Once the app is running at http://127.0.0.1:7861:

### 1. Personal Data (Tenant ID: T001-T012)
```
When does my lease end?
```

### 2. Lease Q&A (requires ChromaDB loaded)
```
What is the pet policy?
When is rent due?
```

### 3. Complaints
```
I want to file a complaint about noise
```

### 4. Maintenance
```
My sink is leaking
```

## Troubleshooting

### "ChromaDB not available"
```bash
python scripts/load_lease_chromadb.py "data/Africrest Lease And House Rules.pdf"
```

### Port 7861 already in use
```bash
# Kill existing processes
taskkill /F /IM python.exe

# Or change port in src/app.py (line 256)
```

### Old error messages appearing
```bash
# Make sure you're running the correct file
python start_chatbot.py
```

## Verify Setup

```bash
# Test ChromaDB
python test_chromadb.py

# Test all features
python test_all_features.py

# Test lease Q&A
python test_lease_qa.py
```

## Current Status

✅ All features implemented
✅ ChromaDB integrated (no Docker needed)
✅ 41 lease sections loaded
✅ 12 tenant profiles (T001-T012)
✅ Web interface ready

## Need Help?

Check the logs:
```bash
type logs\chatbot.log
```

Read the docs:
- `SETUP_COMPLETE.md` - Complete overview
- `CHROMADB_SETUP.md` - ChromaDB details
- `README.md` - Full documentation
