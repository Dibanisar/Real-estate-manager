"""Test dynamic few-shot prompting with similarity-based example retrieval."""

import asyncio
from dotenv import load_dotenv
load_dotenv()

from src.agents.intent_recognizer import IntentRecognizerAgent


async def test_dynamic_few_shot():
    """Test that examples are dynamically retrieved based on similarity."""
    print("=" * 70)
    print("Testing Dynamic Few-Shot Prompting")
    print("=" * 70)
    
    # Initialize agent
    agent = IntentRecognizerAgent()
    
    # Test queries with expected similar examples
    test_cases = [
        {
            'query': 'Can I install a satellite dish?',
            'expected_intent': 'lease_question',
            'expected_similar': ['pet policy', 'paint', 'modifications']
        },
        {
            'query': 'How much do I owe this month?',
            'expected_intent': 'personal_data',
            'expected_similar': ['payment', 'rent', 'lease end']
        },
        {
            'query': 'The toilet is overflowing',
            'expected_intent': 'maintenance_request',
            'expected_similar': ['sink', 'AC', 'leak']
        },
        {
            'query': 'My upstairs neighbor is too noisy',
            'expected_intent': 'complaint',
            'expected_similar': ['complaint', 'neighbor', 'noise']
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*70}")
        print(f"Test {i}: {test['query']}")
        print('='*70)
        
        # Find similar examples
        similar = agent._find_similar_examples(test['query'], top_k=5)
        
        print("\n📊 Top 5 Similar Examples (by semantic similarity):")
        for j, ex in enumerate(similar, 1):
            print(f"  {j}. [{ex['similarity']:.3f}] \"{ex['utterance']}\" → {ex['intent'].upper()}")
        
        # Get the prompt that would be sent to LLM
        prompt = agent._get_system_prompt(user_message=test['query'])
        
        print("\n📝 Few-Shot Examples in Prompt:")
        lines = prompt.split('\n')
        in_examples = False
        for line in lines:
            if 'Examples:' in line:
                in_examples = True
                continue
            if in_examples and '→' in line:
                print(f"  {line.strip()}")
            if 'Extract entities:' in line:
                break
        
        # Classify
        intent = await agent.classify_intent(test['query'])
        
        print(f"\n✅ Classification Result:")
        print(f"   Intent: {intent.type.value}")
        print(f"   Confidence: {intent.confidence:.2f}")
        print(f"   Expected: {test['expected_intent']}")
        
        match = "✅ CORRECT" if intent.type.value == test['expected_intent'] else "❌ WRONG"
        print(f"   {match}")
    
    print("\n" + "=" * 70)
    print("✅ Dynamic Few-Shot Testing Complete!")
    print("=" * 70)
    print("\n💡 Key Insight:")
    print("   Each query gets different examples based on semantic similarity!")
    print("   This improves accuracy by showing only relevant examples.")


if __name__ == "__main__":
    asyncio.run(test_dynamic_few_shot())
