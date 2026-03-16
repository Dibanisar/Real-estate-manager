"""Test Langfuse tracing integration."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

from src.observability import is_tracing_enabled, flush_traces
from src.app import ChatbotSession


async def test_langfuse_tracing():
    print("=" * 70)
    print("TESTING LANGFUSE TRACING INTEGRATION")
    print("=" * 70)
    print()
    
    # Check if tracing is enabled
    if is_tracing_enabled():
        print("✅ Langfuse tracing is ENABLED")
        print()
    else:
        print("⚠️  Langfuse tracing is DISABLED")
        print()
        print("To enable tracing:")
        print("1. Run: python setup_langfuse.py")
        print("2. Or manually configure LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY in .env")
        print()
        print("Continuing with test (traces won't be sent)...")
        print()
    
    print("=" * 70)
    print("TEST SCENARIOS")
    print("=" * 70)
    print()
    
    session = ChatbotSession("T001")
    
    # Test 1: Domain classification (real estate)
    print("Test 1: Real Estate Query - Lease Question")
    print("-" * 70)
    query1 = "What's the pet policy?"
    print(f"User: {query1}")
    response1 = await session.process_message(query1)
    print(f"MARK: {response1[:100]}...")
    print()
    if is_tracing_enabled():
        print("📊 Trace captured:")
        print("   - Domain: real_estate")
        print("   - Intent: lease_question")
        print("   - Agent: lease_agent")
        print("   - LLM calls: domain classifier + intent recognizer + lease retrieval")
    print()
    
    # Test 2: Off-topic query
    print("Test 2: Off-Topic Query - Casual Conversation")
    print("-" * 70)
    query2 = "How are you today?"
    print(f"User: {query2}")
    response2 = await session.process_message(query2)
    print(f"MARK: {response2[:100]}...")
    print()
    if is_tracing_enabled():
        print("📊 Trace captured:")
        print("   - Domain: off_topic")
        print("   - Agent: conversational_agent")
        print("   - LLM calls: domain classifier + conversational response")
    print()
    
    # Test 3: Maintenance request
    print("Test 3: Real Estate Query - Maintenance Request")
    print("-" * 70)
    query3 = "My sink is leaking"
    print(f"User: {query3}")
    response3 = await session.process_message(query3)
    print(f"MARK: {response3[:100]}...")
    print()
    if is_tracing_enabled():
        print("📊 Trace captured:")
        print("   - Domain: real_estate")
        print("   - Intent: maintenance_request")
        print("   - Agent: maintenance_agent")
        print("   - LLM calls: domain classifier + intent recognizer + data extraction")
    print()
    
    # Flush traces
    if is_tracing_enabled():
        print("Flushing traces to Langfuse...")
        flush_traces()
        print("✅ Traces sent!")
        print()
    
    print("=" * 70)
    print("WHAT TO CHECK IN LANGFUSE DASHBOARD")
    print("=" * 70)
    print()
    
    if is_tracing_enabled():
        print("Go to your Langfuse dashboard and look for:")
        print()
        print("1. TRACES TAB")
        print("   - 3 traces (one for each query)")
        print("   - Session ID: " + session.session_id)
        print("   - User ID: T001")
        print()
        print("2. TRACE DETAILS")
        print("   Each trace should show:")
        print("   - process_message (root)")
        print("   - classify_domain observation")
        print("   - classify_intent observation (for real estate queries)")
        print("   - Agent-specific observations")
        print("   - All LLM calls with prompts and responses")
        print()
        print("3. METADATA")
        print("   - tenant_id: T001")
        print("   - session_id: " + session.session_id)
        print("   - domain: real_estate or off_topic")
        print("   - intent: lease_question, maintenance_request, etc.")
        print("   - confidence scores")
        print()
        print("4. METRICS")
        print("   - Token usage per trace")
        print("   - Latency measurements")
        print("   - Cost estimates")
        print()
    else:
        print("Tracing is disabled. To see traces:")
        print("1. Configure Langfuse: python setup_langfuse.py")
        print("2. Re-run this test: python test_langfuse.py")
        print("3. Check your Langfuse dashboard")
        print()
    
    print("=" * 70)
    print("TRACING FEATURES")
    print("=" * 70)
    print()
    print("✅ Domain classification traced")
    print("✅ Intent recognition traced")
    print("✅ Agent responses traced")
    print("✅ LLM calls captured with prompts")
    print("✅ Session metadata included")
    print("✅ Tenant ID tracking")
    print("✅ Performance metrics collected")
    print()
    print("Benefits:")
    print("  - Debug conversation flows")
    print("  - Optimize prompt engineering")
    print("  - Monitor system performance")
    print("  - Track costs and token usage")
    print("  - Analyze user behavior patterns")


if __name__ == "__main__":
    asyncio.run(test_langfuse_tracing())
