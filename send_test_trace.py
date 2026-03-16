"""Send a simple test trace to verify Langfuse is working."""

import os
import time
from dotenv import load_dotenv
from langfuse import Langfuse, observe

load_dotenv()

# Initialize client
client = Langfuse(
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    host=os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")
)

print("Sending test trace to Langfuse...")
print()

# Test 1: Using decorator
@observe()
def test_function(message: str) -> str:
    """Test function with observe decorator."""
    return f"Processed: {message}"

# Call the function
result = test_function("Hello from MARK!")
print(f"Function result: {result}")
print()

# Test 2: Manual trace creation
print("Creating manual trace...")
with client.start_as_current_span(
    name="manual_test_trace",
    metadata={"source": "manual_test", "timestamp": time.time()}
) as span:
    with client.start_as_current_observation(
        as_type="generation",
        name="test_generation",
        model="test-model",
        input="Test input",
        metadata={"test": True}
    ):
        client.update_current_generation(output="Test output")
        print("Manual trace created")

print()

# Flush
print("Flushing traces...")
client.flush()
print("Done!")
print()

print("=" * 70)
print("Check your Langfuse dashboard:")
print(f"  {os.getenv('LANGFUSE_BASE_URL', 'https://cloud.langfuse.com')}")
print()
print("You should see 2 traces:")
print("  1. test_function (from decorator)")
print("  2. manual_test_trace (manual creation)")
print()
print("Wait 10-30 seconds and refresh if you don't see them immediately.")
print("=" * 70)
