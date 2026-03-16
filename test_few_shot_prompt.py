"""Test to verify few-shot prompting is working in intent recognizer."""

from dotenv import load_dotenv
load_dotenv()

from src.agents.intent_recognizer import IntentRecognizerAgent


def test_few_shot_prompt():
    """Test that the system prompt includes few-shot examples from CSV."""
    print("=" * 60)
    print("Testing Few-Shot Prompting in Intent Recognizer")
    print("=" * 60)
    
    # Initialize agent
    agent = IntentRecognizerAgent()
    
    # Get the system prompt
    prompt = agent._get_system_prompt()
    
    print("\n📋 Generated System Prompt:\n")
    print(prompt)
    print("\n" + "=" * 60)
    
    # Verify it contains examples
    checks = {
        "Has 'Examples:' section": "Examples:" in prompt,
        "Has lease_question examples": "LEASE_QUESTION" in prompt,
        "Has personal_data examples": "PERSONAL_DATA" in prompt,
        "Has complaint examples": "COMPLAINT" in prompt,
        "Has maintenance examples": "MAINTENANCE_REQUEST" in prompt,
        "Has clarification example": "CLARIFICATION_NEEDED" in prompt,
        "Has entity extraction hints": "Extract entities:" in prompt,
        "Has CSV utterances": "What's the pet policy?" in prompt or "pet policy" in prompt.lower(),
    }
    
    print("\n✅ Verification Results:\n")
    for check, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check}")
    
    all_passed = all(checks.values())
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ Few-shot prompting is working correctly!")
    else:
        print("❌ Some checks failed - few-shot prompting may not be working")
    print("=" * 60)
    
    return all_passed


if __name__ == "__main__":
    test_few_shot_prompt()
