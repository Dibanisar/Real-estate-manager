"""Smart startup script for MARK that finds an available port."""

import os
import sys
import socket
from dotenv import load_dotenv

print("=" * 70)
print("🏠 MARK - Real Estate Management Assistant")
print("=" * 70)
print()

# Load environment
load_dotenv()

# Check prerequisites
print("Checking prerequisites...")

# Check Python version
if sys.version_info < (3, 10):
    print("❌ Python 3.10+ required")
    print(f"   Current version: {sys.version}")
    sys.exit(1)
print("✅ Python version OK")

# Check OpenAI API key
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
    print("⚠️  ChromaDB not initialized (Lease Q&A will be disabled)")
    print("   Run: python scripts/load_lease_chromadb.py \"data/Africrest Lease And House Rules.pdf\"")

print()


def find_available_port(start_port=7860, max_attempts=10):
    """Find an available port starting from start_port."""
    for port in range(start_port, start_port + max_attempts):
        try:
            # Try to bind to the port
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            
            if result != 0:
                # Port is available
                return port
        except:
            continue
    
    return None


# Find available port
print("Finding available port...")
port = find_available_port(7860, 20)

if port is None:
    print("❌ Could not find available port")
    print("   Try closing other applications or restart your computer")
    sys.exit(1)

print(f"✅ Using port: {port}")
print()
print("=" * 70)
print(f"🚀 Starting MARK at http://127.0.0.1:{port}")
print("=" * 70)
print()
print("💡 Tips:")
print("   - Enter your Tenant ID (T001-T012)")
print("   - Ask MARK anything about your lease")
print("   - File complaints or request maintenance")
print("   - Press Ctrl+C to stop")
print()
print("=" * 70)
print()

# Import and launch app
try:
    from src.app import app
    
    app.launch(
        server_name="127.0.0.1",
        server_port=port,
        inbrowser=True,
        show_error=True,
        quiet=False
    )
except KeyboardInterrupt:
    print("\n\n👋 MARK shutting down. Goodbye!")
except Exception as e:
    print(f"\n❌ Error starting MARK: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure all dependencies are installed: pip install -r requirements.txt")
    print("2. Check that .env file has valid OpenAI API key")
    print("3. Try: python src/app.py")
    sys.exit(1)
