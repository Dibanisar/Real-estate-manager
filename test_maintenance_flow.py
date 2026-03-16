"""Test the maintenance request flow with short answers."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

from src.app import ChatbotSession

async def test_maintenance_flow():
    print("=" * 70)
    print("Testing Maintenance Request Flow")
    print("=" * 70)
    print()
    
    session = ChatbotSession("T001")
    
    # Conversation flow
    messages = [
        "My sink is leaking",
        "Bathroom",  # Short answer for location
        "high",      # Short answer for urgency
        "yes"        # Confirm
    ]
    
    for msg in messages:
        print(f"User: {msg}")
        response = await session.process_message(msg)
        print(f"Bot: {response}")
        print("-" * 70)
        print()
    
    print("=" * 70)
    if "MNT-" in response:
        print("✅ SUCCESS: Maintenance flow completed!")
    else:
        print("❌ FAILED: Maintenance flow did not complete")

if __name__ == "__main__":
    asyncio.run(test_maintenance_flow())
