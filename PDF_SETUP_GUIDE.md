# 📄 PDF Setup Guide - Where to Put Your Lease Document

## Quick Answer
**Put your PDF here:** `data/your_lease_document.pdf`

## Step-by-Step Instructions

### 1️⃣ Locate the Data Folder
```
Estate_Manager/
├── data/                    ← This folder
│   ├── README.md
│   ├── sample_lease.py
│   └── your_lease.pdf      ← Put your PDF here
```

### 2️⃣ Copy Your PDF
Copy your lease PDF into the `data/` folder. You can name it anything, for example:
- `lease_agreement.pdf`
- `rental_contract.pdf`
- `property_lease_2024.pdf`

### 3️⃣ Install PDF Library
```bash
venv_manager\Scripts\activate
pip install pypdf
```

### 4️⃣ Process Your PDF
```bash
python scripts/process_lease_pdf.py data/your_lease.pdf
```

Replace `your_lease.pdf` with your actual filename.

## What Happens Next?

The script will:
1. ✅ Extract text from your PDF
2. ✅ Split it into searchable chunks
3. ✅ Load it into Weaviate database
4. ✅ Create embeddings for semantic search

## Example

```bash
# 1. Copy your PDF
copy "C:\Downloads\my_lease.pdf" "data\lease_agreement.pdf"

# 2. Process it
python scripts/process_lease_pdf.py data/lease_agreement.pdf

# Output:
# Processing: data/lease_agreement.pdf
# Step 1: Extracting text from PDF...
# ✓ Extracted 15234 characters
# Step 2: Chunking text...
# ✓ Created 14 chunks
# Load into Weaviate? (y/n): y
# Step 3: Loading into Weaviate...
# ✅ Successfully loaded lease data into Weaviate!
```

## PDF Requirements

### ✅ Good PDFs
- Text-based (not scanned images)
- Clear section headers
- Readable formatting
- No password protection

### ⚠️ Problematic PDFs
- Scanned images (need OCR)
- Password-protected
- Poor formatting
- No clear structure

## For Scanned PDFs (Images)

If your PDF is a scanned image, you need OCR:

```bash
# Install OCR libraries
pip install pytesseract pillow

# Install Tesseract OCR
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
# Mac: brew install tesseract
# Linux: sudo apt-get install tesseract-ocr
```

Then use the OCR version of the script (we can create this if needed).

## Folder Structure After Setup

```
Estate_Manager/
├── data/
│   ├── README.md
│   ├── sample_lease.py
│   └── your_lease.pdf          ← Your PDF
├── scripts/
│   ├── process_lease_pdf.py    ← Processing script
│   └── load_lease_data.py
├── src/
│   └── cli_langgraph.py        ← Run chatbot
└── .env                         ← API key
```

## Testing Your Lease Data

After processing, test with:

```bash
python src/cli_langgraph.py
```

Try these queries:
```
You: What is the pet policy?
You: When is rent due?
You: Can I paint my walls?
You: What's the security deposit?
```

## Troubleshooting

### "File not found"
Make sure the PDF is in the `data/` folder:
```bash
dir data\*.pdf
```

### "pypdf not installed"
```bash
pip install pypdf
```

### "Text extraction failed"
Your PDF might be:
- Password-protected (remove password first)
- Scanned image (need OCR)
- Corrupted (try re-downloading)

### "No sections found"
The script will automatically fall back to page-based chunking. This is fine!

### "Weaviate connection failed"
Make sure Weaviate is running:
```bash
docker ps | findstr weaviate
```

If not running, start it:
```bash
docker run -d -p 8080:8080 -p 50051:50051 ^
  -e AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED=true ^
  -e DEFAULT_VECTORIZER_MODULE=text2vec-openai ^
  -e ENABLE_MODULES=text2vec-openai ^
  -e OPENAI_APIKEY=your-key-here ^
  semitechnologies/weaviate:latest
```

## Alternative: Manual Text Entry

If you can't process the PDF, you can manually add lease content:

1. Open `data/sample_lease.py`
2. Replace the sample content with your lease text
3. Run: `python scripts/load_lease_data.py`

## Summary

**Simple 4-step process:**
1. Put PDF in `data/` folder
2. Run `pip install pypdf`
3. Run `python scripts/process_lease_pdf.py data/your_lease.pdf`
4. Test with `python src/cli_langgraph.py`

That's it! Your lease is now searchable by the chatbot. 🎉

## Need Help?

- PDF issues: See `data/README.md`
- System issues: See `QUICK_START.md`
- Architecture: See `.kiro/specs/real-estate-chatbot/design.md`
