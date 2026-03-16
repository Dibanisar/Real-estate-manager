"""Domain classifier to determine if query is real estate related."""

import logging
from typing import List
from enum import Enum

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.models.base import Message

try:
    from src.observability import observe
except ImportError:
    # Fallback if observability not available
    def observe(name=None):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class Domain(str, Enum):
    """Domain classification types."""
    REAL_ESTATE = "real_estate"
    OFF_TOPIC = "off_topic"


class DomainClassifier:
    """Classifier that determines if query is real estate related."""
    
    def __init__(self, llm: ChatOpenAI = None):
        """Initialize domain classifier with LLM."""
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    @observe(as_type="generation", name="classify_domain")
    async def classify_domain(
        self, 
        message: str,
        conversation_history: List[Message] = None
    ) -> Domain:
        """
        Classify if message is real estate related or off-topic.
        
        Args:
            message: User's message
            conversation_history: Previous conversation messages
            
        Returns:
            Domain enum (REAL_ESTATE or OFF_TOPIC)
        """
        try:
            # Build context from conversation history
            context = self._build_context(conversation_history or [])
            
            # Create prompt for domain classification
            system_prompt = self._get_system_prompt()
            user_prompt = f"{context}\n\nUser message: {message}\n\nClassify the domain."
            
            # Get LLM response
            response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            # Parse response
            domain = self._parse_domain_response(response.content)
            
            logger.info(f"Classified domain: {domain.value}")
            return domain
            
        except Exception as e:
            logger.error(f"Error classifying domain: {e}")
            # Default to real estate on error to maintain functionality
            return Domain.REAL_ESTATE
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for domain classification."""
        return """You are a domain classifier for MARK, a real estate management assistant.

Your task is to determine if a user's message is related to real estate management or is off-topic casual conversation.

REAL ESTATE topics include:
- Lease agreements, rules, policies
- Rent, payments, deposits
- Maintenance requests, repairs
- Complaints about property or neighbors
- Tenant account information
- Property rules (pets, parking, guests, etc.)
- Move-in/move-out procedures
- Lease termination or renewal
- Property amenities and facilities
- Building management questions

OFF-TOPIC topics include:
- General greetings (Hi, Hello, How are you)
- Weather, sports, news
- Personal life questions
- Jokes, entertainment
- General knowledge questions
- Small talk and casual conversation
- Questions about MARK himself (not about his real estate functions)

IMPORTANT:
- If the message is a greeting but could lead to real estate questions, classify as REAL_ESTATE
- If the message mentions anything about property, lease, rent, or housing, classify as REAL_ESTATE
- Only classify as OFF_TOPIC if it's clearly casual conversation with no real estate connection

Respond with ONLY one word:
- REAL_ESTATE
- OFF_TOPIC

Examples:

User: "Hi, how are you?"
OFF_TOPIC

User: "What's the weather like?"
OFF_TOPIC

User: "Tell me a joke"
OFF_TOPIC

User: "When does my lease end?"
REAL_ESTATE

User: "My sink is leaking"
REAL_ESTATE

User: "What's the pet policy?"
REAL_ESTATE

User: "Can I have guests over?"
REAL_ESTATE

User: "Who are you?"
OFF_TOPIC

User: "What can you help me with?"
REAL_ESTATE

User: "I'm having a bad day"
OFF_TOPIC

User: "The rent is too high"
REAL_ESTATE

Now classify the following message:
"""
    
    def _build_context(self, conversation_history: List[Message]) -> str:
        """Build context string from conversation history."""
        if not conversation_history:
            return "No previous conversation."
        
        context_lines = ["Previous conversation:"]
        for msg in conversation_history[-3:]:  # Last 3 messages
            context_lines.append(f"{msg.role}: {msg.content}")
        
        return "\n".join(context_lines)
    
    def _parse_domain_response(self, response: str) -> Domain:
        """Parse LLM response into Domain enum."""
        response_clean = response.strip().upper()
        
        if "REAL_ESTATE" in response_clean or "REAL-ESTATE" in response_clean:
            return Domain.REAL_ESTATE
        elif "OFF_TOPIC" in response_clean or "OFF-TOPIC" in response_clean:
            return Domain.OFF_TOPIC
        else:
            # Default to real estate if unclear
            logger.warning(f"Unclear domain classification: {response}")
            return Domain.REAL_ESTATE
