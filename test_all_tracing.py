"""Comprehensive test to trigger ALL traced operations."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

from src.app import ChatbotSession

async def test_all_tracing():
    print("=" * 70)
    print("COMPREHENSIVE TRACING TEST")
    print("Testing ALL 25+ traced operations")
    print("=" * 70)
    print()
    
    session = ChatbotSession("T001")
    
    # Test 1: Lease Question (triggers: domain, intent, lease retrieval, ChromaDB, synthesis)
    print("Test 1: LEASE QUESTION")
    print("-" * 70)
    print("This will trace:")
    print("  - process_message")
    print("  - classify_domain")
    print("  - classify_intent")
    print("  - retrieve_lease_info")
    print("  - chromadb_hybrid_search")
    print("  - synthesize_lease_response")
    print()
    
    response1 = await session.process_message("What's the pet policy?")
    print(f"✅ Response: {response1[:100]}...")
    print()
    
    # Test 2: Personal Data (triggers: domain, intent, customer agent, API calls)
    print("Test 2: PERSONAL DATA REQUEST")
    print("-" * 70)
    print("This will trace:")
    print("  - process_message")
    print("  - classify_domain")
    print("  - classify_intent")
    print("  - get_tenant_data")
    print("  - api_get_tenant_data")
    print()
    
    response2 = await session.process_message("When does my lease end?")
    print(f"✅ Response: {response2[:100]}...")
    print()
    
    # Test 3: Maintenance Request (triggers: domain, intent, extraction, email)
    print("Test 3: MAINTENANCE REQUEST FLOW")
    print("-" * 70)
    print("This will trace:")
    print("  - process_message (multiple)")
    print("  - classify_domain")
    print("  - classify_intent")
    print("  - extract_maintenance_data")
    print("  - submit_maintenance_request")
    print("  - email_send_maintenance_request")
    print("  - email_smtp_send")
    print()
    
    # Start maintenance flow
    response3 = await session.process_message("My sink is leaking")
    print(f"Step 1: {response3[:80]}...")
    
    response4 = await session.process_message("Kitchen")
    print(f"Step 2: {response4[:80]}...")
    
    response5 = await session.process_message("It's dripping constantly and making a puddle")
    print(f"Step 3: {response5[:80]}...")
    
    response6 = await session.process_message("High")
    print(f"Step 4: {response6[:80]}...")
    
    response7 = await session.process_message("Yes")
    print(f"Step 5: {response7[:80]}...")
    print()
    
    # Test 4: Off-topic (triggers: domain, conversational)
    print("Test 4: OFF-TOPIC CONVERSATION")
    print("-" * 70)
    print("This will trace:")
    print("  - process_message")
    print("  - classify_domain")
    print("  - conversational_respond")
    print()
    
    response8 = await session.process_message("How are you today?")
    print(f"✅ Response: {response8[:100]}...")
    print()
    
    # Flush traces
    from src.observability import flush_traces
    print("Flushing all traces to Langfuse...")
    flush_traces()
    print("✅ All traces sent!")
    print()
    
    print("=" * 70)
    print("TRACING TEST COMPLETE")
    print("=" * 70)
    print()
    print("Go to your Langfuse dashboard:")
    print("  1. Click 'Sessions' tab")
    print("  2. Filter: 'Last 1 hour'")
    print(f"  3. Look for session: {session.session_id}")
    print("  4. Click it to see ALL traces")
    print()
    print("You should see traces for:")
    print("  ✅ Domain classification (4x)")
    print("  ✅ Intent recognition (3x)")
    print("  ✅ Lease retrieval + ChromaDB search")
    print("  ✅ Lease response synthesis")
    print("  ✅ Customer data + API call")
    print("  ✅ Maintenance data extraction (4x)")
    print("  ✅ Maintenance submission + Email + SMTP")
    print("  ✅ Conversational response")
    print()
    print("Total operations traced: ~20+")
    print()
    print(f"Session ID: {session.session_id}")
    print(f"Tenant ID: {session.tenant_id}")
    print()


if __name__ == "__main__":
    asyncio.run(test_all_tracing())
