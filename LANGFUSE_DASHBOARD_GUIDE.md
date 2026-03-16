# Langfuse Dashboard Navigation Guide

## The "Query Too Large" Message

**What it means:** ✅ Your traces ARE being sent successfully! There's just too much data to load without filters.

**Why it happens:** Langfuse protects its database by limiting how much data can be loaded at once.

## How to View Your Traces

### Method 1: Use Date Filters (RECOMMENDED)

1. **Go to Traces tab**
2. **Click the date picker** (top right, usually shows "All time")
3. **Select a shorter range:**
   - "Last 1 hour" ← Start here
   - "Last 6 hours"
   - "Last 24 hours"
   - "Today"
4. **Click Apply**

Now you should see your traces!

### Method 2: Use the Sessions Tab (EASIEST)

1. **Click "Sessions" in the left sidebar**
2. **Apply date filter:** "Last 1 hour"
3. **You'll see a list of conversation sessions**
4. **Click any session** to see all its traces
5. **Expand traces** to see nested operations

This is the BEST way to see complete conversation flows!

### Method 3: Search for Specific Traces

1. **Go to Traces tab**
2. **Set date filter:** "Last 1 hour"
3. **Use the search/filter bar:**
   ```
   Name: process_message
   ```
   or
   ```
   Name: classify_domain
   ```
   or
   ```
   User ID: T001
   ```

### Method 4: Use Direct Trace URLs

When you run test scripts, they output trace IDs. You can:
1. Copy the trace ID from the logs
2. Go to: `https://cloud.langfuse.com/project/[your-project]/traces/[trace-id]`

## Recommended Workflow

### For Testing:
```
1. Run a test: python send_test_trace.py
2. Go to Langfuse → Traces
3. Filter: "Last 1 hour"
4. Sort: "Newest first"
5. Click the top trace
```

### For Viewing Conversations:
```
1. Have a conversation with MARK
2. Go to Langfuse → Sessions
3. Filter: "Last 1 hour"
4. Click your session
5. See all 25+ traced operations!
```

### For Debugging:
```
1. Go to Traces
2. Filter: "Last 1 hour"
3. Search: Name = "process_message"
4. Click a trace
5. Expand nested operations
6. See full execution path
```

## What You'll See in a Session

When you click a session, you'll see traces like:

```
📊 Session: session_1234567890
   User: T001
   Duration: 45s
   Traces: 15

   ├─ process_message (5s, 1200 tokens)
   │  ├─ classify_domain (0.8s, 150 tokens)
   │  ├─ classify_intent (1.2s, 200 tokens)
   │  ├─ retrieve_lease_info (2.5s, 600 tokens)
   │  │  ├─ chromadb_hybrid_search (0.3s)
   │  │  └─ synthesize_lease_response (2.0s, 500 tokens)
   │  └─ review_response (0.5s, 250 tokens)
   │
   ├─ process_message (3s, 800 tokens)
   │  ├─ classify_domain (0.7s, 150 tokens)
   │  ├─ classify_intent (1.0s, 200 tokens)
   │  └─ extract_maintenance_data (1.3s, 450 tokens)
   │
   └─ process_message (2s, 500 tokens)
      └─ submit_maintenance_request (1.5s)
         ├─ email_send_maintenance_request (1.2s)
         └─ email_smtp_send (1.0s)
```

## Useful Filters

### By Time:
- Last 1 hour ← Best for testing
- Last 6 hours
- Last 24 hours
- Custom range

### By User:
```
User ID = T001
```

### By Name:
```
Name = process_message
Name = classify_domain
Name = retrieve_lease_info
Name = submit_complaint
```

### By Status:
```
Status = error (to find failures)
Status = success
```

### By Metadata:
```
metadata.domain = real_estate
metadata.intent = lease_question
metadata.tenant_id = T001
```

## Tips for Large Datasets

1. **Always start with a date filter**
   - Never try to load "All time"
   - Start with "Last 1 hour"
   - Expand if needed

2. **Use Sessions tab for conversations**
   - Groups related traces
   - Easier to navigate
   - Shows complete flows

3. **Use Traces tab for specific operations**
   - Search by name
   - Filter by status
   - Find errors quickly

4. **Bookmark useful filters**
   - Save common filter combinations
   - Quick access to frequent views

5. **Use the API for bulk analysis**
   - Langfuse has a Python SDK
   - Query traces programmatically
   - Export data for analysis

## Common Issues

### "Query too large" error
**Solution:** Add date filter (Last 1 hour)

### Can't find recent traces
**Solution:** 
- Wait 10-30 seconds (async processing)
- Refresh the page
- Check date filter includes "now"

### Too many traces to navigate
**Solution:**
- Use Sessions tab instead
- Filter by user ID
- Search by trace name

### Want to see specific conversation
**Solution:**
- Note the session_id from logs
- Go to Sessions tab
- Search for that session_id

## Testing Your Setup

Run this to send a test trace:
```bash
python send_test_trace.py
```

Then:
1. Go to Langfuse dashboard
2. Traces tab
3. Filter: "Last 1 hour"
4. You should see "test_function" and "manual_test_trace"

If you see them → ✅ Everything is working!

## Next Steps

1. **Start MARK:** `python src/app.py`
2. **Have a conversation**
3. **View in Langfuse:**
   - Sessions tab
   - Filter: Last 1 hour
   - Click your session
4. **Explore the traces:**
   - See all 25+ operations
   - Check performance
   - View token usage
   - Analyze costs

## Summary

✅ Your tracing is working perfectly!
✅ Traces are being sent successfully!
✅ Just use date filters to view them!

The "query too large" message is actually a GOOD sign - it means you have lots of trace data! Just narrow the date range and you'll see everything. 🎉
