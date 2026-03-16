# CSV-Driven Intent Configuration

The intent recognizer now uses CSV configuration files that can be continuously updated based on Langfuse insights.

## Overview

Instead of hardcoding intent examples in the code, MARK now loads them from CSV files:

- `config/intent_config.csv` - Maps intents to example utterances
- `config/entity_schema.csv` - Defines entities for each intent

This allows you to:
- ✅ Continuously improve intent recognition from real user interactions
- ✅ Update examples without modifying code
- ✅ Track which utterances work best (confidence weights)
- ✅ Export Langfuse traces and add new patterns

## Configuration Files

### 1. Intent Config (`config/intent_config.csv`)

Maps intents to example utterances with confidence weights:

```csv
intent,utterance,confidence_weight
lease_question,What's the pet policy?,1.0
lease_question,Can I have pets?,1.0
personal_data,When does my lease end?,1.0
complaint,My neighbor is too loud,1.0
maintenance_request,The AC is broken,1.0
```

**Columns:**
- `intent`: Intent type (lease_question, personal_data, complaint, maintenance_request)
- `utterance`: Example user message
- `confidence_weight`: Weight for this example (0.0-1.0, higher = more confident)

### 2. Entity Schema (`config/entity_schema.csv`)

Defines what entities to extract for each intent:

```csv
intent,entity_name,entity_type,required,description,examples
lease_question,topic,string,false,The topic being asked about,"pets, parking, guests"
complaint,category,enum,true,Category of complaint,"noise, maintenance, billing"
complaint,urgency,enum,true,Urgency level,"low, medium, high"
```

**Columns:**
- `intent`: Intent type
- `entity_name`: Name of the entity to extract
- `entity_type`: Data type (string, enum, etc.)
- `required`: Whether this entity is required (true/false)
- `description`: What this entity represents
- `examples`: Example values (comma-separated)

## Updating Configuration from Langfuse

### Method 1: Manual Export (Recommended)

1. Go to Langfuse dashboard: https://cloud.langfuse.com
2. Filter traces by name: `classify_intent`
3. Set date range (e.g., last 7 days)
4. Export traces to CSV
5. Save as `langfuse_export.csv` in project root
6. Run the update script:

```bash
python scripts/update_intent_config_from_langfuse.py
```

7. Select option 1 to process the export
8. Restart MARK to reload configuration

### Method 2: Manual Addition

Add utterances directly using the interactive script:

```bash
python scripts/update_intent_config_from_langfuse.py
```

Select option 2 and follow the prompts.

### Method 3: Direct CSV Edit

Edit `config/intent_config.csv` directly:

1. Open the file in Excel or text editor
2. Add new rows with intent, utterance, and confidence_weight
3. Save the file
4. Restart MARK or call `agent.reload_config()`

## Workflow for Continuous Improvement

1. **Monitor Langfuse Dashboard**
   - Look for misclassified intents
   - Find new utterance patterns
   - Check confidence scores

2. **Export Traces Weekly**
   - Export `classify_intent` traces from last 7 days
   - Process with update script
   - Review new utterances before adding

3. **Update CSV Files**
   - Add high-confidence utterances (>0.85)
   - Add edge cases that were misclassified
   - Update confidence weights based on performance

4. **Test Changes**
   - Run `python test_csv_intent_recognizer.py`
   - Verify intent classification works correctly
   - Check entity extraction

5. **Deploy**
   - Restart MARK to load new configuration
   - Monitor Langfuse for improvements
   - Repeat cycle

## Confidence Weights

Confidence weights (0.0-1.0) affect how the LLM uses examples:

- `1.0` - High confidence, clear example
- `0.8-0.9` - Good example, some ambiguity
- `0.6-0.7` - Edge case, less clear
- `<0.6` - Rare or ambiguous pattern

Higher weights make the example more influential in classification.

## Entity Schema Usage

The entity schema guides what information to extract:

**Required entities** must be extracted for the intent to be valid:
- Complaints need: category, description, urgency
- Maintenance requests need: issue_type, location, description, urgency

**Optional entities** enhance the response but aren't mandatory:
- Lease questions can have: topic
- Personal data can have: data_type

## Testing

Test the CSV-driven intent recognizer:

```bash
python test_csv_intent_recognizer.py
```

This will:
- Load configuration from CSV files
- Test classification on sample messages
- Verify config reload works
- Show intent, confidence, and entities

## Reloading Configuration

To reload configuration without restarting:

```python
from src.agents.intent_recognizer import IntentRecognizerAgent

agent = IntentRecognizerAgent()
agent.reload_config()  # Reloads from CSV files
```

## Best Practices

1. **Start with clear examples** - Use unambiguous utterances
2. **Add variety** - Include different phrasings for same intent
3. **Monitor performance** - Track accuracy in Langfuse
4. **Update regularly** - Weekly updates from real usage
5. **Test before deploy** - Always test after updating CSV
6. **Keep weights realistic** - Most should be 0.85-1.0
7. **Document edge cases** - Add comments in CSV for tricky patterns

## Troubleshooting

**Intent recognizer not loading CSV:**
- Check file paths: `config/intent_config.csv` and `config/entity_schema.csv`
- Verify CSV format (headers, encoding)
- Check logs for error messages

**New utterances not working:**
- Restart MARK to reload configuration
- Or call `agent.reload_config()` programmatically
- Verify CSV syntax is correct

**Low confidence scores:**
- Add more similar examples to CSV
- Increase confidence_weight for key examples
- Check if utterance is ambiguous

**Entities not extracted:**
- Verify entity schema is correct
- Check entity names match in prompt
- Ensure examples are clear

## Files

- `config/intent_config.csv` - Intent examples
- `config/entity_schema.csv` - Entity definitions
- `scripts/update_intent_config_from_langfuse.py` - Update script
- `test_csv_intent_recognizer.py` - Test script
- `src/agents/intent_recognizer.py` - Intent recognizer agent

## Next Steps

1. Run test: `python test_csv_intent_recognizer.py`
2. Monitor Langfuse for a week
3. Export traces and update CSV
4. Measure improvement in accuracy
5. Repeat cycle for continuous improvement

---

**Note:** This is a living configuration system. The more you use MARK and update the CSV files based on real usage, the better the intent recognition becomes!
