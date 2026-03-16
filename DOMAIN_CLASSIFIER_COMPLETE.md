# ✅ Domain Classifier & Conversational Agent - Complete

## Overview

Added a two-tier routing system:
1. **Domain Classifier** - Determines if query is real estate related
2. **Conversational Agent** - Handles off-topic chit-chat with gentle redirects

## Architecture

```
User Query
    ↓
Domain Classifier
    ├─→ [OFF-TOPIC] → Conversational Agent
    │                  ├─ Friendly response
    │                  └─ Gentle redirect to real estate
    │
    └─→ [REAL ESTATE] → Intent Recognizer
                         ├─→ Personal Data
                         ├─→ Lease Question
                         ├─→ Complaint
                         └─→ Maintenance
```

## Components

### 1. Domain Classifier (`src/agents/domain_classifier.py`)

**Purpose**: Determine if query is real estate related or casual conversation

**Classifications**:
- `REAL_ESTATE` - Lease, rent, maintenance, complaints, property questions
- `OFF_TOPIC` - Greetings, weather, jokes, personal questions

**Examples**:
```python
"When does my lease end?" → REAL_ESTATE
"My sink is leaking" → REAL_ESTATE
"What's the pet policy?" → REAL_ESTATE

"Hi, how are you?" → OFF_TOPIC
"Tell me a joke" → OFF_TOPIC
"What's the weather?" → OFF_TOPIC
```

### 2. Conversational Agent (`src/agents/conversational_agent.py`)

**Purpose**: Handle casual conversation naturally while guiding back to real estate

**Personality**:
- Warm and friendly
- Natural and conversational
- Professional but approachable
- Gently redirects to core functions

**Guardrails**:
- No personal advice
- No politics/religion/controversial topics
- No pretending to have personal experiences
- Stays professional

**Response Pattern**:
1. Acknowledge the message warmly
2. Brief friendly response (if appropriate)
3. Gentle redirect to real estate functions

## Examples

### Off-Topic: Greeting
```
User: Hi, how are you?

MARK: I'm doing great, thanks for asking! 😊 I'm here and ready 
to help with any questions about your lease, maintenance requests, 
or anything property-related. What can I help you with?
```

### Off-Topic: Joke Request
```
User: Tell me a joke

MARK: Haha, I wish I had a good one! I'm better with lease 
policies than punchlines. 😄 But I can definitely help if you 
have questions about your property, rent, or need to report 
something!
```

### Off-Topic: Weather
```
User: What's the weather like?

MARK: I'm not connected to weather services, but I hope it's 
nice where you are! ☀️ If you need help with anything related 
to your lease or property, I'm your guy. What can I help you with?
```

### Off-Topic: Personal Question
```
User: I'm having a bad day

MARK: I'm sorry to hear that! I hope things get better soon. 💙 
If there's anything property-related that's adding to your stress 
- like a maintenance issue or a question about your lease - I'm 
here to help with that!
```

### Off-Topic: Identity Question
```
User: Who are you?

MARK: I'm MARK, your Real Estate Management Assistant! I'm here 
to help with lease questions, maintenance requests, complaints, 
and checking your account info. Think of me as your go-to for 
anything property-related. What can I help you with today?
```

### Real Estate: Redirected Back
```
User: Tell me a joke
MARK: [Friendly response + redirect]

User: Actually, when is my rent due?
MARK: [Domain classifier detects REAL_ESTATE]
      [Routes to Intent Recognizer → Lease Question]
      According to Section 10.3.1, rent is due on the 1st...
```

## Flow Details

### Step 1: Domain Classification
```python
domain = await domain_classifier.classify_domain(
    user_message,
    conversation_history
)
```

### Step 2A: Off-Topic Path
```python
if domain == Domain.OFF_TOPIC:
    response = await conversational_agent.respond(
        user_message,
        conversation_history
    )
    return response  # Skip intent recognition
```

### Step 2B: Real Estate Path
```python
if domain == Domain.REAL_ESTATE:
    # Proceed to intent recognition
    intent = await intent_recognizer.classify_intent(...)
    # Route to appropriate agent
```

## Benefits

### 1. Natural Conversations
Users can have brief casual exchanges without MARK being robotic:
```
User: Hi!
MARK: Hey! What can I help you with today?
```

### 2. Gentle Guidance
MARK doesn't ignore off-topic questions, but gently redirects:
```
User: What's your favorite color?
MARK: I'd probably say blue - it's calming! 😊 But what I really 
love is helping tenants with their questions. Got anything about 
your lease, property, or account you'd like to know?
```

### 3. Maintains Focus
While being friendly, MARK stays focused on his purpose:
- Acknowledges the human interaction
- Responds warmly
- Guides back to real estate topics

### 4. Professional Boundaries
Conversational agent has guardrails:
- No personal advice
- No controversial topics
- No pretending to be human
- Stays professional

## Configuration

### Domain Classifier Sensitivity
Adjust in `src/agents/domain_classifier.py`:
```python
# More strict (fewer things classified as REAL_ESTATE)
# Less strict (more things classified as REAL_ESTATE)
```

### Conversational Agent Temperature
Adjust in `src/agents/conversational_agent.py`:
```python
self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
# Higher = more creative responses
# Lower = more consistent responses
```

## Testing

Run the test:
```bash
python test_domain_classifier.py
```

Expected output:
- Off-topic queries get friendly responses + redirects
- Real estate queries go through normal flow
- Smooth transitions between casual and business conversation

## Files Created

1. `src/agents/domain_classifier.py` - Domain classification logic
2. `src/agents/conversational_agent.py` - Casual conversation handler
3. `test_domain_classifier.py` - Test script
4. `DOMAIN_CLASSIFIER_COMPLETE.md` - This documentation

## Files Modified

1. `src/app.py` - Integrated domain classifier before intent recognition

## Use Cases

### Use Case 1: Friendly Start
```
User: Hey there!
MARK: [Conversational response + what can I help with?]
User: When does my lease end?
MARK: [Real estate response with actual info]
```

### Use Case 2: Mid-Conversation Chit-Chat
```
User: My sink is leaking
MARK: [Starts maintenance flow]
User: By the way, how's your day?
MARK: [Brief friendly response + back to maintenance]
User: Bathroom
MARK: [Continues maintenance flow]
```

### Use Case 3: Exploration
```
User: What can you do?
MARK: [Lists real estate capabilities]
User: Can you tell jokes?
MARK: [Friendly decline + redirect to real estate]
User: Okay, what's the pet policy?
MARK: [Answers from lease]
```

## Key Principles

### 1. Be Human
Acknowledge casual conversation naturally, don't ignore it

### 2. Stay Focused
Always guide back to real estate topics

### 3. Be Warm
Friendly responses, not cold rejections

### 4. Be Professional
Maintain boundaries and guardrails

## Summary

MARK now has a two-tier routing system:

**Tier 1: Domain Classification**
- Determines if query is real estate related
- Routes to appropriate handler

**Tier 2: Intent Recognition** (for real estate queries)
- Classifies specific intent
- Routes to specialized agent

This allows MARK to:
- ✅ Handle casual conversation naturally
- ✅ Maintain friendly personality
- ✅ Gently redirect to core functions
- ✅ Stay focused on real estate management
- ✅ Provide better user experience

Users can now have natural interactions with MARK while he stays focused on his purpose!
