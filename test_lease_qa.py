"""Test lease Q&A functionality end-to-end."""

import asyncio
from dotenv import load_dotenv

from src.database.chromadb_client import ChromaDBLeaseDB
from src.agents.lease_agent import LeaseRetrievalAgent

load_dotenv()


async def test_lease_qa():
    """Test lease Q&A with sample questions."""
    print("=" * 60)
    print("Testing Lease Q&A Functionality")
    print("=" * 60)
    print()
    
    # Initialize
    print("1. Initializing ChromaDB and Lease Agent...")
    db_client = ChromaDBLeaseDB()
    lease_agent = LeaseRetrievalAgent(db_client)
    print("   ✅ Ready")
    print()
    
    # Test questions
    questions = [
        "What is the pet policy?",
        "When is rent due?",
        "What's the security deposit?",
        "Can I sublease the property?",
    ]
    
    for i, question in enumerate(questions, 1):
        print(f"{i}. Question: {question}")
        print("-" * 60)
        
        response = await lease_agent.retrieve_lease_info(question)
        
        print(f"Answer: {response.answer}")
        print(f"Confidence: {response.confidence:.2f}")
        print(f"Sources: {len(response.source_chunks)} sections")
        
        if response.source_chunks:
            print(f"Top section: {response.source_chunks[0].section}")
        
        print()
    
    db_client.close()
    print("=" * 60)
    print("✅ Lease Q&A test complete!")
    print()
    print("Start the full app with: python src/app.py")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_lease_qa())
