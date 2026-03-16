"""Load processed lease PDF into ChromaDB."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.chromadb_client import ChromaDBLeaseDB
from scripts.process_lease_pdf import extract_text_from_pdf, chunk_by_sections, chunk_by_size
from config.logging_config import setup_logging

# Load environment
load_dotenv()
logger = setup_logging()


def main():
    """Main loading function."""
    print("=" * 60)
    print("ChromaDB Lease Loader")
    print("=" * 60)
    print()
    
    # Check arguments
    if len(sys.argv) < 2:
        print("Usage: python scripts/load_lease_chromadb.py <path_to_pdf>")
        print()
        print("Example:")
        print("  python scripts/load_lease_chromadb.py data/Africrest\\ Lease\\ And\\ House\\ Rules.pdf")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        print(f"❌ Error: File not found: {pdf_path}")
        sys.exit(1)
    
    # Check OpenAI API key
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key.startswith("your_"):
        print("❌ Error: OPENAI_API_KEY not set in .env file")
        print("Run: python setup_api_key.py")
        sys.exit(1)
    
    print(f"Processing: {pdf_path}")
    print()
    
    # Step 1: Extract text
    print("Step 1: Extracting text from PDF...")
    text = extract_text_from_pdf(pdf_path)
    print(f"✓ Extracted {len(text)} characters")
    print()
    
    # Step 2: Chunk text
    print("Step 2: Chunking text...")
    chunks = chunk_by_sections(text)
    
    # If no chunks or very few, try size-based chunking
    if len(chunks) < 3:
        print("  Trying size-based chunking...")
        chunks = chunk_by_size(text)
    
    print(f"✓ Created {len(chunks)} chunks")
    print()
    
    # Show preview
    print("Preview of first chunk:")
    print("-" * 60)
    print(f"Section: {chunks[0]['section']}")
    print(f"Content: {chunks[0]['content'][:200]}...")
    print("-" * 60)
    print()
    
    # Step 3: Load into ChromaDB
    print("Step 3: Loading into ChromaDB...")
    try:
        # Initialize ChromaDB client
        client = ChromaDBLeaseDB(persist_directory="./chroma_db")
        
        # Create collection
        print("  Creating collection...")
        client.create_collection()
        
        # Ingest documents
        print(f"  Ingesting {len(chunks)} chunks...")
        client.ingest_documents(chunks)
        
        print("✅ Successfully loaded lease data into ChromaDB!")
        
        # Close connection
        client.close()
        
    except Exception as e:
        logger.error(f"Error loading into ChromaDB: {e}")
        print(f"❌ Error: {e}")
        sys.exit(1)
    
    print()
    print("=" * 60)
    print("✅ Done! Your lease is now searchable.")
    print()
    print("Test it with:")
    print("  python src/app.py")
    print()
    print("Try queries like:")
    print("  - What is the pet policy?")
    print("  - When is rent due?")
    print("  - What's the security deposit?")
    print("=" * 60)


if __name__ == "__main__":
    main()
