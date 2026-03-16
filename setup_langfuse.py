"""Setup script for Langfuse tracing configuration."""

import os
from pathlib import Path


def setup_langfuse():
    """Interactive setup for Langfuse tracing."""
    print("=" * 70)
    print("🔍 LANGFUSE TRACING SETUP")
    print("=" * 70)
    print()
    print("Langfuse provides observability and tracing for your AI application.")
    print("You can monitor LLM calls, agent decisions, and performance metrics.")
    print()
    print("To get started:")
    print("1. Go to https://cloud.langfuse.com")
    print("2. Sign up for a free account")
    print("3. Create a new project")
    print("4. Get your API keys from Settings > API Keys")
    print()
    print("=" * 70)
    print()
    
    # Get user input
    public_key = input("Enter your Langfuse Public Key (or press Enter to skip): ").strip()
    
    if not public_key:
        print("\n⚠️  Skipping Langfuse setup. Tracing will be disabled.")
        print("You can configure it later by editing the .env file.")
        return
    
    secret_key = input("Enter your Langfuse Secret Key: ").strip()
    
    if not secret_key:
        print("\n⚠️  Secret key required. Setup cancelled.")
        return
    
    host = input("Enter Langfuse Host (default: https://cloud.langfuse.com): ").strip()
    if not host:
        host = "https://cloud.langfuse.com"
    
    # Update .env file
    env_path = Path(".env")
    
    if not env_path.exists():
        print("\n⚠️  .env file not found. Creating new one...")
        env_content = ""
    else:
        with open(env_path, "r") as f:
            env_content = f.read()
    
    # Update or add Langfuse configuration
    lines = env_content.split("\n")
    updated_lines = []
    langfuse_section_found = False
    
    for line in lines:
        if line.startswith("LANGFUSE_PUBLIC_KEY="):
            updated_lines.append(f"LANGFUSE_PUBLIC_KEY={public_key}")
            langfuse_section_found = True
        elif line.startswith("LANGFUSE_SECRET_KEY="):
            updated_lines.append(f"LANGFUSE_SECRET_KEY={secret_key}")
        elif line.startswith("LANGFUSE_HOST="):
            updated_lines.append(f"LANGFUSE_HOST={host}")
        else:
            updated_lines.append(line)
    
    # If Langfuse section not found, add it
    if not langfuse_section_found:
        updated_lines.extend([
            "",
            "# Langfuse Configuration (Observability & Tracing)",
            f"LANGFUSE_PUBLIC_KEY={public_key}",
            f"LANGFUSE_SECRET_KEY={secret_key}",
            f"LANGFUSE_HOST={host}"
        ])
    
    # Write back to .env
    with open(env_path, "w") as f:
        f.write("\n".join(updated_lines))
    
    print()
    print("=" * 70)
    print("✅ LANGFUSE CONFIGURED SUCCESSFULLY!")
    print("=" * 70)
    print()
    print(f"Dashboard: {host}")
    print()
    print("Next steps:")
    print("1. Start MARK: python start_mark.py")
    print("2. Have some conversations")
    print("3. View traces in your Langfuse dashboard")
    print()
    print("You'll see:")
    print("  - All LLM calls with prompts and responses")
    print("  - Agent decision flows")
    print("  - Performance metrics (latency, tokens)")
    print("  - Session tracking by tenant ID")
    print()


if __name__ == "__main__":
    setup_langfuse()
