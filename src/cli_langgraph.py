"""CLI interface using LangGraph orchestrator."""

import asyncio
import os
from datetime import datetime

from dotenv import load_dotenv

from src.orchestrator import ChatbotOrchestrator
from src.database.weaviate_client import WeaviateLeaseDB
from config.logging_config import setup_logging

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logging()


async def main():
    """Main CLI loop with LangGraph orchestrator."""
    print("=" * 60)
    print("Real Estate Management Chatbot - LangGraph Version")
    print("=" * 60)
    print()
    
    # Get tenant ID
    tenant_id = input("Enter your tenant ID (e.g., T001): ").strip()
    if not tenant_id:
        tenant_id = "T001"
    
    session_id = f"session_{datetime.now().timestamp()}"
    
    print(f"\nWelcome, Tenant {tenant_id}!")
    print("Type 'quit' or 'exit' to end the conversation.")
    
    # Check if Weaviate is available
    weaviate_url = os.getenv("WEAVIATE_URL", "http://localhost:8080")
    weaviate_client = None
    
    try:
        print(f"\nConnecting to Weaviate at {weaviate_url}...")
        weaviate_client = WeaviateLeaseDB(url=weaviate_url)
        print("✓ Weaviate connected - Lease Q&A available")
    except Exception as e:
        print(f"✗ Weaviate not available: {e}")
        print("  Lease Q&A will be disabled")
        print("  To enable, run: python scripts/load_lease_data.py")
    
    print("=" * 60)
    print()
    
    # Initialize orchestrator
    orchestrator = ChatbotOrchestrator(weaviate_client=weaviate_client)
    
    # Chat loop
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["quit", "exit", "bye"]:
                print("\nThank you for using the Real Estate Management Chatbot!")
                break
            
            # Process message through orchestrator
            response = await orchestrator.process_message(
                user_input,
                tenant_id,
                session_id
            )
            
            print(f"\nBot: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")
            logger.error(f"Error in chat loop: {e}", exc_info=True)
    
    # Cleanup
    if weaviate_client:
        weaviate_client.close()


if __name__ == "__main__":
    asyncio.run(main())
