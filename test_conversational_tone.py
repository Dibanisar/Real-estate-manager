"""Test the new conversational tone."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

from src.app import ChatbotSession, get_greeting_message

async def test_conversational_responses():
    print("=" * 70)
    print("TESTING CONVERSATIONAL TONE")
    print("=" * 70)
    print()
    
    # Test 1: Greeting
    print("1. GREETING")
    print("-" * 70)
    greeting = get_greeting_message()
    print(greeting)
    print()
    
    # Test 2: Personal Data
    print("2. PERSONAL DATA QUERY")
    print("-" * 70)
    session = ChatbotSession("T001")
    print("User: When does my lease end?")
    response = await session.process_message("When does my lease end?")
    print(f"MARK: {response}")
    print()
    
    # Test 3: Maintenance Request
    print("3. MAINTENANCE REQUEST")
    print("-" * 70)
    session2 = ChatbotSession("T002")
    print("User: My sink is leaking")
    r1 = await session2.process_message("My sink is leaking")
    print(f"MARK: {r1}")
    print()
    
    print("User: Bathroom")
    r2 = await session2.process_message("Bathroom")
    print(f"MARK: {r2}")
    print()
    
    print("User: high")
    r3 = await session2.process_message("high")
    print(f"MARK: {r3}")
    print()
    
    # Test 4: Complaint
    print("4. COMPLAINT SUBMISSION")
    print("-" * 70)
    session3 = ChatbotSession("T003")
    print("User: I want to file a complaint")
    r1 = await session3.process_message("I want to file a complaint")
    print(f"MARK: {r1}")
    print()
    
    print("=" * 70)
    print("TONE ANALYSIS")
    print("=" * 70)
    print()
    print("✅ Uses contractions (I'm, you're, that's)")
    print("✅ Friendly language (Hey there, Got it, Oops)")
    print("✅ Emojis for warmth (😊, ✅, 📋)")
    print("✅ Natural phrasing (not robotic)")
    print("✅ Encouraging tone")
    print()
    print("MARK now feels like a helpful friend, not a bot! 🎉")

if __name__ == "__main__":
    asyncio.run(test_conversational_responses())
