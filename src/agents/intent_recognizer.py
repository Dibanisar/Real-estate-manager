"""Intent recognition agent for routing user requests."""

import logging
import csv
from pathlib import Path
from typing import List, Optional, Dict

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import SystemMessage, HumanMessage
import numpy as np

from src.models.base import Intent, IntentType, Message

try:
    from src.observability import observe
except ImportError:
    # Fallback if observability not available
    def observe(name=None):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class IntentRecognizerAgent:
    """Agent that classifies user intent and routes to appropriate handlers."""
    
    CONFIDENCE_THRESHOLD = 0.7
    SIMILARITY_THRESHOLD = 0.75  # For context relevance checking
    
    def __init__(self, llm: ChatOpenAI = None, embeddings: OpenAIEmbeddings = None):
        """Initialize intent recognizer with LLM and embeddings."""
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini", temperature=0)
        self.embeddings = embeddings or OpenAIEmbeddings(model="text-embedding-3-small")
        
        # Intent descriptions for similarity matching
        self.intent_descriptions = {
            IntentType.COMPLAINT: "filing a complaint, reporting an issue, expressing dissatisfaction, problem with service or neighbor",
            IntentType.MAINTENANCE_REQUEST: "requesting maintenance, repair needed, something broken, plumbing electrical hvac appliance issue",
            IntentType.LEASE_QUESTION: "asking about lease rules, policies, regulations, what is allowed, lease agreement terms",
            IntentType.PERSONAL_DATA: "asking about my personal information, lease end date, payment amount, account details"
        }
        
        # Load configuration from CSV files
        self.intent_config = self._load_intent_config()
        self.entity_schema = self._load_entity_schema()
        logger.info(f"Loaded {len(self.intent_config)} intent examples from config")
        logger.info(f"Loaded {len(self.entity_schema)} entity definitions from schema")
        
        # Pre-compute embeddings for all examples (for dynamic few-shot)
        self.example_embeddings = self._precompute_embeddings()
        logger.info(f"Pre-computed embeddings for {len(self.example_embeddings)} examples")
    
    @observe(as_type="generation", name="classify_intent")
    async def classify_intent(
        self, 
        message: str, 
        conversation_history: List[Message] = None,
        current_intent: Optional[IntentType] = None
    ) -> Intent:
        """
        Classify user intent from message with context awareness.
        
        Args:
            message: User's message
            conversation_history: Previous conversation messages
            current_intent: Currently active intent (if any)
            
        Returns:
            Intent object with type, confidence, and entities
        """
        try:
            # If there's a current intent, check if message is still relevant to it
            if current_intent:
                is_relevant = await self._check_intent_relevance(message, current_intent)
                if is_relevant:
                    logger.info(f"Message is relevant to current intent: {current_intent}")
                    # Return same intent with high confidence to continue flow
                    return Intent(
                        type=current_intent,
                        confidence=0.95,
                        entities={"context": "continuing_flow"}
                    )
            
            # Build context from conversation history
            context = self._build_context(conversation_history or [])
            
            # Create prompt for intent classification with DYNAMIC few-shot examples
            system_prompt = self._get_system_prompt(user_message=message)
            user_prompt = f"{context}\n\nUser message: {message}\n\nClassify the intent."
            
            # Get LLM response
            response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            # Parse response
            intent = self._parse_intent_response(response.content)
            
            logger.info(f"Classified intent: {intent.type} (confidence: {intent.confidence})")
            return intent
            
        except Exception as e:
            logger.error(f"Error classifying intent: {e}")
            # Return clarification needed on error
            return Intent(
                type=IntentType.CLARIFICATION_NEEDED,
                confidence=0.0,
                entities={"error": str(e)}
            )
    
    async def _check_intent_relevance(self, message: str, current_intent: IntentType) -> bool:
        """
        Check if message is still relevant to the current intent using semantic similarity.
        
        Args:
            message: User's message
            current_intent: Current active intent
            
        Returns:
            True if message is relevant to current intent, False otherwise
        """
        try:
            # Skip relevance check for clarification needed
            if current_intent == IntentType.CLARIFICATION_NEEDED:
                return False
            
            # Get intent description
            intent_desc = self.intent_descriptions.get(current_intent, "")
            if not intent_desc:
                return False
            
            # Compute embeddings
            message_embedding = await self.embeddings.aembed_query(message)
            intent_embedding = await self.embeddings.aembed_query(intent_desc)
            
            # Compute cosine similarity
            similarity = self._cosine_similarity(message_embedding, intent_embedding)
            
            logger.info(f"Intent relevance similarity: {similarity:.3f} (threshold: {self.SIMILARITY_THRESHOLD})")
            
            # Check for explicit switch keywords (override similarity)
            switch_keywords = ["actually", "instead", "never mind", "forget that", "change", "different", "no wait"]
            if any(keyword in message.lower() for keyword in switch_keywords):
                logger.info("Detected explicit topic switch keywords")
                return False
            
            # Check for short answers that are likely continuing the flow
            if len(message.split()) <= 3 and not message.endswith("?"):
                # Short answers like "Bathroom", "high", "yes" are likely continuations
                logger.info("Short answer detected - assuming continuation")
                return True
            
            return similarity >= self.SIMILARITY_THRESHOLD
            
        except Exception as e:
            logger.error(f"Error checking intent relevance: {e}")
            return False
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Compute cosine similarity between two vectors."""
        vec1_np = np.array(vec1)
        vec2_np = np.array(vec2)
        
        dot_product = np.dot(vec1_np, vec2_np)
        norm1 = np.linalg.norm(vec1_np)
        norm2 = np.linalg.norm(vec2_np)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    def route_to_agent(self, intent: Intent) -> str:
        """
        Determine which agent should handle the intent.
        
        Args:
            intent: Classified intent
            
        Returns:
            Agent name to route to
        """
        routing_map = {
            IntentType.LEASE_QUESTION: "lease_agent",
            IntentType.PERSONAL_DATA: "customer_agent",
            IntentType.COMPLAINT: "complaint_agent",
            IntentType.MAINTENANCE_REQUEST: "maintenance_agent",
            IntentType.CLARIFICATION_NEEDED: "clarification_agent"
        }
        
        agent_name = routing_map.get(intent.type, "clarification_agent")
        logger.info(f"Routing to: {agent_name}")
        return agent_name
    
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
    
    def _load_entity_schema(self) -> Dict[str, List[Dict]]:
        """Load entity schema from CSV file."""
        schema_path = Path("config/entity_schema.csv")
        entity_schema = {}
        
        try:
            with open(schema_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    intent = row['intent']
                    if intent not in entity_schema:
                        entity_schema[intent] = []
                    entity_schema[intent].append({
                        'name': row['entity_name'],
                        'type': row['entity_type'],
                        'required': row['required'].lower() == 'true',
                        'description': row['description'],
                        'examples': row['examples']
                    })
            return entity_schema
        except Exception as e:
            logger.error(f"Error loading entity schema: {e}")
            return {}
    
    def reload_config(self):
        """Reload configuration from CSV files (useful after updating from Langfuse)."""
        self.intent_config = self._load_intent_config()
        self.entity_schema = self._load_entity_schema()
        self.example_embeddings = self._precompute_embeddings()
        logger.info("Configuration reloaded from CSV files")
    
    def _precompute_embeddings(self) -> List[Dict]:
        """Pre-compute embeddings for all examples for fast similarity search."""
        all_examples = []
        
        for intent, examples in self.intent_config.items():
            for example in examples:
                # Embed the utterance
                embedding = self.embeddings.embed_query(example['utterance'])
                
                all_examples.append({
                    'utterance': example['utterance'],
                    'intent': intent,
                    'confidence_weight': example['confidence_weight'],
                    'embedding': embedding
                })
        
        return all_examples
    
    def _find_similar_examples(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Find the most similar examples to the query using semantic search.
        
        Args:
            query: User's message
            top_k: Number of similar examples to return
            
        Returns:
            List of most similar examples with their intents
        """
        # Embed the query
        query_embedding = self.embeddings.embed_query(query)
        
        # Compute similarity with all examples
        similarities = []
        for example in self.example_embeddings:
            similarity = self._cosine_similarity(query_embedding, example['embedding'])
            similarities.append({
                'utterance': example['utterance'],
                'intent': example['intent'],
                'similarity': similarity,
                'confidence_weight': example['confidence_weight']
            })
        
        # Sort by similarity (highest first)
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        
        # Return top K
        return similarities[:top_k]
    
    def _get_system_prompt(self, user_message: str = None) -> str:
        """Get system prompt for intent classification with dynamic few-shot examples."""
        prompt = """You are an intent classifier for a real estate chatbot.

Classify into: LEASE_QUESTION, PERSONAL_DATA, COMPLAINT, MAINTENANCE_REQUEST, or CLARIFICATION_NEEDED

Format:
INTENT: <type>
CONFIDENCE: <0.0-1.0>
ENTITIES: <key=value pairs>

Examples:
"""
        
        if user_message:
            # DYNAMIC FEW-SHOT: Find similar examples
            similar_examples = self._find_similar_examples(user_message, top_k=5)
            
            for example in similar_examples:
                prompt += f'"{example["utterance"]}" → {example["intent"].upper()}\n'
            
            logger.info(f"Using {len(similar_examples)} dynamically retrieved examples")
        else:
            # STATIC FEW-SHOT: Use first 2 per intent (fallback)
            for intent, examples in self.intent_config.items():
                for example in examples[:2]:
                    prompt += f'"{example["utterance"]}" → {intent.upper()}\n'
        
        # Add one clarification example
        prompt += '"Hello" → CLARIFICATION_NEEDED\n\n'
        
        # Add entity hints (compact)
        prompt += "Extract entities:\n"
        for intent, entities in self.entity_schema.items():
            entity_names = [e['name'] for e in entities if e['required']]
            if entity_names:
                prompt += f"{intent}: {', '.join(entity_names)}\n"
        
        prompt += "\nClassify:\n"
        
        return prompt
    
    def _build_context(self, conversation_history: List[Message]) -> str:
        """Build context string from conversation history."""
        if not conversation_history:
            return "No previous conversation."
        
        context_lines = ["Previous conversation:"]
        for msg in conversation_history[-5:]:  # Last 5 messages
            context_lines.append(f"{msg.role}: {msg.content}")
        
        return "\n".join(context_lines)
    
    def _parse_intent_response(self, response: str) -> Intent:
        """Parse LLM response into Intent object."""
        lines = response.strip().split("\n")
        
        intent_type = IntentType.CLARIFICATION_NEEDED
        confidence = 0.0
        entities = {}
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("INTENT:"):
                intent_str = line.split(":", 1)[1].strip().upper()
                try:
                    intent_type = IntentType(intent_str.lower())
                except ValueError:
                    logger.warning(f"Unknown intent type: {intent_str}")
            
            elif line.startswith("CONFIDENCE:"):
                try:
                    confidence = float(line.split(":", 1)[1].strip())
                except ValueError:
                    logger.warning(f"Invalid confidence value: {line}")
            
            elif line.startswith("ENTITIES:"):
                entities_str = line.split(":", 1)[1].strip()
                if entities_str and entities_str != "none":
                    # Parse key=value pairs
                    for pair in entities_str.split(","):
                        if "=" in pair:
                            key, value = pair.split("=", 1)
                            entities[key.strip()] = value.strip()
        
        # Check confidence threshold
        if confidence < self.CONFIDENCE_THRESHOLD:
            logger.info(f"Confidence {confidence} below threshold {self.CONFIDENCE_THRESHOLD}")
            intent_type = IntentType.CLARIFICATION_NEEDED
        
        return Intent(
            type=intent_type,
            confidence=confidence,
            entities=entities
        )
