"""Test what response the app gives for a lease question."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

# Import after loading env
from src.app import ChatbotSession

async def test_lease_question():
    print("=" * 70)
    print("Testing Lease Question Response")
    print("=" * 70)
    print()
    
    # Create a session
    session = ChatbotSession("T001")
    
    # Test lease question
    question = "What is the pet policy?"
    print(f"Question: {question}")
    print("-" * 70)
    
    response = await session.process_message(question)
    
    print(f"Response: {response}")
    print()
    print("=" * 70)
    
    # Check if it's the old error
    if "Weaviate" in response:
        print("❌ ERROR: Still showing old Weaviate message!")
        print("   This means an old version is cached.")
    elif "ChromaDB" in response and "not available" in response:
        print("⚠️  ChromaDB not initialized properly")
    elif len(response) > 100:
        print("✅ SUCCESS: Lease Q&A is working!")
    else:
        print("⚠️  Unexpected response")

if __name__ == "__main__":
    asyncio.run(test_lease_question())
