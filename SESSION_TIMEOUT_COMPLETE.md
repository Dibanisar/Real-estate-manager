# Session Timeout Implementation ✅

## Overview
Added automatic session timeout functionality to conserve memory and keep conversations fresh.

## Implementation Details

### Timeout Configuration
- **Timeout Duration:** 2 minutes of inactivity
- **Location:** `src/app.py` - `SESSION_TIMEOUT_MINUTES = 2`

### How It Works

1. **Activity Tracking**
   - Each session tracks `last_activity` timestamp
   - Updated on every message processed
   - Checked before processing new messages

2. **Timeout Detection**
   - `is_expired()` method checks if 2 minutes have passed
   - Uses `datetime.now() - last_activity > timedelta(minutes=2)`

3. **Automatic Reset**
   - When timeout detected, `reset_session()` is called
   - Clears conversation history
   - Clears collected data (incomplete flows)
   - Generates new session ID
   - Resets activity timestamp

4. **User Notification**
   - User receives friendly timeout message
   - Greeting message shown again
   - Clear indication that history was cleared

### Code Changes

```python
# Added to ChatbotSession class:
- last_activity: datetime  # Track last message time
- is_expired() -> bool     # Check if timeout reached
- reset_session()          # Clear history and reset
- update_activity()        # Update timestamp

# Modified process_message():
- Check expiration before processing
- Show timeout message if expired
- Update activity on each message
```

### Benefits

✅ **Memory Conservation**
- Prevents unlimited history buildup
- Clears old conversations automatically
- Reduces memory footprint over time

✅ **Fresh Sessions**
- Users start with clean slate after inactivity
- No confusion from old context
- Incomplete flows automatically cleared

✅ **User Experience**
- Clear notification when timeout occurs
- Greeting message reminds them of capabilities
- Seamless continuation after timeout

✅ **Configurable**
- Easy to adjust timeout duration
- Single constant: `SESSION_TIMEOUT_MINUTES`

## Testing

Run the test suite:
```bash
python test_session_timeout.py
```

### Test Coverage
- ✅ Normal conversation within timeout
- ✅ Multiple messages without timeout
- ✅ Timeout detection after 2+ minutes
- ✅ History cleared on timeout
- ✅ Collected data cleared on timeout
- ✅ Fresh session after timeout
- ✅ Timeout message displayed

## Usage

The timeout works automatically - no user action required:

1. User chats with MARK
2. If inactive for 2+ minutes
3. Next message triggers timeout
4. History cleared, greeting shown
5. Fresh conversation starts

## Configuration

To change timeout duration, edit `src/app.py`:

```python
# Change from 2 minutes to desired duration
SESSION_TIMEOUT_MINUTES = 5  # 5 minutes
SESSION_TIMEOUT_MINUTES = 1  # 1 minute
```

## Example Flow

```
User: "What's the pet policy?"
MARK: [answers from lease]

[2+ minutes pass]

User: "When does my lease end?"
MARK: "⏱️ Your session timed out after 2 minutes of inactivity. 
       I've cleared our conversation history to keep things fresh!
       
       👋 Hey there! I'm MARK..."
```

## Status: ✅ COMPLETE

All functionality implemented and tested successfully!
