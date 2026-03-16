"""
Script to update intent_config.csv from Langfuse trace data.

This script helps you continuously improve the intent recognizer by:
1. Analyzing Langfuse traces to find new utterance patterns
2. Identifying misclassified intents
3. Updating the CSV configuration files

Usage:
    python scripts/update_intent_config_from_langfuse.py
"""

import csv
import os
from pathlib import Path
from datetime import datetime, timedelta
from langfuse import Langfuse


def load_current_config():
    """Load current intent configuration."""
    config_path = Path("config/intent_config.csv")
    current_utterances = set()
    
    with open(config_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            current_utterances.add(row['utterance'].lower())
    
    return current_utterances


def fetch_langfuse_traces(days_back=7):
    """
    Fetch recent traces from Langfuse.
    
    Args:
        days_back: Number of days to look back
        
    Returns:
        List of traces with intent classification data
    """
    # Initialize Langfuse client
    langfuse = Langfuse(
        public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
        secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
        host=os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")
    )
    
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    print(f"Fetching traces from {start_date.date()} to {end_date.date()}...")
    
    # Fetch traces (you'll need to adjust this based on Langfuse API)
    # This is a placeholder - actual implementation depends on Langfuse SDK
    traces = []
    
    try:
        # Get traces with intent classification
        # Note: You may need to use Langfuse dashboard to export data manually
        # or use their API to fetch specific observations
        
        print("⚠️  Manual export required:")
        print("1. Go to Langfuse dashboard: https://cloud.langfuse.com")
        print("2. Filter traces by name: 'classify_intent'")
        print(f"3. Set date range: {start_date.date()} to {end_date.date()}")
        print("4. Export traces to CSV")
        print("5. Save as 'langfuse_export.csv' in project root")
        print("\nThen run this script again to process the export.")
        
    except Exception as e:
        print(f"Error fetching traces: {e}")
    
    return traces


def process_langfuse_export(export_path="langfuse_export.csv"):
    """
    Process manually exported Langfuse CSV file.
    
    Args:
        export_path: Path to exported CSV file
    """
    if not Path(export_path).exists():
        print(f"❌ Export file not found: {export_path}")
        print("\nPlease export traces from Langfuse dashboard first.")
        return
    
    print(f"Processing export file: {export_path}")
    
    # Load current config
    current_utterances = load_current_config()
    
    # Parse export and find new patterns
    new_utterances = []
    
    with open(export_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Extract user message and classified intent
            # Adjust column names based on actual Langfuse export format
            user_message = row.get('input', '').strip()
            intent = row.get('output', '').strip().lower()
            confidence = float(row.get('confidence', 0.0))
            
            # Skip if already in config
            if user_message.lower() in current_utterances:
                continue
            
            # Only add high-confidence classifications
            if confidence >= 0.85 and user_message:
                new_utterances.append({
                    'intent': intent,
                    'utterance': user_message,
                    'confidence_weight': min(1.0, confidence)
                })
    
    if new_utterances:
        print(f"\n✅ Found {len(new_utterances)} new utterances to add")
        
        # Append to config file
        config_path = Path("config/intent_config.csv")
        with open(config_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['intent', 'utterance', 'confidence_weight'])
            for utterance in new_utterances:
                writer.writerow(utterance)
                print(f"  + {utterance['intent']}: {utterance['utterance']}")
        
        print(f"\n✅ Updated {config_path}")
        print("\n💡 Tip: Restart your chatbot to reload the configuration")
    else:
        print("\n✅ No new utterances found")


def interactive_add_utterance():
    """Interactively add new utterances to config."""
    print("\n=== Add New Utterance ===")
    print("Available intents: lease_question, personal_data, complaint, maintenance_request")
    
    intent = input("\nIntent: ").strip().lower()
    utterance = input("Utterance: ").strip()
    confidence = input("Confidence weight (0.0-1.0, default 1.0): ").strip() or "1.0"
    
    try:
        confidence = float(confidence)
        if not (0.0 <= confidence <= 1.0):
            raise ValueError("Confidence must be between 0.0 and 1.0")
    except ValueError as e:
        print(f"❌ Invalid confidence: {e}")
        return
    
    # Append to config
    config_path = Path("config/intent_config.csv")
    with open(config_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['intent', 'utterance', 'confidence_weight'])
        writer.writerow({
            'intent': intent,
            'utterance': utterance,
            'confidence_weight': confidence
        })
    
    print(f"\n✅ Added to {config_path}")


def main():
    """Main entry point."""
    print("=" * 60)
    print("Intent Config Updater - Langfuse Integration")
    print("=" * 60)
    
    print("\nOptions:")
    print("1. Process Langfuse export file")
    print("2. Add utterance manually")
    print("3. Fetch traces from Langfuse (requires manual export)")
    
    choice = input("\nSelect option (1-3): ").strip()
    
    if choice == "1":
        export_path = input("Export file path (default: langfuse_export.csv): ").strip()
        if not export_path:
            export_path = "langfuse_export.csv"
        process_langfuse_export(export_path)
    
    elif choice == "2":
        interactive_add_utterance()
    
    elif choice == "3":
        days = input("Days to look back (default: 7): ").strip()
        days = int(days) if days else 7
        fetch_langfuse_traces(days)
    
    else:
        print("Invalid option")


if __name__ == "__main__":
    main()
