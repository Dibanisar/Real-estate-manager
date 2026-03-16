"""Simple test for context switching."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

from src.app import ChatbotSession

async def test_context_switch():
    print("Testing Context-Aware Intent Routing")
    print("=" * 70)
    print()
    
    session = ChatbotSession("T001")
    
    # Test 1: Start maintenance, then switch to lease question
    print("Scenario: Start maintenance, then ask lease question")
    print("-" * 70)
    
    print("User: My sink is leaking")
    r1 = await session.process_message("My sink is leaking")
    print(f"Bot: {r1[:60]}...")
    print()
    
    print("User: Actually, what is the pet policy?")
    r2 = await session.process_message("Actually, what is the pet policy?")
    print(f"Bot: {r2[:100]}...")
    print()
    
    if "pet" in r2.lower() or "section" in r2.lower():
        print("✅ SUCCESS: Bot switched to lease question!")
    else:
        print("❌ FAILED: Bot did not switch topics")
    
    print()
    print("=" * 70)
    
    # Test 2: Short answers maintain context
    print()
    print("Scenario: Short answers during maintenance")
    print("-" * 70)
    
    session2 = ChatbotSession("T002")
    
    print("User: The AC is broken")
    r1 = await session2.process_message("The AC is broken")
    print(f"Bot: {r1[:60]}...")
    print()
    
    print("User: Living room")
    r2 = await session2.process_message("Living room")
    print(f"Bot: {r2[:60]}...")
    print()
    
    if "urgent" in r2.lower() or "issue" in r2.lower():
        print("✅ SUCCESS: Bot maintained maintenance context!")
    else:
        print("❌ FAILED: Bot lost context")
    
    print()
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(test_context_switch())
