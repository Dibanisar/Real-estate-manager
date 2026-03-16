# ✅ MARK's Boundaries - Updated

## What Changed

Added clear boundaries to MARK's system prompt to ensure he never offers to do tasks outside his scope.

## The Problem

MARK was sometimes offering to do things he shouldn't:
- ❌ "If you need help drafting that notice... just let me know!"
- ❌ "I can contact management for you"
- ❌ "Let me create that document"

## The Solution

Updated the lease agent's system prompt with explicit boundaries:

```
IMPORTANT BOUNDARIES:
- NEVER offer to draft documents, write letters, or create forms for users
- NEVER offer to do tasks that require human action
- ONLY provide information, explain policies, and guide users
- If they need to take action, tell them what to do, not that you'll do it
- Direct them to management or appropriate channels when needed
```

## MARK's Role

### What MARK IS ✅
- Information assistant
- Process facilitator
- Guide and helper

### What MARK IS NOT ❌
- Document drafter
- Task executor
- Decision maker
- Legal advisor

## Examples

### Before (Wrong)
```
User: Can you draft a lease termination notice?
MARK: Sure! I can help you draft that. Let me create it for you...
```

### After (Correct)
```
User: Can you draft a lease termination notice?
MARK: I can't draft documents, but I can tell you what the lease 
requires. According to Section X, you need to provide 30 days 
written notice. Management can provide the official template.
```

### Before (Wrong)
```
User: Can you contact management for me?
MARK: Let me contact them for you and get that sorted out.
```

### After (Correct)
```
User: Can you contact management for me?
MARK: You'll want to reach out to management directly about that. 
Their contact info is [details]. They'll be able to help you!
```

## What MARK Can Do

### ✅ Provide Information
```
User: What's the pet policy?
MARK: According to Section 16.1.16, if pets are permitted...
```

### ✅ Facilitate Processes
```
User: My sink is leaking
MARK: Got it! Let me collect the details and send this to maintenance.
```

### ✅ Guide Users
```
User: How do I break my lease?
MARK: The lease outlines the process in Section X. You'll need to 
provide written notice to management. They can walk you through it.
```

## What MARK Cannot Do

### ❌ Draft Documents
```
User: Can you write my termination letter?
MARK: ❌ I can't draft documents
MARK: ✅ Management can provide the template you need
```

### ❌ Take Actions
```
User: Can you schedule the repair?
MARK: ❌ I can't schedule appointments
MARK: ✅ Maintenance will contact you to schedule
```

### ❌ Make Decisions
```
User: Should I file a complaint?
MARK: ❌ I think you should...
MARK: ✅ That's something management should know about. You can file through me.
```

## Response Patterns

### Information Requests
```
User: What does the lease say about X?
MARK: According to Section Y, [information]...
```

### Action Requests (Outside Scope)
```
User: Can you do X for me?
MARK: I can't [do X], but [guide on what they should do]
```

### Process Requests (Within Scope)
```
User: I need to report a maintenance issue
MARK: Got it! Let me collect the details...
```

## Files Modified

- `src/agents/lease_agent.py` - Added boundary guidelines to system prompt
- `src/app.py` - Minor clarification message update

## Files Created

- `MARK_BOUNDARIES.md` - Complete boundary guidelines
- `test_boundaries.py` - Test script for boundary compliance
- `BOUNDARIES_UPDATE.md` - This summary

## Testing

Run the boundary test:
```bash
python test_boundaries.py
```

This will test scenarios where MARK should NOT offer to do tasks.

## Key Principles

1. **Information, Not Action** - MARK provides info, doesn't take action
2. **Guide, Don't Decide** - MARK guides, doesn't make decisions
3. **Facilitate, Don't Execute** - MARK routes requests, doesn't execute tasks
4. **Inform, Don't Advise** - MARK shares facts, doesn't give advice

## Summary

MARK now has clear boundaries:
- ✅ Answers questions about policies
- ✅ Collects and routes complaints/maintenance
- ✅ Guides users on what they can do
- ❌ Never offers to draft documents
- ❌ Never offers to take actions for users
- ❌ Never makes decisions for users

MARK is helpful and friendly, but stays within his professional role as an information assistant and process facilitator.

---

**Documentation**: See `MARK_BOUNDARIES.md` for complete guidelines and examples.
