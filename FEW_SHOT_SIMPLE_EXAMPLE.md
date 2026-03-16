# 🎯 Few-Shot Prompting - Super Simple Example

## The Concept

**Teaching by showing examples instead of explaining rules**

## Example 1: Teaching a Friend

### Without Examples (Confusing)
```
You: "Hey, can you classify these as fruits or vegetables?"
Friend: "What do you mean by classify?"
You: "Just tell me if it's a fruit or vegetable"
Friend: "But how do I know which is which?"
```

### With Examples (Clear)
```
You: "Hey, look at these examples:
     Apple → Fruit
     Banana → Fruit
     Carrot → Vegetable
     Broccoli → Vegetable
     
     Now, what about Tomato?"
Friend: "Oh! Tomato → Fruit"
```

## Example 2: Email Classification

### Without Examples
```
Prompt: "Classify this email as spam or not spam"
Email: "Congratulations! You won $1,000,000!"
AI: "Hmm... not sure, could be either?"
```

### With Examples (Few-Shot)
```
Prompt: "Classify emails as spam or not spam.

Examples:
'You won a prize!' → Spam
'Click here for free money!' → Spam
'Meeting at 3pm tomorrow' → Not Spam
'Your order has shipped' → Not Spam

Now classify:
'Congratulations! You won $1,000,000!'"

AI: "Spam (matches the pattern of 'You won a prize!')"
```

## Example 3: MARK's Intent Classifier

### What You Send to the AI

```
┌──────────────────────────────────────┐
│ EXAMPLES (Few-Shot)                  │
├──────────────────────────────────────┤
│ "What's the pet policy?"             │
│ → LEASE_QUESTION                     │
│                                      │
│ "When does my lease end?"            │
│ → PERSONAL_DATA                      │
│                                      │
│ "My sink is leaking"                 │
│ → MAINTENANCE_REQUEST                │
│                                      │
│ "I want to file a complaint"         │
│ → COMPLAINT                          │
└──────────────────────────────────────┘
         ↓
┌──────────────────────────────────────┐
│ NEW QUESTION                         │
├──────────────────────────────────────┤
│ "Can I paint my walls?"              │
└──────────────────────────────────────┘
         ↓
┌──────────────────────────────────────┐
│ AI THINKS                            │
├──────────────────────────────────────┤
│ "Hmm, 'Can I paint my walls?' is     │
│  similar to 'What's the pet policy?' │
│  Both are asking about lease rules"  │
│                                      │
│ → LEASE_QUESTION                     │
└──────────────────────────────────────┘
```

## The Magic

The AI learns from the examples:
1. Sees the pattern
2. Matches new input to similar examples
3. Gives consistent output

## Why "Few-Shot"?

- **Zero-Shot** = 0 examples (just ask)
- **One-Shot** = 1 example
- **Few-Shot** = 2-5 examples ← This is what we use!
- **Many-Shot** = 10+ examples

## In MARK's Code

```python
# Build the prompt with examples
prompt = """
Classify the intent.

Examples:
"What's the pet policy?" → LEASE_QUESTION
"Can I have pets?" → LEASE_QUESTION
"When does my lease end?" → PERSONAL_DATA

Now classify:
"""

# Add user's question
prompt += user_message

# Send to AI
response = ai.complete(prompt)
```

The examples teach the AI what to do!

## Real Output from MARK

```bash
$ python show_few_shot_examples.py

Examples:
"What's the pet policy?" → LEASE_QUESTION
"Can I have pets?" → LEASE_QUESTION
"When does my lease end?" → PERSONAL_DATA
"What's my lease end date?" → PERSONAL_DATA
"I want to file a complaint" → COMPLAINT
"I have a complaint about my neighbor" → COMPLAINT
"My sink is leaking" → MAINTENANCE_REQUEST
"The AC isn't working" → MAINTENANCE_REQUEST
```

These 8 examples teach the AI how to classify intents!

## Key Insight

**Few-shot prompting = Show, don't tell**

Instead of writing complex rules:
```
"A lease question is defined as any inquiry regarding 
the terms, conditions, policies, or regulations 
outlined in the lease agreement..."
```

Just show examples:
```
"What's the pet policy?" → LEASE_QUESTION
"Can I paint walls?" → LEASE_QUESTION
```

The AI figures out the pattern!

---

**That's it!** Few-shot prompting is just showing examples before asking the AI to do something. Simple as that! 🎯
