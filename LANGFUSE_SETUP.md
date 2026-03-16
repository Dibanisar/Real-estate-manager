# Langfuse Tracing Setup Guide

## What is Langfuse?

Langfuse is an open-source observability platform for LLM applications. It provides:

- **Tracing**: See every LLM call, agent decision, and data flow
- **Monitoring**: Track performance, costs, and quality metrics
- **Debugging**: Identify issues and optimize prompts
- **Analytics**: Understand user behavior and system performance

## Quick Setup

### Option 1: Automated Setup Script

```bash
python setup_langfuse.py
```

Follow the prompts to enter your Langfuse credentials.

### Option 2: Manual Configuration

1. **Sign up for Langfuse**
   - Go to https://cloud.langfuse.com
   - Create a free account
   - Create a new project

2. **Get API Keys**
   - Navigate to Settings > API Keys
   - Copy your Public Key and Secret Key

3. **Configure .env**
   ```env
   LANGFUSE_PUBLIC_KEY=pk-lf-...
   LANGFUSE_SECRET_KEY=sk-lf-...
   LANGFUSE_HOST=https://cloud.langfuse.com
   ```

4. **Start MARK**
   ```bash
   python start_mark.py
   ```

## What Gets Traced?

### 1. Domain Classification
- User message
- Domain decision (real estate vs off-topic)
- LLM reasoning

### 2. Intent Recognition
- Intent classification
- Confidence scores
- Context relevance checking
- Topic switch detection

### 3. Agent Responses
- Conversational agent responses
- Lease Q&A with ChromaDB searches
- Complaint handling flows
- Maintenance request flows

### 4. Session Management
- Session IDs
- Tenant IDs
- Message counts
- Timeout events

## Viewing Traces

### Dashboard Overview

1. **Traces Tab**
   - See all conversation flows
   - Filter by tenant ID or session
   - View complete execution paths

2. **Sessions Tab**
   - Group traces by session
   - Track user journeys
   - Analyze conversation patterns

3. **Metrics Tab**
   - Token usage
   - Latency statistics
   - Cost tracking
   - Error rates

### Trace Details

Each trace shows:
- **Input**: User message
- **Output**: MARK's response
- **Metadata**: 
  - Tenant ID
  - Session ID
  - Domain classification
  - Intent type
  - Confidence scores
  - Active flows
- **LLM Calls**: All OpenAI API calls with prompts
- **Timing**: Execution duration
- **Tokens**: Input/output token counts

## Example Trace Flow

```
Trace: process_message
├─ Observation: classify_domain
│  ├─ Input: "What's the pet policy?"
│  ├─ LLM Call: gpt-4o-mini
│  └─ Output: REAL_ESTATE
│
├─ Observation: classify_intent
│  ├─ Input: "What's the pet policy?"
│  ├─ LLM Call: gpt-4o-mini
│  └─ Output: LEASE_QUESTION (confidence: 0.95)
│
└─ Observation: lease_retrieval
   ├─ ChromaDB Search: 3 results
   ├─ LLM Call: gpt-4o-mini (answer generation)
   └─ Output: "Hey there! 😊 The pet policy..."
```

## Metadata Captured

### Session Level
```json
{
  "session_id": "session_1234567890.123",
  "user_id": "T001",
  "tenant_id": "T001",
  "message_count": 5
}
```

### Message Level
```json
{
  "domain": "real_estate",
  "intent": "lease_question",
  "confidence": 0.95,
  "active_flow": null,
  "agent": "lease_agent"
}
```

## Benefits

### 1. Debugging
- See exactly what prompts are sent to LLMs
- Identify where conversations go wrong
- Track context loss or confusion

### 2. Optimization
- Find slow operations
- Optimize prompt engineering
- Reduce token usage

### 3. Monitoring
- Track system health
- Monitor error rates
- Analyze user patterns

### 4. Cost Management
- Track token usage per session
- Identify expensive operations
- Optimize for cost efficiency

## Privacy & Security

- Traces are stored in your Langfuse project
- Data is encrypted in transit and at rest
- You control data retention policies
- Can be self-hosted for full control

## Disabling Tracing

To disable tracing, simply remove or comment out the Langfuse keys in `.env`:

```env
# LANGFUSE_PUBLIC_KEY=pk-lf-...
# LANGFUSE_SECRET_KEY=sk-lf-...
```

MARK will automatically detect this and run without tracing.

## Self-Hosting

For production or sensitive data, you can self-host Langfuse:

1. Follow the [self-hosting guide](https://langfuse.com/docs/deployment/self-host)
2. Update `LANGFUSE_HOST` in `.env` to your instance URL
3. Generate API keys in your self-hosted instance

## Troubleshooting

### Traces Not Appearing

1. Check API keys are correct
2. Verify network connectivity
3. Check logs for errors
4. Ensure `flush_traces()` is being called

### Performance Impact

Langfuse is designed for minimal overhead:
- Async operations don't block responses
- Traces are batched and sent in background
- Typical overhead: <50ms per request

### Common Issues

**Issue**: "Langfuse not configured"
**Solution**: Run `python setup_langfuse.py` or check `.env` file

**Issue**: Traces delayed
**Solution**: Normal - traces are batched. Check dashboard after 30 seconds.

**Issue**: Missing LLM calls
**Solution**: Ensure callback handler is passed to LangChain LLMs

## Advanced Features

### Custom Metadata

Add custom metadata to traces:
```python
langfuse_context.update_current_trace(
    metadata={"custom_field": "value"}
)
```

### Scoring

Add quality scores to traces:
```python
langfuse_context.score_current_trace(
    name="user_satisfaction",
    value=5
)
```

### Tags

Organize traces with tags:
```python
langfuse_context.update_current_trace(
    tags=["production", "tenant_vip"]
)
```

## Resources

- [Langfuse Documentation](https://langfuse.com/docs)
- [Python SDK Guide](https://langfuse.com/docs/sdk/python)
- [LangChain Integration](https://langfuse.com/docs/integrations/langchain)
- [Dashboard Guide](https://langfuse.com/docs/analytics)

## Status: ✅ READY

Langfuse tracing is fully integrated and ready to use!
