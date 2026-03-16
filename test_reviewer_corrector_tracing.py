"""Test that reviewer and corrector nodes are being traced."""

import asyncio
import os
from dotenv import load_dotenv

# Load env FIRST before any imports
load_dotenv()

from src.app import ChatbotSession
from src.observability import flush_traces, is_tracing_enabled


async def test_reviewer_corrector():
    """Test reviewer and corrector node tracing."""
    print("=" * 60)
    print("Testing Reviewer & Corrector Node Tracing")
    print("=" * 60)
    
    if not is_tracing_enabled():
        print("⚠️  Langfuse tracing is not enabled!")
        print("Check your .env file for LANGFUSE credentials")
        return
    
    print("✅ Langfuse tracing enabled\n")
    
    # Create session
    session = ChatbotSession("T001")
    
    # Test lease question (should trigger reviewer and possibly corrector)
    print("📋 Testing lease question (triggers reviewer):\n")
    
    test_queries = [
        "What's the pet policy?",
        "When does my lease end?",
    ]
    
    for query in test_queries:
        print(f"User: {query}")
        response = await session.process_message(query)
        print(f"MARK: {response[:200]}...\n")
    
    # Flush traces
    print("🔄 Flushing traces to Langfuse...")
    flush_traces()
    
    print("\n" + "=" * 60)
    print("✅ Test complete!")
    print("=" * 60)
    print("\n📊 Check Langfuse dashboard for these traces:")
    print("   - process_message")
    print("   - classify_domain")
    print("   - classify_intent")
    print("   - retrieve_lease_info")
    print("   - chromadb_hybrid_search")
    print("   - synthesize_lease_response")
    print("   - review_response  ← NEW!")
    print("   - correct_response ← NEW! (if review failed)")
    print("   - get_tenant_data")
    print("\n💡 Filter by date: Today")
    print(f"💡 Dashboard: {os.getenv('LANGFUSE_BASE_URL', 'https://cloud.langfuse.com')}")


if __name__ == "__main__":
    asyncio.run(test_reviewer_corrector())
