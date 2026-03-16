"""Show the few-shot examples in the intent recognizer prompt."""

from dotenv import load_dotenv
load_dotenv()

from src.agents.intent_recognizer import IntentRecognizerAgent

agent = IntentRecognizerAgent()
prompt = agent._get_system_prompt()

print("=" * 60)
print("FEW-SHOT EXAMPLES IN THE PROMPT")
print("=" * 60)

lines = prompt.split('\n')
in_examples = False

for line in lines:
    if 'Examples:' in line:
        in_examples = True
        print("\n" + line)
        continue
    
    if in_examples:
        if '→' in line:
            print(line)
        elif 'Extract entities:' in line:
            break

print("\n" + "=" * 60)
print("These examples are loaded from: config/intent_config.csv")
print("=" * 60)
