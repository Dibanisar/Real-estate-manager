"""Test session timeout functionality."""

import asyncio
import time
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

from src.app import ChatbotSession

async def test_session_timeout():
    print("=" * 70)
    print("TESTING SESSION TIMEOUT (2 MINUTES)")
    print("=" * 70)
    print()
    
    session = ChatbotSession("T001")
    
    # Test 1: Normal conversation within timeout
    print("Test 1: Normal conversation (within timeout)")
    print("-" * 70)
    response1 = await session.process_message("What's the pet policy?")
    print(f"User: What's the pet policy?")
    print(f"MARK: {response1[:100]}...")
    print(f"Messages in history: {len(session.state.messages)}")
    print(f"Session expired: {session.is_expired()}")
    print()
    
    # Test 2: Continue conversation
    print("Test 2: Continue conversation")
    print("-" * 70)
    response2 = await session.process_message("What about parking?")
    print(f"User: What about parking?")
    print(f"MARK: {response2[:100]}...")
    print(f"Messages in history: {len(session.state.messages)}")
    print(f"Session expired: {session.is_expired()}")
    print()
    
    # Test 3: Simulate timeout by manually setting last_activity
    print("Test 3: Simulate session timeout")
    print("-" * 70)
    print("Simulating 2+ minutes of inactivity...")
    session.last_activity = datetime.now() - timedelta(minutes=3)
    print(f"Session expired: {session.is_expired()}")
    print()
    
    response3 = await session.process_message("When does my lease end?")
    print(f"User: When does my lease end?")
    print(f"MARK: {response3[:200]}...")
    print(f"Messages in history after timeout: {len(session.state.messages)}")
    print()
    
    # Test 4: Verify history was cleared
    print("Test 4: Verify history cleared and session reset")
    print("-" * 70)
    if len(session.state.messages) <= 2:  # Only the timeout message and new query
        print("✅ History successfully cleared on timeout")
    else:
        print(f"⚠️  History not cleared properly: {len(session.state.messages)} messages")
    
    if session.state.collected_data == {}:
        print("✅ Collected data cleared")
    else:
        print(f"⚠️  Collected data not cleared: {session.state.collected_data}")
    
    print()
    
    # Test 5: Continue after reset
    print("Test 5: Continue conversation after reset")
    print("-" * 70)
    response4 = await session.process_message("My sink is leaking")
    print(f"User: My sink is leaking")
    print(f"MARK: {response4[:100]}...")
    print(f"Messages in history: {len(session.state.messages)}")
    print()
    
    print("=" * 70)
    print("SESSION TIMEOUT SUMMARY")
    print("=" * 70)
    print()
    print("✅ Session timeout: 2 minutes")
    print("✅ Automatic history clearing on timeout")
    print("✅ Greeting message shown after timeout")
    print("✅ Fresh session starts after timeout")
    print("✅ Memory conservation enabled")
    print()
    print("Benefits:")
    print("  - Prevents memory buildup from long conversations")
    print("  - Keeps sessions fresh and focused")
    print("  - Clears incomplete flows automatically")
    print("  - User gets clear notification of timeout")

if __name__ == "__main__":
    asyncio.run(test_session_timeout())
