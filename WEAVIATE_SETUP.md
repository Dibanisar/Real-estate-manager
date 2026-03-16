# Weaviate Setup Guide

## Option 1: Install Docker (Recommended)

### Windows Installation
1. Download Docker Desktop from: https://www.docker.com/products/docker-desktop/
2. Install Docker Desktop
3. Restart your computer
4. Verify installation: `docker --version`

### Start Weaviate with Docker
```bash
docker run -d -p 8080:8080 -p 50051:50051 ^
  -e AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED=true ^
  -e DEFAULT_VECTORIZER_MODULE=text2vec-openai ^
  -e ENABLE_MODULES=text2vec-openai ^
  -e OPENAI_APIKEY=your_openai_api_key_here ^
  semitechnologies/weaviate:latest
```

### Load Your Lease Data
```bash
venv_manager\Scripts\activate
python scripts/process_lease_pdf.py "data/Africrest Lease And House Rules.pdf"
```

---

## Option 2: Use ChromaDB (No Docker Required) ⭐

ChromaDB is a lightweight alternative that doesn't require Docker!

### Install ChromaDB
```bash
venv_manager\Scripts\activate
pip install chromadb
```

### We'll create a ChromaDB adapter for you!

---

## Comparison

| Feature | Weaviate | ChromaDB |
|---------|----------|----------|
| Docker Required | ✅ Yes | ❌ No |
| Setup Complexity | Medium | Easy |
| Performance | Excellent | Good |
| Production Ready | ✅ Yes | ✅ Yes |
| Local Storage | No | ✅ Yes |

**Recommendation:** Use ChromaDB for easier setup!
