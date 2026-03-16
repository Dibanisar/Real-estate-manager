"""Test CSV-driven intent recognizer."""

import asyncio
import logging
import os
from dotenv import load_dotenv
from src.agents.intent_recognizer import IntentRecognizerAgent

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_intent_recognizer():
    """Test the CSV-driven intent recognizer."""
    print("=" * 60)
    print("Testing CSV-Driven Intent Recognizer")
    print("=" * 60)
    
    # Initialize agent
    agent = IntentRecognizerAgent()
    
    # Test messages
    test_messages = [
        "What's the pet policy?",
        "When does my lease end?",
        "My neighbor is too loud",
        "The AC is broken",
        "Can I paint my walls?",
        "What's my rent amount?",
        "I want to file a complaint",
        "The sink is leaking"
    ]
    
    print("\n📋 Testing intent classification:\n")
    
    for message in test_messages:
        print(f"User: {message}")
        intent = await agent.classify_intent(message)
        print(f"  → Intent: {intent.type.value}")
        print(f"  → Confidence: {intent.confidence:.2f}")
        print(f"  → Entities: {intent.entities}")
        print()
    
    # Test config reload
    print("\n🔄 Testing config reload...")
    agent.reload_config()
    print("✅ Config reloaded successfully")
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_intent_recognizer())
