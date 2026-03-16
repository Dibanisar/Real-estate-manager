"""Complaint agent for collecting and submitting tenant complaints."""

import logging
from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.email_service.email_router import EmailRouter
from src.models.submission import Complaint, EmailResult
from src.models.base import ConversationState

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class ComplaintAgent:
    """Agent that collects complaint details and submits via email."""
    
    REQUIRED_FIELDS = ["category", "description", "urgency"]
    
    def __init__(self, email_router: EmailRouter, llm: ChatOpenAI = None):
        """
        Initialize complaint agent.
        
        Args:
            email_router: Email router for sending complaints
            llm: Language model for data extraction
        """
        self.email_router = email_router
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    def collect_complaint_details(self, state: ConversationState) -> Optional[Complaint]:
        """
        Check if all complaint details are collected.
        
        Args:
            state: Current conversation state
            
        Returns:
            Complaint object if all fields collected, None otherwise
        """
        collected = state.collected_data.get("complaint", {})
        
        # Check if all required fields are present
        if all(field in collected for field in self.REQUIRED_FIELDS):
            try:
                complaint = Complaint(
                    tenant_id=state.tenant_id,
                    category=collected["category"],
                    description=collected["description"],
                    urgency=collected["urgency"]
                )
                logger.info(f"Complaint details collected for tenant {state.tenant_id}")
                return complaint
            except Exception as e:
                logger.error(f"Error creating complaint: {e}")
                return None
        
        return None
    
    def get_next_question(self, state: ConversationState) -> str:
        """
        Get the next question to ask for missing complaint details.
        
        Args:
            state: Current conversation state
            
        Returns:
            Question string
        """
        collected = state.collected_data.get("complaint", {})
        
        if "category" not in collected:
            return "I'm here to help! What's this complaint about? (noise, maintenance, neighbor issues, billing, or something else)"
        
        if "description" not in collected:
            return "Tell me what happened - the more details you give me, the better I can help!"
        
        if "urgency" not in collected:
            return "How urgent would you say this is? (low, medium, or high)"
        
        return "Got it! Let me just double-check everything with you."
    
    @observe(as_type="generation", name="extract_complaint_data")
    async def extract_complaint_data(self, message: str, state: ConversationState) -> dict:
        """
        Use LLM to extract complaint information from user message.
        
        Args:
            message: User's message
            state: Current conversation state
            
        Returns:
            Dictionary with extracted fields
        """
        collected = state.collected_data.get("complaint", {})
        missing_fields = [f for f in self.REQUIRED_FIELDS if f not in collected]
        
        if not missing_fields:
            return {}
        
        system_prompt = """You are a data extraction assistant for a complaint submission system.

Extract the following information from the user's message:
- category: One of [noise, maintenance, neighbor, billing, other]
- description: The complaint description (must be at least 10 characters)
- urgency: One of [low, medium, high]

Respond in this exact format:
CATEGORY: <category or NONE>
DESCRIPTION: <description or NONE>
URGENCY: <urgency or NONE>

Examples:

User: "My neighbor plays loud music every night after 11pm"
CATEGORY: noise
DESCRIPTION: My neighbor plays loud music every night after 11pm
URGENCY: high

User: "There's an issue with my bill, I was charged twice"
CATEGORY: billing
DESCRIPTION: There's an issue with my bill, I was charged twice
URGENCY: medium

User: "The people upstairs are very noisy"
CATEGORY: neighbor
DESCRIPTION: The people upstairs are very noisy
URGENCY: medium

User: "noise"
CATEGORY: noise
DESCRIPTION: NONE
URGENCY: NONE

User: "high"
CATEGORY: NONE
DESCRIPTION: NONE
URGENCY: high
"""
        
        user_prompt = f"User message: {message}\n\nExtract the complaint information."
        
        try:
            response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            extracted = self._parse_extraction_response(response.content)
            logger.info(f"Extracted complaint data: {extracted}")
            return extracted
            
        except Exception as e:
            logger.error(f"Error extracting complaint data: {e}")
            return {}
    
    def _parse_extraction_response(self, response: str) -> dict:
        """Parse LLM extraction response."""
        extracted = {}
        lines = response.strip().split("\n")
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("CATEGORY:"):
                value = line.split(":", 1)[1].strip()
                if value.lower() != "none":
                    extracted["category"] = value.lower()
            
            elif line.startswith("DESCRIPTION:"):
                value = line.split(":", 1)[1].strip()
                if value != "NONE" and len(value) >= 10:
                    extracted["description"] = value
            
            elif line.startswith("URGENCY:"):
                value = line.split(":", 1)[1].strip()
                if value.lower() != "none":
                    extracted["urgency"] = value.lower()
        
        return extracted
    
    def confirm_submission(self, complaint: Complaint) -> str:
        """
        Generate confirmation message for complaint.
        
        Args:
            complaint: Complaint to confirm
            
        Returns:
            Confirmation message
        """
        urgency_emoji = {
            "low": "📝",
            "medium": "⚠️",
            "high": "🚨"
        }
        
        emoji = urgency_emoji.get(complaint.urgency.lower(), "📝")
        
        return f"""Let me make sure I have this right:

{emoji} **Type**: {complaint.category.title()}
⏰ **Urgency**: {complaint.urgency.upper()}
📋 **What happened**: {complaint.description}

Does this look correct? Type 'yes' to send it to management, or 'no' if you want to make changes."""
    
    @observe(as_type="span", name="submit_complaint")
    async def submit_complaint(self, complaint: Complaint) -> EmailResult:
        """
        Submit complaint via email.
        
        Args:
            complaint: Complaint to submit
            
        Returns:
            EmailResult with submission status
        """
        try:
            result = await self.email_router.send_complaint(complaint)
            
            if result.success:
                logger.info(f"Complaint submitted successfully for tenant {complaint.tenant_id}")
            else:
                logger.error(f"Failed to submit complaint for tenant {complaint.tenant_id}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error submitting complaint: {e}")
            return EmailResult(
                success=False,
                message="Failed to submit complaint",
                error=str(e)
            )
    
    def format_success_message(self, result: EmailResult) -> str:
        """
        Format success message after complaint submission.
        
        Args:
            result: EmailResult from submission
            
        Returns:
            Formatted message
        """
        if result.success:
            # Check if it was simulated
            if "simulated" in result.message.lower():
                return "✅ All done! I've logged your complaint. (Note: Email service not configured - this is a simulation. In production, management would receive an email.)"
            else:
                return "✅ All done! I've sent your complaint to management. They'll review it and get back to you soon. Thanks for letting us know!"
        else:
            return f"Hmm, I hit a snag trying to submit that: {result.message}. Mind reaching out to management directly? Or you can try again in a bit."
