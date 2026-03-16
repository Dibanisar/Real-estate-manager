"""Process lease PDF and load into Weaviate."""

import os
import sys
from pathlib import Path
from typing import List, Dict

from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.weaviate_client import WeaviateLeaseDB
from config.logging_config import setup_logging

# Load environment
load_dotenv()
logger = setup_logging()


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from PDF file.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Extracted text
    """
    try:
        from pypdf import PdfReader
        
        reader = PdfReader(pdf_path)
        text_parts = []
        
        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if text.strip():
                text_parts.append(f"[Page {page_num}]\n{text}")
        
        full_text = "\n\n".join(text_parts)
        logger.info(f"Extracted {len(full_text)} characters from {len(reader.pages)} pages")
        
        return full_text
        
    except ImportError:
        logger.error("pypdf not installed. Run: pip install pypdf")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error extracting PDF: {e}")
        sys.exit(1)


def chunk_by_sections(text: str, chunk_size: int = 800, chunk_overlap: int = 100) -> List[Dict[str, str]]:
    """
    Chunk text using RecursiveCharacterTextSplitter.

    Tries to split on paragraph breaks, then newlines, then sentences,
    then words — preserving semantic meaning at each level.

    Args:
        text: Full lease text
        chunk_size: Target characters per chunk
        chunk_overlap: Overlap between consecutive chunks to preserve context

    Returns:
        List of chunks with content and section info
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    raw_chunks = splitter.split_text(text)

    chunks = []
    for i, chunk in enumerate(raw_chunks):
        # Try to derive a section label from the first line of the chunk
        first_line = chunk.strip().splitlines()[0][:60] if chunk.strip() else f"Chunk {i + 1}"
        chunks.append({
            "section": first_line,
            "content": chunk.strip()
        })

    logger.info(f"RecursiveCharacterTextSplitter created {len(chunks)} chunks "
                f"(size={chunk_size}, overlap={chunk_overlap})")
    return chunks


def chunk_by_size(text: str, chunk_size: int = 800, chunk_overlap: int = 100) -> List[Dict[str, str]]:
    """
    Fallback: same RecursiveCharacterTextSplitter with tighter size.
    Kept for API compatibility with load_lease_chromadb.py.
    """
    return chunk_by_sections(text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)


def load_into_weaviate(chunks: List[Dict[str, str]]):
    """
    Load chunks into Weaviate.
    
    Args:
        chunks: List of document chunks
    """
    try:
        # Initialize Weaviate client
        weaviate_url = os.getenv("WEAVIATE_URL", "http://localhost:8080")
        weaviate_key = os.getenv("WEAVIATE_API_KEY")
        
        logger.info(f"Connecting to Weaviate at {weaviate_url}")
        client = WeaviateLeaseDB(url=weaviate_url, api_key=weaviate_key)
        
        # Create collection
        logger.info("Creating collection...")
        client.create_collection()
        
        # Ingest documents
        logger.info(f"Ingesting {len(chunks)} chunks...")
        client.ingest_documents(chunks)
        
        logger.info("✅ Successfully loaded lease data into Weaviate!")
        
        # Close connection
        client.close()
        
    except Exception as e:
        logger.error(f"Error loading into Weaviate: {e}")
        logger.error("Make sure Weaviate is running and OPENAI_API_KEY is set")
        sys.exit(1)


def main():
    """Main processing function."""
    print("=" * 60)
    print("Lease PDF Processor")
    print("=" * 60)
    print()
    
    # Check arguments
    if len(sys.argv) < 2:
        print("Usage: python scripts/process_lease_pdf.py <path_to_pdf>")
        print()
        print("Example:")
        print("  python scripts/process_lease_pdf.py data/my_lease.pdf")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        print(f"❌ Error: File not found: {pdf_path}")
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
    
    # Confirm
    response = input("Load into Weaviate? (y/n): ").strip().lower()
    if response != 'y':
        print("Cancelled.")
        sys.exit(0)
    
    # Step 3: Load into Weaviate
    print()
    print("Step 3: Loading into Weaviate...")
    load_into_weaviate(chunks)
    
    print()
    print("=" * 60)
    print("✅ Done! Your lease is now searchable.")
    print()
    print("Test it with:")
    print("  python src/cli_langgraph.py")
    print()
    print("Try queries like:")
    print("  - What is the pet policy?")
    print("  - When is rent due?")
    print("  - What's the security deposit?")
    print("=" * 60)


if __name__ == "__main__":
    main()
