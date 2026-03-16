"""Quick test to verify OpenAI API key works."""

import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment
load_dotenv()

def test_api_key():
    """Test OpenAI API key."""
    print("=" * 60)
    print("Testing OpenAI API Key")
    print("=" * 60)
    print()
    
    api_key = os.getenv("OPENAI_API_KEY", "")
    
    if not api_key:
        print("❌ No API key found in .env file")
        return False
    
    if api_key.startswith("your_"):
        print("❌ API key is still the placeholder")
        return False
    
    print(f"✅ API key found: {api_key[:20]}...")
    print()
    print("Testing connection to OpenAI...")
    
    try:
        client = OpenAI(api_key=api_key)
        
        # Make a simple test call
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": "Say 'API key works!' if you can read this."}
            ],
            max_tokens=20
        )
        
        result = response.choices[0].message.content
        print(f"✅ OpenAI Response: {result}")
        print()
        print("=" * 60)
        print("✅ SUCCESS! Your API key is working correctly!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        print("=" * 60)
        print("❌ FAILED! Check your API key")
        print("=" * 60)
        return False


if __name__ == "__main__":
    test_api_key()
