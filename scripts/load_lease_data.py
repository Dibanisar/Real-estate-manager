"""Script to load sample lease data into Weaviate."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dotenv import load_dotenv
from src.database.weaviate_client import WeaviateLeaseDB
from data.sample_lease import get_all_sections

# Load environment variables
load_dotenv()


def main():
    """Load sample lease data into Weaviate."""
    print("=" * 60)
    print("Loading Sample Lease Data into Weaviate")
    print("=" * 60)
    
    try:
        # Get Weaviate configuration
        weaviate_url = os.getenv("WEAVIATE_URL", "http://localhost:8080")
        weaviate_api_key = os.getenv("WEAVIATE_API_KEY")
        
        print(f"\nConnecting to Weaviate at {weaviate_url}...")
        
        # Initialize Weaviate client
        client = WeaviateLeaseDB(url=weaviate_url, api_key=weaviate_api_key)
        
        print("✓ Connected successfully")
        
        # Create collection
        print("\nCreating LeaseDocuments collection...")
        client.create_collection()
        print("✓ Collection ready")
        
        # Get sample lease sections
        sections = get_all_sections()
        print(f"\nLoading {len(sections)} lease sections...")
        
        # Ingest documents
        client.ingest_documents(sections)
        print(f"✓ Loaded {len(sections)} sections successfully")
        
        # Test search
        print("\n" + "=" * 60)
        print("Testing Hybrid Search")
        print("=" * 60)
        
        test_queries = [
            "What is the pet policy?",
            "When is rent due?",
            "Can I smoke in my apartment?",
            "How do I request maintenance?"
        ]
        
        for query in test_queries:
            print(f"\nQuery: {query}")
            results = client.hybrid_search(query, limit=2)
            
            if results:
                print(f"Found {len(results)} results:")
                for i, chunk in enumerate(results, 1):
                    print(f"  {i}. Section {chunk.section} (score: {chunk.similarity_score:.3f})")
                    print(f"     {chunk.content[:100]}...")
            else:
                print("  No results found")
        
        print("\n" + "=" * 60)
        print("✓ Data loading complete!")
        print("=" * 60)
        
        # Close connection
        client.close()
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nMake sure Weaviate is running and accessible.")
        print("You can start Weaviate with Docker:")
        print("  docker run -d -p 8080:8080 semitechnologies/weaviate:latest")
        sys.exit(1)


if __name__ == "__main__":
    main()
