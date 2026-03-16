"""Test MARK's greeting message."""

from src.app import get_greeting_message, load_chatbot_with_greeting

def test_greeting():
    print("=" * 70)
    print("Testing MARK's Greeting")
    print("=" * 70)
    print()
    
    # Test greeting message
    greeting = get_greeting_message()
    print("MARK's Greeting:")
    print("-" * 70)
    print(greeting)
    print("-" * 70)
    print()
    
    # Test chatbot initialization
    initial_history = load_chatbot_with_greeting()
    print("Initial Chat History:")
    print(f"Messages: {len(initial_history)}")
    print(f"First message role: {initial_history[0]['role']}")
    print(f"First message preview: {initial_history[0]['content'][:50]}...")
    print()
    
    # Verify greeting content
    checks = [
        ("MARK mentioned", "MARK" in greeting),
        ("Lease questions mentioned", "lease" in greeting.lower()),
        ("Personal info mentioned", "personal" in greeting.lower() or "info" in greeting.lower()),
        ("Complaints mentioned", "complaint" in greeting.lower()),
        ("Maintenance mentioned", "maintenance" in greeting.lower()),
        ("Friendly tone", "Hi" in greeting or "Hello" in greeting),
    ]
    
    print("Greeting Checklist:")
    print("-" * 70)
    for check_name, passed in checks:
        status = "✅" if passed else "❌"
        print(f"{status} {check_name}")
    
    print()
    print("=" * 70)
    
    if all(passed for _, passed in checks):
        print("✅ MARK's greeting is perfect!")
    else:
        print("⚠️  Some checks failed")
    
    print()
    print("Start the app to see MARK greet you:")
    print("  python src/app.py")

if __name__ == "__main__":
    test_greeting()
