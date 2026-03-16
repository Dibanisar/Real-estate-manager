"""Test Langfuse connection and trace sending."""

import os
from dotenv import load_dotenv

load_dotenv()

from langfuse import Langfuse

def test_connection():
    print("=" * 70)
    print("TESTING LANGFUSE CONNECTION")
    print("=" * 70)
    print()
    
    # Get credentials
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY", "")
    base_url = os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")
    
    print(f"Public Key: {public_key[:20]}...")
    print(f"Secret Key: {secret_key[:20]}...")
    print(f"Base URL: {base_url}")
    print()
    
    if not public_key or not secret_key:
        print("❌ Credentials not found in .env")
        return
    
    try:
        # Initialize client
        print("Initializing Langfuse client...")
        client = Langfuse(
            public_key=public_key,
            secret_key=secret_key,
            host=base_url
        )
        print("✅ Client initialized")
        print()
        
        # Test auth
        print("Testing authentication...")
        auth_result = client.auth_check()
        print(f"✅ Authentication successful: {auth_result}")
        print()
        
        # Create a simple trace using context manager
        print("Creating test trace...")
        with client.start_as_current_span(
            name="test_connection_trace",
            metadata={"test": "connection", "source": "test_script"}
        ) as span:
            print(f"✅ Span created")
            
            # Create a generation using the new API
            with client.start_as_current_observation(
                as_type="generation",
                name="test_generation",
                model="gpt-4o-mini",
                input="Hello, world!",
                metadata={"type": "test"}
            ) as gen:
                print(f"✅ Generation created")
                # Update with output
                client.update_current_generation(output="Hi there!")
        
        print()
        
        # Flush to send immediately
        print("Flushing traces to Langfuse...")
        client.flush()
        print("✅ Traces flushed")
        print()
        
        # Get trace URL
        trace_id = client.get_current_trace_id()
        if trace_id:
            trace_url = client.get_trace_url(trace_id)
            print(f"Trace URL: {trace_url}")
            print()
        
        print("=" * 70)
        print("SUCCESS!")
        print("=" * 70)
        print()
        print("Check your Langfuse dashboard:")
        print(f"  {base_url}")
        print()
        print("You should see:")
        print("  - Trace: test_connection_trace")
        print("  - Generation: test_generation")
        print()
        print("If you don't see it:")
        print("  1. Wait 10-30 seconds (traces are processed async)")
        print("  2. Refresh the dashboard")
        print("  3. Check the 'Traces' tab")
        print("  4. Verify you're in the correct project")
        print()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        print("Possible issues:")
        print("  1. Invalid API keys")
        print("  2. Wrong base URL")
        print("  3. Network connectivity")
        print("  4. Project not found")
        print()
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_connection()
