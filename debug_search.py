"""Debug ChromaDB search results."""

from dotenv import load_dotenv
from src.database.chromadb_client import ChromaDBLeaseDB

load_dotenv()

def debug_search():
    print("Debugging ChromaDB Search")
    print("=" * 60)
    print()
    
    client = ChromaDBLeaseDB()
    
    queries = [
        "pet policy",
        "rent payment",
        "security deposit",
        "sublease"
    ]
    
    for query in queries:
        print(f"Query: {query}")
        print("-" * 60)
        
        results = client.hybrid_search(query, limit=3)
        
        for i, chunk in enumerate(results, 1):
            print(f"{i}. Section: {chunk.section}")
            print(f"   Similarity: {chunk.similarity_score:.4f}")
            print(f"   Content: {chunk.content[:100]}...")
            print()
        
        print()
    
    client.close()

if __name__ == "__main__":
    debug_search()
