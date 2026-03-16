"""Debug Langfuse integration."""

import os
from dotenv import load_dotenv
from langfuse import Langfuse

load_dotenv()

print("=" * 70)
print("LANGFUSE DEBUG INFO")
print("=" * 70)
print()

# Check environment variables
public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "")
secret_key = os.getenv("LANGFUSE_SECRET_KEY", "")
base_url = os.getenv("LANGFUSE_BASE_URL", "")

print("Environment Variables:")
print(f"  LANGFUSE_PUBLIC_KEY: {public_key[:30]}... (length: {len(public_key)})")
print(f"  LANGFUSE_SECRET_KEY: {secret_key[:30]}... (length: {len(secret_key)})")
print(f"  LANGFUSE_BASE_URL: {base_url}")
print()

# Initialize client
print("Initializing client...")
client = Langfuse(
    public_key=public_key,
    secret_key=secret_key,
    host=base_url,
    debug=True  # Enable debug mode
)
print("Client initialized")
print()

# Test authentication
print("Testing authentication...")
try:
    auth_result = client.auth_check()
    print(f"  Auth check result: {auth_result}")
    if auth_result:
        print("  ✓ Authentication successful!")
    else:
        print("  ✗ Authentication failed!")
except Exception as e:
    print(f"  ✗ Auth error: {e}")
print()

# Get trace URL format
print("Trace URL format:")
test_trace_id = "test-123"
try:
    url = client.get_trace_url(test_trace_id)
    print(f"  {url}")
except Exception as e:
    print(f"  Error: {e}")
print()

# Create a test trace
print("Creating test trace...")
try:
    with client.start_as_current_span(
        name="debug_test_trace",
        metadata={"debug": True}
    ) as span:
        print("  Trace created successfully")
        trace_id = client.get_current_trace_id()
        print(f"  Trace ID: {trace_id}")
        if trace_id:
            url = client.get_trace_url(trace_id)
            print(f"  Trace URL: {url}")
except Exception as e:
    print(f"  Error creating trace: {e}")
    import traceback
    traceback.print_exc()
print()

# Flush
print("Flushing...")
try:
    client.flush()
    print("  Flushed successfully")
except Exception as e:
    print(f"  Flush error: {e}")
print()

print("=" * 70)
print("SUMMARY")
print("=" * 70)
print()
print("If authentication succeeded, traces should appear in:")
print(f"  {base_url}")
print()
print("Steps to verify:")
print("  1. Go to your Langfuse dashboard")
print("  2. Click on 'Traces' in the left sidebar")
print("  3. Look for 'debug_test_trace'")
print("  4. If not visible, wait 30 seconds and refresh")
print("  5. Check you're in the correct project (top-left dropdown)")
print()
