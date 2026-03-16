# ChromaDB Setup Guide

This guide will help you set up ChromaDB for lease document Q&A functionality.

## Why ChromaDB?

ChromaDB is a lightweight, Docker-free vector database that's perfect for local development. Unlike Weaviate, it doesn't require Docker or external services.

## Prerequisites

1. Python virtual environment activated
2. OpenAI API key configured in `.env`
3. Lease PDF document ready

## Installation

ChromaDB is already included in `requirements.txt`. If you haven't installed it yet:

```bash
pip install chromadb>=1.5.1
```

## Loading Your Lease Document

### Step 1: Place Your PDF

Put your lease PDF in the `data/` folder. For example:
```
data/Africrest Lease And House Rules.pdf
```

### Step 2: Run the Loader Script

```bash
python scripts/load_lease_chromadb.py "data/Africrest Lease And House Rules.pdf"
```

The script will:
1. Extract text from the PDF (all pages)
2. Chunk the text into searchable sections
3. Create embeddings using OpenAI
4. Store everything in ChromaDB at `./chroma_db/`

### Step 3: Verify

You should see output like:
```
✅ Successfully loaded lease data into ChromaDB!
✅ Done! Your lease is now searchable.
```

## Using Lease Q&A

### In the Gradio App

Start the app:
```bash
python src/app.py
```

You should see:
```
✅ OpenAI API key configured
✅ ChromaDB lease database ready
🚀 Starting at http://127.0.0.1:7861
```

Now you can ask lease questions:
- "What is the pet policy?"
- "When is rent due?"
- "What's the security deposit?"
- "Can I sublease?"
- "What are the parking rules?"

### How It Works

1. **Intent Recognition**: The bot detects you're asking about the lease
2. **Semantic Search**: ChromaDB finds the most relevant sections using embeddings
3. **LLM Synthesis**: GPT-4 synthesizes a clear answer from the retrieved sections
4. **Response**: You get a natural language answer with section references

## Troubleshooting

### "ChromaDB not available"

Make sure:
- ChromaDB is installed: `pip install chromadb`
- You've run the loader script
- The `./chroma_db/` directory exists

### "Error loading into ChromaDB"

Check:
- OpenAI API key is set in `.env`
- PDF file path is correct
- You have write permissions in the project directory

### "No relevant information found"

Try:
- Rephrasing your question
- Being more specific
- Checking if that information is actually in your lease document

## Data Persistence

ChromaDB stores data in `./chroma_db/` directory. This means:
- ✅ Data persists between app restarts
- ✅ No need to reload the PDF each time
- ✅ Fast startup times

To reload with a new PDF:
1. Delete the `./chroma_db/` directory
2. Run the loader script again

## Performance

- **Initial Load**: ~30-60 seconds (depends on PDF size)
- **Query Time**: ~1-2 seconds per question
- **Storage**: ~10-50 MB for typical lease documents

## Comparison: ChromaDB vs Weaviate

| Feature | ChromaDB | Weaviate |
|---------|----------|----------|
| Docker Required | ❌ No | ✅ Yes |
| Setup Complexity | Low | Medium |
| Performance | Good | Excellent |
| Hybrid Search | Semantic only | BM25 + Vector |
| Best For | Local dev | Production |

For this project, ChromaDB is the better choice since it's simpler and doesn't require Docker.

## Next Steps

Once ChromaDB is working:
1. Test various lease questions
2. Adjust the similarity threshold if needed (in `lease_agent.py`)
3. Add more documents if you have multiple leases
4. Consider adding a feedback mechanism to improve results

## Support

If you encounter issues:
1. Check the logs in `logs/chatbot.log`
2. Verify your OpenAI API key is working: `python test_openai_connection.py`
3. Try with a simpler PDF first to isolate the issue
