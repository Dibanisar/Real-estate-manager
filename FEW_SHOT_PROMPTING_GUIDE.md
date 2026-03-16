# 🎯 Few-Shot Prompting in MARK

## What is Few-Shot Prompting?

Few-shot prompting is a technique where you provide the LLM with a few examples of the task before asking it to perform the task. This helps the LLM understand the expected format and behavior.

## Where We Use Few-Shot Prompting

### 1. Intent Recognizer (`src/agents/intent_recognizer.py`)

**Purpose:** Classify user messages into intents

**Examples Source:** Loaded from `config/intent_config.csv`

**Prompt Structure:**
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

**Key Features:**
- ✅ Loads examples from CSV (2 per intent)
- ✅ Shows expected format
- ✅ Includes entity extraction hints
- ✅ Updatable without code changes

**Code Location:**
```python
def _get_system_prompt(self) -> str:
    """Get system prompt with few-shot examples from CSV."""
    # Loads from self.intent_config (CSV data)
    for intent, examples in self.intent_config.items():
        for example in examples[:2]:
            prompt += f'"{example["utterance"]}" → {intent.upper()}\n'
```

---

### 2. Domain Classifier (`src/agents/domain_classifier.py`)

**Purpose:** Determine if query is real estate related or off-topic

**Examples:** Hardcoded in prompt

**Prompt Structure:**
```
You are a domain classifier for MARK, a real estate management assistant.

Your task: Determine if the user's message is related to real estate management or off-topic.

Respond with ONLY:
- REAL_ESTATE
- OFF_TOPIC

Examples:

User: "Hi, how are you?"
DOMAIN: OFF_TOPIC

User: "What's the weather like?"
DOMAIN: OFF_TOPIC

User: "Tell me a joke"
DOMAIN: OFF_TOPIC

User: "What's the pet policy?"
DOMAIN: REAL_ESTATE

User: "When does my lease end?"
DOMAIN: REAL_ESTATE

User: "I want to file a complaint"
DOMAIN: REAL_ESTATE

User: "My sink is leaking"
DOMAIN: REAL_ESTATE

Now classify:
```

**Key Features:**
- ✅ Clear binary classification
- ✅ Shows both positive and negative examples
- ✅ Simple format

---

### 3. Conversational Agent (`src/agents/conversational_agent.py`)

**Purpose:** Handle off-topic queries with friendly redirects

**Examples:** Hardcoded in prompt

**Prompt Structure:**
```
You are MARK, a friendly real estate management assistant.

Your response should:
1. Acknowledge their message warmly
2. Keep it brief and natural
3. Gentle redirect to your real estate functions

Examples:

User: "How are you?"
MARK: "I'm doing great, thanks for asking! 😊 I'm here to help with your real estate needs. Got any questions about your lease, payments, or maintenance?"

User: "What's the weather like?"
MARK: "I wish I could check the weather for you! ☀️ But I'm focused on real estate stuff. Need help with anything related to your lease or property?"

User: "Tell me a joke"
MARK: "Haha, I'm not the best comedian! 😅 But I'm pretty good at answering lease questions and handling maintenance requests. What can I help you with?"

Now respond to:
```

**Key Features:**
- ✅ Shows conversational tone
- ✅ Demonstrates redirect technique
- ✅ Includes emojis for friendliness

---

### 4. Complaint Agent (`src/agents/complaint_agent.py`)

**Purpose:** Extract complaint details from user messages

**Examples:** Hardcoded in prompt

**Prompt Structure:**
```
Extract complaint information from the user's message.

Format:
CATEGORY: <category or NONE>
DESCRIPTION: <description or NONE>
URGENCY: <urgency or NONE>

Examples:

User: "My neighbor plays loud music every night after 11pm"
CATEGORY: noise
DESCRIPTION: neighbor plays loud music every night after 11pm
URGENCY: high

User: "There's a billing error on my account"
CATEGORY: billing
DESCRIPTION: billing error on account
URGENCY: medium

User: "The hallway lights have been broken for weeks"
CATEGORY: maintenance
DESCRIPTION: hallway lights broken for weeks
URGENCY: medium

Now extract from:
```

**Key Features:**
- ✅ Shows extraction format
- ✅ Demonstrates categorization
- ✅ Shows urgency assessment

---

### 5. Maintenance Agent (`src/agents/maintenance_agent.py`)

**Purpose:** Extract maintenance request details

**Examples:** Hardcoded in prompt

**Prompt Structure:**
```
Extract maintenance information from the user's message.

Format:
ISSUE_TYPE: <type or NONE>
LOCATION: <location or NONE>
DESCRIPTION: <description or NONE>
URGENCY: <urgency or NONE>

Examples:

User: "The kitchen sink is leaking badly"
ISSUE_TYPE: plumbing
LOCATION: kitchen
DESCRIPTION: sink is leaking badly
URGENCY: high

User: "AC not working in bedroom"
ISSUE_TYPE: hvac
LOCATION: bedroom
DESCRIPTION: AC not working
URGENCY: high

User: "Light switch in bathroom doesn't work"
ISSUE_TYPE: electrical
LOCATION: bathroom
DESCRIPTION: light switch doesn't work
URGENCY: medium

Now extract from:
```

**Key Features:**
- ✅ Shows extraction format
- ✅ Demonstrates issue type classification
- ✅ Shows location and urgency extraction

---

## Why Few-Shot Prompting?

### Benefits

1. **Better Accuracy** - LLM understands expected format
2. **Consistent Output** - Examples show desired structure
3. **Faster Learning** - No fine-tuning needed
4. **Easy Updates** - Change examples, not model
5. **Clear Expectations** - Shows what "good" looks like

### Best Practices

1. **Use 2-5 examples** - More isn't always better
2. **Show edge cases** - Include tricky examples
3. **Consistent format** - Keep structure uniform
4. **Clear labels** - Make categories obvious
5. **Diverse examples** - Cover different phrasings

## CSV-Driven Few-Shot (Intent Recognizer)

The intent recognizer is special because it loads examples from CSV:

### Advantages

✅ **Updatable** - Change examples without code changes
✅ **Langfuse Integration** - Export real usage patterns
✅ **Version Control** - Track example changes
✅ **Non-Technical Updates** - Anyone can edit CSV
✅ **Continuous Improvement** - Add examples from production

### How to Update

1. **From Langfuse:**
   ```bash
   python scripts/update_intent_config_from_langfuse.py
   ```

2. **Manually:**
   Edit `config/intent_config.csv`:
   ```csv
   intent,utterance,confidence_weight
   lease_question,Can I sublet my apartment?,1.0
   ```

3. **Reload:**
   ```python
   agent.reload_config()  # Or restart app
   ```

## Testing Few-Shot Prompts

### View Generated Prompt

```bash
python test_few_shot_prompt.py
```

This shows the actual prompt sent to the LLM with all examples.

### Test Classification

```bash
python test_csv_intent_recognizer.py
```

This tests if the few-shot examples lead to correct classifications.

## Comparison: Hardcoded vs CSV-Driven

### Hardcoded Examples (Most Agents)

**Pros:**
- Simple to implement
- No file I/O overhead
- Examples in code (easy to review)

**Cons:**
- Requires code changes to update
- No continuous improvement loop
- Harder for non-developers to modify

**Used in:**
- Domain Classifier
- Conversational Agent
- Complaint Agent
- Maintenance Agent
- Reviewer Node
- Corrector Node

### CSV-Driven Examples (Intent Recognizer)

**Pros:**
- Update without code changes
- Continuous improvement from Langfuse
- Non-technical users can update
- Version controlled separately

**Cons:**
- More complex implementation
- File I/O overhead
- Need to ensure CSV exists

**Used in:**
- Intent Recognizer

## Example Prompt Flow

### User Query: "What's the pet policy?"

1. **Domain Classifier** (few-shot)
   ```
   Examples show: "What's the pet policy?" → REAL_ESTATE
   Result: REAL_ESTATE
   ```

2. **Intent Recognizer** (few-shot from CSV)
   ```
   Examples show: "What's the pet policy?" → LEASE_QUESTION
   Result: LEASE_QUESTION
   ```

3. **Lease Agent** (RAG, not few-shot)
   ```
   Retrieves relevant lease sections
   Synthesizes answer
   ```

4. **Reviewer Node** (few-shot)
   ```
   Examples show how to review responses
   Result: PASS
   ```

## Summary

Few-shot prompting is used in **6 agents**:

1. ✅ **Intent Recognizer** - CSV-driven, 8 examples
2. ✅ **Domain Classifier** - Hardcoded, 7 examples
3. ✅ **Conversational Agent** - Hardcoded, 3 examples
4. ✅ **Complaint Agent** - Hardcoded, 3 examples
5. ✅ **Maintenance Agent** - Hardcoded, 3 examples
6. ✅ **Reviewer/Corrector** - Implicit examples in instructions

The intent recognizer is unique because it loads examples from CSV, enabling continuous improvement from Langfuse insights.

---

**Test it yourself:**
```bash
python test_few_shot_prompt.py
```
