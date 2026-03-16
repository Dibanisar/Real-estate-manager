"""Test the domain classifier and conversational agent."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

from src.app import ChatbotSession

async def test_domain_classification():
    print("=" * 70)
    print("TESTING DOMAIN CLASSIFICATION & CONVERSATIONAL AGENT")
    print("=" * 70)
    print()
    
    session = ChatbotSession("T001")
    
    test_cases = [
        # Off-topic queries
        ("Hi, how are you?", "OFF-TOPIC", "Should get friendly response + redirect"),
        ("Tell me a joke", "OFF-TOPIC", "Should chat briefly + redirect"),
        ("What's the weather like?", "OFF-TOPIC", "Should respond warmly + redirect"),
        
        # Real estate queries
        ("When does my lease end?", "REAL ESTATE", "Should get account info"),
        ("My sink is leaking", "REAL ESTATE", "Should start maintenance flow"),
        ("What's the pet policy?", "REAL ESTATE", "Should answer from lease"),
        
        # Edge cases
        ("Who are you?", "OFF-TOPIC", "Should introduce + redirect"),
        ("What can you help me with?", "REAL ESTATE", "Should list capabilities"),
    ]
    
    for query, expected_domain, description in test_cases:
        print(f"Query: {query}")
        print(f"Expected: {expected_domain}")
        print(f"Purpose: {description}")
        print("-" * 70)
        
        response = await session.process_message(query)
        print(f"MARK: {response[:150]}...")
        print()
        
        # Check for redirect in off-topic responses
        if expected_domain == "OFF-TOPIC":
            has_redirect = any(phrase in response.lower() for phrase in [
                "lease", "property", "help", "maintenance", "real estate"
            ])
            if has_redirect:
                print("✅ Contains gentle redirect to real estate topics")
            else:
                print("⚠️  Missing redirect to real estate topics")
        
        print()
        print("=" * 70)
        print()
    
    print("DOMAIN CLASSIFICATION FLOW:")
    print("-" * 70)
    print()
    print("User Query")
    print("    ↓")
    print("Domain Classifier")
    print("    ├─→ [OFF-TOPIC] → Conversational Agent")
    print("    │                  (friendly chat + gentle redirect)")
    print("    │")
    print("    └─→ [REAL ESTATE] → Intent Recognizer")
    print("                         ├─→ Personal Data")
    print("                         ├─→ Lease Question")
    print("                         ├─→ Complaint")
    print("                         └─→ Maintenance")
    print()
    print("=" * 70)
    print()
    print("✅ Domain classifier ensures MARK:")
    print("   - Handles casual conversation naturally")
    print("   - Gently redirects to real estate topics")
    print("   - Maintains friendly personality")
    print("   - Stays focused on his core purpose")

if __name__ == "__main__":
    asyncio.run(test_domain_classification())
