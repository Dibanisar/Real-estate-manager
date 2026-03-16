"""Process lease PDF and load into Weaviate."""

import os
import sys
import re
from pathlib import Path
from typing import List, Dict

from dotenv import load_dotenv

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


def chunk_by_sections(text: str) -> List[Dict[str, str]]:
    """
    Chunk text by sections (numbered or titled).
    
    Args:
        text: Full lease text
        
    Returns:
        List of chunks with content and section info
    """
    chunks = []
    
    # Try to find numbered sections (e.g., "1.0 TITLE", "1. TITLE", "Section 1:")
    section_pattern = r'(?:^|\n)(?:Section\s+)?(\d+\.?\d*)\s+([A-Z][A-Z\s]+?)(?:\n|$)'
    matches = list(re.finditer(section_pattern, text, re.MULTILINE))
    
    if matches:
        logger.info(f"Found {len(matches)} sections")
        
        for i, match in enumerate(matches):
            section_num = match.group(1)
            section_title = match.group(2).strip()
            
            # Get content until next section
            start = match.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            content = text[start:end].strip()
            
            if content:
                chunks.append({
                    "section": f"{section_num} {section_title}",
                    "content": content
                })
    else:
        # Fallback: chunk by pages
        logger.info("No clear sections found, chunking by pages")
        page_pattern = r'\[Page (\d+)\]\n(.*?)(?=\[Page \d+\]|$)'
        matches = re.finditer(page_pattern, text, re.DOTALL)
        
        for match in matches:
            page_num = match.group(1)
            content = match.group(2).strip()
            
            if content:
                chunks.append({
                    "section": f"Page {page_num}",
                    "content": content
                })
    
    logger.info(f"Created {len(chunks)} chunks")
    return chunks


def chunk_by_size(text: str, max_words: int = 400) -> List[Dict[str, str]]:
    """
    Chunk text by word count (fallback method).
    
    Args:
        text: Full text
        max_words: Maximum words per chunk
        
    Returns:
        List of chunks
    """
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), max_words):
        chunk_words = words[i:i + max_words]
        content = " ".join(chunk_words)
        
        chunks.append({
            "section": f"Chunk {i // max_words + 1}",
            "content": content
        })
    
    logger.info(f"Created {len(chunks)} chunks by size")
    return chunks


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
