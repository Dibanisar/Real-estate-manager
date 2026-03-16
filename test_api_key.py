"""Test OpenAI API key."""

import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment
load_dotenv()

print("=" * 60)
print("Testing OpenAI API Key")
print("=" * 60)
print()

# Check if key exists
api_key = os.getenv("OPENAI_API_KEY", "").strip()
print(f"1. Checking .env file...")
print(f"   Raw key length: {len(api_key)}")
print(f"   First 10 chars: {api_key[:10] if api_key else 'EMPTY'}")

if not api_key:
    print("   ❌ OPENAI_API_KEY not found in .env")
    print("   Run: python setup_api_key.py")
    exit(1)
elif api_key.startswith("your_") or len(api_key) < 20:
    print("   ❌ OPENAI_API_KEY is still the placeholder or invalid")
    print(f"   Current value: {api_key[:50]}...")
    print("   Run: python setup_api_key.py")
    exit(1)
else:
    print(f"   ✅ API key found: {api_key[:20]}...{api_key[-4:]}")
    print()

# Test API connection
print("2. Testing API connection...")
try:
    client = OpenAI(api_key=api_key)
    
    # Make a simple test call
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": "Say 'API key works!'"}
        ],
        max_tokens=10
    )
    
    result = response.choices[0].message.content
    print(f"   ✅ API Response: {result}")
    print()
    print("=" * 60)
    print("✅ SUCCESS! Your OpenAI API key is working correctly.")
    print("=" * 60)
    
except Exception as e:
    print(f"   ❌ API Error: {e}")
    print()
    print("=" * 60)
    print("❌ FAILED! There's an issue with your API key.")
    print()
    print("Possible issues:")
    print("1. Invalid API key")
    print("2. No credits/quota remaining")
    print("3. Network connection issue")
    print()
    print("Solutions:")
    print("- Get a new key from: https://platform.openai.com/api-keys")
    print("- Check your usage: https://platform.openai.com/usage")
    print("- Run: python setup_api_key.py")
    print("=" * 60)
    exit(1)
