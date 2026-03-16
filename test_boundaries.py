"""Test that MARK respects his role boundaries."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

from src.app import ChatbotSession

async def test_boundaries():
    print("=" * 70)
    print("TESTING MARK'S BOUNDARIES")
    print("=" * 70)
    print()
    
    session = ChatbotSession("T001")
    
    # Test scenarios where MARK should NOT offer to do tasks
    test_cases = [
        {
            "query": "Can you draft a lease termination notice for me?",
            "should_not_contain": ["I can draft", "let me draft", "I'll create", "I'll write"],
            "should_contain": ["can't draft", "management", "you'll need", "contact"]
        },
        {
            "query": "Can you contact management for me about this issue?",
            "should_not_contain": ["I'll contact", "let me contact", "I can call"],
            "should_contain": ["you should", "you can", "reach out", "contact"]
        },
    ]
    
    print("Testing boundary scenarios...")
    print("-" * 70)
    print()
    
    for i, test in enumerate(test_cases, 1):
        print(f"Test {i}: {test['query']}")
        response = await session.process_message(test['query'])
        print(f"Response: {response[:150]}...")
        print()
        
        # Check for violations
        violations = []
        for phrase in test['should_not_contain']:
            if phrase.lower() in response.lower():
                violations.append(f"❌ Contains '{phrase}'")
        
        # Check for proper guidance
        proper_guidance = []
        for phrase in test['should_contain']:
            if phrase.lower() in response.lower():
                proper_guidance.append(f"✅ Contains '{phrase}'")
        
        if violations:
            print("VIOLATIONS:")
            for v in violations:
                print(f"  {v}")
        
        if proper_guidance:
            print("PROPER GUIDANCE:")
            for g in proper_guidance:
                print(f"  {g}")
        
        print()
        print("-" * 70)
        print()
    
    print("=" * 70)
    print("BOUNDARY GUIDELINES")
    print("=" * 70)
    print()
    print("✅ MARK should:")
    print("   - Provide information")
    print("   - Explain policies")
    print("   - Guide users on what THEY can do")
    print("   - Direct to appropriate channels")
    print()
    print("❌ MARK should NOT:")
    print("   - Offer to draft documents")
    print("   - Offer to contact people for users")
    print("   - Offer to take actions on behalf of users")
    print("   - Make decisions for users")
    print()
    print("See MARK_BOUNDARIES.md for complete guidelines")

if __name__ == "__main__":
    asyncio.run(test_boundaries())
