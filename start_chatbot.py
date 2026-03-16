"""Start the Real Estate Chatbot with ChromaDB support."""

import os
import sys

print("=" * 70)
print("🏠 Real Estate Management Chatbot")
print("=" * 70)
print()

# Check Python version
if sys.version_info < (3, 10):
    print("❌ Python 3.10+ required")
    print(f"   Current version: {sys.version}")
    sys.exit(1)

print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")

# Check virtual environment
if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
    print("⚠️  Virtual environment not activated")
    print("   Run: venv_manager\\Scripts\\activate")
else:
    print("✅ Virtual environment active")

# Check .env file
if not os.path.exists(".env"):
    print("❌ .env file not found")
    print("   Run: python setup_api_key.py")
    sys.exit(1)

print("✅ .env file found")

# Check OpenAI API key
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY", "")
if not api_key or api_key.startswith("your_"):
    print("❌ OpenAI API key not configured")
    print("   Run: python setup_api_key.py")
    sys.exit(1)

print("✅ OpenAI API key configured")

# Check ChromaDB
if os.path.exists("./chroma_db"):
    print("✅ ChromaDB database found")
else:
    print("⚠️  ChromaDB not initialized")
    print("   Run: python scripts/load_lease_chromadb.py \"data/Africrest Lease And House Rules.pdf\"")
    print("   (Lease Q&A will be disabled)")

print()
print("=" * 70)
print("Starting Gradio interface...")
print("=" * 70)
print()

# Import and run the app
from src.app import app

if __name__ == "__main__":
    app.launch(
        server_name="127.0.0.1",
        server_port=7861,
        inbrowser=True,
        show_error=True
    )
