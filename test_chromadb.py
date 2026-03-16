"""Test ChromaDB setup."""

from dotenv import load_dotenv
from src.database.chromadb_client import ChromaDBLeaseDB

# Load environment variables
load_dotenv()

def test_chromadb():
    print("Testing ChromaDB setup...")
    print()
    
    # Initialize client
    print("1. Initializing ChromaDB client...")
    client = ChromaDBLeaseDB()
    print("   ✅ Client initialized")
    print()
    
    # Test search
    print("2. Testing search for 'pet policy'...")
    results = client.hybrid_search("pet policy", limit=2)
    print(f"   ✅ Found {len(results)} results")
    print()
    
    if results:
        print("3. First result:")
        print(f"   Section: {results[0].section}")
        print(f"   Similarity: {results[0].similarity_score:.3f}")
        print(f"   Content preview: {results[0].content[:150]}...")
        print()
    
    print("✅ ChromaDB is working correctly!")
    client.close()

if __name__ == "__main__":
    test_chromadb()
