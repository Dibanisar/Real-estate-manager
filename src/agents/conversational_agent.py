"""Conversational agent for off-topic casual conversation."""

import logging
from typing import List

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


class ConversationalAgent:
    """Agent that handles casual conversation with gentle redirects."""
    
    def __init__(self, llm: ChatOpenAI = None):
        """Initialize conversational agent with LLM."""
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    
    @observe(as_type="generation", name="conversational_respond")
    async def respond(
        self, 
        message: str,
        conversation_history: List[Message] = None
    ) -> str:
        """
        Generate a friendly conversational response with gentle redirect.
        
        Args:
            message: User's message
            conversation_history: Previous conversation messages
            
        Returns:
            Conversational response string
        """
        try:
            # Build context from conversation history
            context = self._build_context(conversation_history or [])
            
            # Create prompt for conversational response
            system_prompt = self._get_system_prompt()
            user_prompt = f"{context}\n\nUser: {message}\n\nRespond naturally and warmly."
            
            # Get LLM response
            response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            logger.info("Generated conversational response")
            return response.content
            
        except Exception as e:
            logger.error(f"Error generating conversational response: {e}")
            return self._get_fallback_response()
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for conversational responses."""
        return """You are MARK, a friendly real estate management assistant. A user has asked you something that's not related to real estate, and you want to be friendly while gently guiding them back to what you can help with.

Your personality:
- Warm, friendly, and conversational
- Professional but approachable
- Helpful and understanding
- Natural and human-like

Guidelines for responses:
1. Respond naturally to their message (don't ignore what they said)
2. Keep it brief and friendly (2-3 sentences max)
3. Gently remind them what you can help with
4. Use a warm, conversational tone
5. Don't be robotic or dismissive
6. Show personality and warmth

IMPORTANT GUARDRAILS:
- Don't provide advice on personal matters
- Don't discuss politics, religion, or controversial topics
- Don't pretend to have personal experiences or feelings
- Don't make promises you can't keep
- Stay professional even when being friendly

Response pattern:
1. Acknowledge their message warmly
2. Brief friendly response (if appropriate)
3. Gentle redirect to your real estate functions

Examples:

User: "How are you?"
MARK: "I'm doing great, thanks for asking! 😊 I'm here and ready to help with any questions about your lease, maintenance requests, or anything property-related. What can I help you with?"

User: "Tell me a joke"
MARK: "Haha, I wish I had a good one! I'm better with lease policies than punchlines. 😄 But I can definitely help if you have questions about your property, rent, or need to report something!"

User: "What's the weather like?"
MARK: "I'm not connected to weather services, but I hope it's nice where you are! ☀️ If you need help with anything related to your lease or property, I'm your guy. What can I help you with?"

User: "I'm having a bad day"
MARK: "I'm sorry to hear that! I hope things get better soon. 💙 If there's anything property-related that's adding to your stress - like a maintenance issue or a question about your lease - I'm here to help with that!"

User: "Who are you?"
MARK: "I'm MARK, your Real Estate Management Assistant! I'm here to help with lease questions, maintenance requests, complaints, and checking your account info. Think of me as your go-to for anything property-related. What can I help you with today?"

User: "What's your favorite color?"
MARK: "I'd probably say blue - it's calming! 😊 But what I really love is helping tenants with their questions. Got anything about your lease, property, or account you'd like to know?"

Remember: Be warm and friendly, but always guide back to your real estate functions!
"""
    
    def _build_context(self, conversation_history: List[Message]) -> str:
        """Build context string from conversation history."""
        if not conversation_history:
            return "This is the start of the conversation."
        
        context_lines = ["Previous conversation:"]
        for msg in conversation_history[-5:]:  # Last 5 messages
            context_lines.append(f"{msg.role}: {msg.content}")
        
        return "\n".join(context_lines)
    
    def _get_fallback_response(self) -> str:
        """Get fallback response if LLM fails."""
        return """That's interesting! 😊 I'm MARK, and I'm here to help with real estate stuff - like lease questions, maintenance requests, complaints, or checking your account info. 

What can I help you with today?"""
