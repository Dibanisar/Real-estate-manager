# 📍 Few-Shot Prompting Location in Intent Recognizer

## Exact Code Location

**File:** `src/agents/intent_recognizer.py`

**Lines:** 245-277

## The Flow

### Step 1: User Message Arrives
```python
# Line 88-90 in classify_intent()
system_prompt = self._get_system_prompt()  # ← FEW-SHOT PROMPT GENERATED HERE
user_prompt = f"{context}\n\nUser message: {message}\n\nClassify the intent."
```

### Step 2: Few-Shot Prompt is Built
```python
# Lines 245-277
def _get_system_prompt(self) -> str:
    """Get system prompt for intent classification with few-shot examples from CSV."""
    
    # 1. Start with base instructions
    prompt = """You are an intent classifier for a real estate chatbot.

Classify into: LEASE_QUESTION, PERSONAL_DATA, COMPLAINT, MAINTENANCE_REQUEST, or CLARIFICATION_NEEDED

Format:
INTENT: <type>
CONFIDENCE: <0.0-1.0>
ENTITIES: <key=value pairs>

Examples:
"""
    
    # 2. ADD FEW-SHOT EXAMPLES FROM CSV ← THIS IS THE FEW-SHOT PART!
    for intent, examples in self.intent_config.items():  # ← Loaded from CSV
        for example in examples[:2]:  # Only 2 examples per intent
            prompt += f'"{example["utterance"]}" → {intent.upper()}\n'
    
    # 3. Add clarification example
    prompt += '"Hello" → CLARIFICATION_NEEDED\n\n'
    
    # 4. Add entity extraction hints
    prompt += "Extract entities:\n"
    for intent, entities in self.entity_schema.items():
        entity_names = [e['name'] for e in entities if e['required']]
        if entity_names:
            prompt += f"{intent}: {', '.join(entity_names)}\n"
    
    prompt += "\nClassify:\n"
    
    return prompt
```

### Step 3: Prompt Sent to LLM
```python
# Lines 92-95
response = await self.llm.ainvoke([
    SystemMessage(content=system_prompt),  # ← FEW-SHOT PROMPT SENT HERE
    HumanMessage(content=user_prompt)
])
```

## What Gets Sent to the LLM

When you ask "What's the pet policy?", the LLM receives:

### System Message (Few-Shot Prompt):
```
You are an intent classifier for a real estate chatbot.

Classify into: LEASE_QUESTION, PERSONAL_DATA, COMPLAINT, MAINTENANCE_REQUEST, or CLARIFICATION_NEEDED

Format:
INTENT: <type>
CONFIDENCE: <0.0-1.0>
ENTITIES: <key=value pairs>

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

Extract entities:
complaint: category, description, urgency
maintenance_request: issue_type, location, description, urgency

Classify:
```

### User Message:
```
User message: What's the pet policy?

Classify the intent.
```

## Where Examples Come From

### CSV File: `config/intent_config.csv`
```csv
intent,utterance,confidence_weight
lease_question,What's the pet policy?,1.0
lease_question,Can I have pets?,1.0
personal_data,When does my lease end?,1.0
personal_data,What's my lease end date?,1.0
complaint,I want to file a complaint,1.0
complaint,I have a complaint about my neighbor,1.0
maintenance_request,My sink is leaking,1.0
maintenance_request,The AC isn't working,1.0
```

### Loaded in __init__:
```python
# Lines 42-44
self.intent_config = self._load_intent_config()  # ← Loads CSV
self.entity_schema = self._load_entity_schema()
logger.info(f"Loaded {len(self.intent_config)} intent examples from config")
```

### _load_intent_config method:
```python
# Lines 47-63
def _load_intent_config(self) -> Dict[str, List[Dict]]:
    """Load intent configuration from CSV file."""
    config_path = Path("config/intent_config.csv")
    intent_config = {}
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                intent = row['intent']
                if intent not in intent_config:
                    intent_config[intent] = []
                intent_config[intent].append({
                    'utterance': row['utterance'],
                    'confidence_weight': float(row.get('confidence_weight', 1.0))
                })
        return intent_config
    except Exception as e:
        logger.error(f"Error loading intent config: {e}")
        return {}
```

## Visual Flow Diagram

```
User: "What's the pet policy?"
         ↓
classify_intent() called
         ↓
_get_system_prompt() called  ← FEW-SHOT PROMPT BUILT HERE
         ↓
    ┌─────────────────────────────────────┐
    │ 1. Load examples from CSV           │
    │    self.intent_config               │
    │                                     │
    │ 2. Loop through intents:            │
    │    - lease_question (2 examples)    │
    │    - personal_data (2 examples)     │
    │    - complaint (2 examples)         │
    │    - maintenance_request (2 ex)     │
    │                                     │
    │ 3. Format as:                       │
    │    "utterance" → INTENT             │
    │                                     │
    │ 4. Add entity hints                 │
    └─────────────────────────────────────┘
         ↓
System prompt with 8 examples ready
         ↓
llm.ainvoke([
    SystemMessage(few-shot prompt),  ← SENT TO LLM
    HumanMessage(user query)
])
         ↓
LLM sees examples and classifies
         ↓
Response: INTENT: LEASE_QUESTION
```

## Key Lines of Code

### Line 88: Prompt Generation
```python
system_prompt = self._get_system_prompt()
```

### Lines 260-262: Few-Shot Loop
```python
for intent, examples in self.intent_config.items():
    for example in examples[:2]:
        prompt += f'"{example["utterance"]}" → {intent.upper()}\n'
```

### Lines 92-95: Sending to LLM
```python
response = await self.llm.ainvoke([
    SystemMessage(content=system_prompt),
    HumanMessage(content=user_prompt)
])
```

## How to Verify

### 1. Print the Prompt
```python
agent = IntentRecognizerAgent()
prompt = agent._get_system_prompt()
print(prompt)
```

### 2. Run Test
```bash
python test_few_shot_prompt.py
```

### 3. Check Langfuse
The prompt is traced in Langfuse under `classify_intent` → input

## Summary

**Few-shot prompting happens in 3 places:**

1. **Line 42-44** - CSV examples loaded into `self.intent_config`
2. **Lines 260-262** - Examples formatted into prompt string
3. **Lines 92-95** - Prompt sent to LLM as SystemMessage

The examples come from `config/intent_config.csv` and are dynamically loaded, making this a **CSV-driven few-shot prompting system**.
