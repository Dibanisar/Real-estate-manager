# 🎓 What is Few-Shot Prompting?

## Simple Definition

**Few-shot prompting** = Showing the AI a few examples of what you want before asking it to do the task.

Think of it like teaching by example:
- You show the AI: "Here's what good answers look like"
- Then you ask: "Now do the same for this new question"

## Real-World Analogy

Imagine teaching a child to classify animals:

### ❌ Zero-Shot (No Examples)
```
You: "Is a dolphin a fish or mammal?"
Child: "Uh... I don't know what you mean..."
```

### ✅ Few-Shot (With Examples)
```
You: "Let me show you some examples first:
     - Dog → Mammal
     - Cat → Mammal
     - Salmon → Fish
     - Tuna → Fish
     
     Now, is a dolphin a fish or mammal?"
Child: "Oh! Dolphin → Mammal!"
```

The examples help the child understand the pattern!

## Types of Prompting

### 1. Zero-Shot (No Examples)
```
Classify this as positive or negative:
"I love this product!"
```

### 2. One-Shot (1 Example)
```
Classify as positive or negative:

Example:
"This is terrible" → Negative

Now classify:
"I love this product!"
```

### 3. Few-Shot (2-5 Examples)
```
Classify as positive or negative:

Examples:
"This is terrible" → Negative
"I hate it" → Negative
"Amazing product!" → Positive
"Love it!" → Positive

Now classify:
"I love this product!"
```

## In MARK's Intent Recognizer

### Without Few-Shot (Confusing)
```
System: Classify the user's intent.

User: "What's the pet policy?"

AI: "Uh... is this a question? A complaint? Not sure..."
```

### With Few-Shot (Clear)
```
System: Classify the user's intent.

Examples:
"What's the pet policy?" → LEASE_QUESTION
"Can I have pets?" → LEASE_QUESTION
"When does my lease end?" → PERSONAL_DATA
"My sink is leaking" → MAINTENANCE_REQUEST
"I want to file a complaint" → COMPLAINT

Now classify:
User: "What's the pet policy?"

AI: "Oh! This matches the first example → LEASE_QUESTION"
```

## Why It Works

The AI learns from the examples:
1. **Pattern Recognition** - Sees what each category looks like
2. **Format Understanding** - Knows how to structure the answer
3. **Context** - Understands the domain (real estate)
4. **Confidence** - More certain about its classification

## Visual Example from MARK

### What the LLM Sees

```
┌─────────────────────────────────────────────────────┐
│ SYSTEM MESSAGE (Few-Shot Prompt)                   │
├─────────────────────────────────────────────────────┤
│ You are an intent classifier.                      │
│                                                     │
│ Examples:                                           │
│ "What's the pet policy?" → LEASE_QUESTION          │
│ "Can I have pets?" → LEASE_QUESTION                │
│ "When does my lease end?" → PERSONAL_DATA          │
│ "What's my lease end date?" → PERSONAL_DATA        │
│ "I want to file a complaint" → COMPLAINT           │
│ "My sink is leaking" → MAINTENANCE_REQUEST         │
│                                                     │
│ Now classify:                                       │
└─────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────┐
│ USER MESSAGE                                        │
├─────────────────────────────────────────────────────┤
│ "Can I paint my walls?"                            │
└─────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────┐
│ AI RESPONSE                                         │
├─────────────────────────────────────────────────────┤
│ INTENT: LEASE_QUESTION                             │
│ CONFIDENCE: 0.9                                     │
│                                                     │
│ (AI thinks: "This is similar to 'What's the pet    │
│  policy?' - both asking about lease rules")        │
└─────────────────────────────────────────────────────┘
```

## Concrete Example from Code

### The Prompt MARK Sends to OpenAI

```python
# System Message (Few-Shot Examples)
system_prompt = """
You are an intent classifier for a real estate chatbot.

Examples:
"What's the pet policy?" → LEASE_QUESTION
"Can I have pets?" → LEASE_QUESTION
"When does my lease end?" → PERSONAL_DATA
"My sink is leaking" → MAINTENANCE_REQUEST

Classify:
"""

# User Message
user_prompt = "Can I paint my walls?"

# Send to OpenAI
response = openai.chat.completions.create(
    messages=[
        {"role": "system", "content": system_prompt},  # ← Examples here!
        {"role": "user", "content": user_prompt}
    ]
)
```

The AI sees the examples and thinks:
- "Paint walls" is similar to "pet policy" 
- Both are asking about lease rules
- Therefore: LEASE_QUESTION

## Benefits of Few-Shot Prompting

### 1. Better Accuracy
```
Without examples: 60% accuracy
With 2-5 examples: 85-95% accuracy
```

### 2. Consistent Format
```
Without examples:
"It's probably a lease question"
"Maybe personal data?"
"I think complaint"

With examples:
"INTENT: LEASE_QUESTION"
"INTENT: PERSONAL_DATA"
"INTENT: COMPLAINT"
```

### 3. No Training Required
```
Traditional ML: Train model on 1000s of examples (hours/days)
Few-Shot: Show 5 examples (instant)
```

### 4. Easy to Update
```
Traditional ML: Retrain entire model
Few-Shot: Change examples in CSV file
```

## Where MARK Uses Few-Shot

### 1. Intent Recognizer
Shows 8 examples of intent classification

### 2. Domain Classifier
Shows 7 examples of real estate vs off-topic

### 3. Complaint Agent
Shows 3 examples of extracting complaint data

### 4. Maintenance Agent
Shows 3 examples of extracting maintenance data

### 5. Conversational Agent
Shows 3 examples of friendly redirects

## How to See It in Action

### Step 1: Look at the Prompt
```bash
python show_few_shot_examples.py
```

Output:
```
Examples:
"What's the pet policy?" → LEASE_QUESTION
"Can I have pets?" → LEASE_QUESTION
...
```

### Step 2: Test Classification
```bash
python test_csv_intent_recognizer.py
```

See how the AI uses examples to classify new messages.

### Step 3: Check Langfuse
Go to Langfuse dashboard and look at `classify_intent` trace.
You'll see the full prompt with examples sent to the LLM.

## Key Takeaway

**Few-shot prompting = Teaching by example**

Instead of explaining rules in words:
```
"A lease question is when someone asks about policies, 
rules, or regulations in their lease agreement..."
```

You show examples:
```
"What's the pet policy?" → LEASE_QUESTION
"Can I paint walls?" → LEASE_QUESTION
"Are guests allowed?" → LEASE_QUESTION
```

The AI learns the pattern from examples, just like humans do!

## Common Misconception

❌ **Wrong:** "Few-shot means using a small model"
✅ **Right:** "Few-shot means showing a few examples"

❌ **Wrong:** "Few-shot is a type of AI model"
✅ **Right:** "Few-shot is a prompting technique"

❌ **Wrong:** "You need special training for few-shot"
✅ **Right:** "Just add examples to your prompt"

## Summary

| Aspect | Description |
|--------|-------------|
| **What** | Showing AI examples before asking it to perform a task |
| **Why** | Improves accuracy and consistency |
| **How** | Add examples to system prompt |
| **When** | When you want AI to follow a specific pattern |
| **Where in MARK** | Intent recognizer, domain classifier, all agents |

---

**Bottom Line:** Few-shot prompting is like showing someone examples of what you want before asking them to do it. It's that simple!
