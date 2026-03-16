"""Helper script to set up OpenAI API key."""

import os
from pathlib import Path


def setup_openai_key():
    """Interactive setup for OpenAI API key."""
    print("=" * 60)
    print("OpenAI API Key Setup")
    print("=" * 60)
    print()
    print("You need an OpenAI API key to use this chatbot.")
    print("Get your key from: https://platform.openai.com/api-keys")
    print()
    
    api_key = input("Enter your OpenAI API key: ").strip()
    
    if not api_key:
        print("\nNo API key provided. Exiting.")
        return
    
    if not api_key.startswith("sk-"):
        print("\nWarning: OpenAI API keys usually start with 'sk-'")
        confirm = input("Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            return
    
    # Read current .env file
    env_path = Path(".env")
    if env_path.exists():
        with open(env_path, 'r') as f:
            lines = f.readlines()
    else:
        lines = []
    
    # Update or add API key
    updated = False
    new_lines = []
    for line in lines:
        if line.startswith("OPENAI_API_KEY="):
            new_lines.append(f"OPENAI_API_KEY={api_key}\n")
            updated = True
        else:
            new_lines.append(line)
    
    if not updated:
        new_lines.append(f"OPENAI_API_KEY={api_key}\n")
    
    # Write back to .env
    with open(env_path, 'w') as f:
        f.writelines(new_lines)
    
    print("\n✅ API key saved to .env file!")
    print("\nYou can now run the chatbot:")
    print("  python src/cli.py")
    print("  or")
    print("  python src/cli_langgraph.py")
    print()


if __name__ == "__main__":
    setup_openai_key()
