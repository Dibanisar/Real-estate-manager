# ✅ Few-Shot Prompting in Intent Recognizer - Summary

## Quick Answer

**Yes, the intent recognizer DOES use few-shot prompting!**

## Where Exactly?

**File:** `src/agents/intent_recognizer.py`

**Method:** `_get_system_prompt()` (lines 245-277)

**Code:**
```python
def _get_system_prompt(self) -> str:
    """Get system prompt for intent classification with few-shot examples from CSV."""
    prompt = """You are an intent classifier for a real estate chatbot.

Classify into: LEASE_QUESTION, PERSONAL_DATA, COMPLAINT, MAINTENANCE_REQUEST, or CLARIFICATION_NEEDED

Format:
INTENT: <type>
CONFIDENCE: <0.0-1.0>
ENTITIES: <key=value pairs>

Examples:
"""
    
    # ← FEW-SHOT PROMPTING HAPPENS HERE!
    for intent, examples in self.intent_config.items():  # Loaded from CSV
        for example in examples[:2]:  # 2 examples per intent
            prompt += f'"{example["utterance"]}" → {intent.upper()}\n'
    
    # Add clarification example
    prompt += '"Hello" → CLARIFICATION_NEEDED\n\n'
    
    # Add entity hints
    prompt += "Extract entities:\n"
    for intent, entities in self.entity_schema.items():
        entity_names = [e['name'] for e in entities if e['required']]
        if entity_names:
            prompt += f"{intent}: {', '.join(entity_names)}\n"
    
    prompt += "\nClassify:\n"
    
    return prompt
```

## The Examples

Run this to see them:
```bash
python show_few_shot_examples.py
```

Output:
```
Examples:
"What's the pet policy?" → LEASE_QUESTION
"Can I have pets?" → LEASE_QUESTION
"When does my lease end?" → PERSONAL_DATA
"What's my lease end date?" → PERSONAL_DATA
"I want to file a complaint" → COMPLAINT
"I have a complaint about my neighbor" → COMPLAINT
"My sink is leaking" → MAINTENANCE_REQUEST
"The AC isn't working" → MAINTENANCE_REQUEST
"Hello" → CLARIFICATION_NEEDED
```

## How It Works

1. **CSV File** (`config/intent_config.csv`) contains utterance examples
2. **__init__** loads CSV into `self.intent_config`
3. **_get_system_prompt()** loops through examples and formats them
4. **classify_intent()** sends prompt to LLM with examples
5. **LLM** sees examples and classifies user message

## Why You Might Have Missed It

The few-shot examples are **dynamically generated** from CSV, not hardcoded in the prompt string. This makes it less obvious than other agents where examples are hardcoded.

## Proof

### Test 1: View the Prompt
```bash
python test_few_shot_prompt.py
```

### Test 2: Show Examples Only
```bash
python show_few_shot_examples.py
```

### Test 3: Check CSV Source
```bash
type config\intent_config.csv
```

## Comparison with Other Agents

### Intent Recognizer (CSV-Driven)
```python
# Examples loaded from CSV
for intent, examples in self.intent_config.items():
    for example in examples[:2]:
        prompt += f'"{example["utterance"]}" → {intent.upper()}\n'
```

### Domain Classifier (Hardcoded)
```python
# Examples hardcoded in string
prompt = """
Examples:

User: "Hi, how are you?"
DOMAIN: OFF_TOPIC

User: "What's the pet policy?"
DOMAIN: REAL_ESTATE
"""
```

## Key Difference

**Intent Recognizer** = CSV-driven few-shot (updatable)
**Other Agents** = Hardcoded few-shot (fixed)

## Files to Check

1. `src/agents/intent_recognizer.py` - Lines 245-277 (prompt generation)
2. `config/intent_config.csv` - Source of examples
3. `test_few_shot_prompt.py` - Test to verify
4. `show_few_shot_examples.py` - Show examples only

---

**Bottom Line:** The intent recognizer uses few-shot prompting with 8 examples (2 per intent) loaded from CSV, making it updatable without code changes!
