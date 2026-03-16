# Lease Document Data

## How to Add Your Lease PDF

### Step 1: Place Your PDF Here
Put your lease PDF file in this `data/` folder:
```
data/
├── README.md (this file)
├── your_lease_document.pdf  ← Place your PDF here
└── sample_lease.py (sample data for testing)
```

### Step 2: Install PDF Processing Library
```bash
venv_manager\Scripts\activate
pip install pypdf
```

### Step 3: Process Your PDF

We'll create a script to extract text from your PDF and load it into Weaviate.

## Option A: Automatic Processing (Recommended)

Run the PDF processor script (we'll create this):
```bash
python scripts/process_lease_pdf.py data/your_lease_document.pdf
```

This will:
1. Extract text from your PDF
2. Split it into chunks (by section or page)
3. Load chunks into Weaviate with embeddings
4. Make it searchable for the chatbot

## Option B: Manual Processing

If you want more control:

1. Extract text from PDF manually
2. Edit `data/sample_lease.py` with your actual lease content
3. Run the loader:
```bash
python scripts/load_lease_data.py
```

## PDF Structure Tips

For best results, your lease PDF should have:
- Clear section headings (e.g., "1. Pet Policy", "2. Noise Rules")
- Numbered or titled sections
- Readable text (not scanned images)

If your PDF is a scanned image, you'll need OCR:
```bash
pip install pytesseract pillow
# Also install Tesseract OCR on your system
```

## Chunking Strategy

The system will chunk your lease document by:
1. **Sections**: If your lease has clear section headers
2. **Pages**: If no clear sections (fallback)
3. **Paragraphs**: For very long sections

Each chunk will be:
- Stored in Weaviate
- Embedded using OpenAI embeddings
- Searchable via hybrid search (BM25 + vector)

## Example Lease Structure

```
1.0 TERM OF LEASE
The lease term begins on [date] and ends on [date]...

2.0 RENT PAYMENT
Rent is due on the 1st of each month...

3.0 SECURITY DEPOSIT
A security deposit of R[amount] is required...

4.0 PET POLICY
Pets are allowed with prior written approval...
```

## Testing Your Lease Data

After loading, test with these queries:
```
You: What is the pet policy?
You: When is rent due?
You: What's the security deposit amount?
You: Can I paint my walls?
```

## Troubleshooting

### PDF Not Readable
If text extraction fails:
1. Check if PDF is password-protected
2. Try converting to text first
3. Use OCR for scanned documents

### Poor Search Results
If search doesn't find relevant info:
1. Check chunk sizes (should be 200-500 words)
2. Verify section headers are preserved
3. Ensure OpenAI API key is set for embeddings

### Weaviate Connection Issues
```bash
# Check if Weaviate is running
curl http://localhost:8080/v1/.well-known/ready

# Restart Weaviate if needed
docker restart <weaviate-container-id>
```

## Next Steps

1. Place your PDF in this folder
2. Run the PDF processor (we'll create it next)
3. Test the chatbot with lease questions
