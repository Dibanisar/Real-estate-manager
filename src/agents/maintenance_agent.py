"""Maintenance agent for collecting and submitting maintenance requests."""

import logging
from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.email_service.email_router import EmailRouter
from src.models.submission import MaintenanceRequest, EmailResult
from src.models.base import ConversationState

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class MaintenanceAgent:
    """Agent that collects maintenance request details and submits via email."""
    
    REQUIRED_FIELDS = ["issue_type", "location", "description", "urgency"]
    
    def __init__(self, email_router: EmailRouter, llm: ChatOpenAI = None):
        """
        Initialize maintenance agent.
        
        Args:
            email_router: Email router for sending maintenance requests
            llm: Language model for data extraction
        """
        self.email_router = email_router
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    def collect_maintenance_details(self, state: ConversationState) -> Optional[MaintenanceRequest]:
        """
        Check if all maintenance details are collected.
        
        Args:
            state: Current conversation state
            
        Returns:
            MaintenanceRequest object if all fields collected, None otherwise
        """
        collected = state.collected_data.get("maintenance", {})
        
        # Check if all required fields are present
        if all(field in collected for field in self.REQUIRED_FIELDS):
            try:
                request = MaintenanceRequest(
                    tenant_id=state.tenant_id,
                    issue_type=collected["issue_type"],
                    location=collected["location"],
                    description=collected["description"],
                    urgency=collected["urgency"]
                )
                logger.info(f"Maintenance details collected for tenant {state.tenant_id}")
                return request
            except Exception as e:
                logger.error(f"Error creating maintenance request: {e}")
                return None
        
        return None
    
    def get_next_question(self, state: ConversationState) -> str:
        """
        Get the next question to ask for missing maintenance details.
        
        Args:
            state: Current conversation state
            
        Returns:
            Question string
        """
        collected = state.collected_data.get("maintenance", {})
        
        if "issue_type" not in collected:
            return "Got it! What kind of issue are we dealing with? (plumbing, electrical, HVAC, appliance, structural, or something else)"
        
        if "location" not in collected:
            return "Where's this happening? (like kitchen, bathroom, bedroom, etc.)"
        
        if "description" not in collected:
            return "Can you tell me a bit more about what's going on? The more details, the better!"
        
        if "urgency" not in collected:
            return "How urgent is this? (low, medium, high, or emergency)"
        
        return "Perfect, I think I have everything I need!"
    
    @observe(as_type="generation", name="extract_maintenance_data")
    async def extract_maintenance_data(self, message: str, state: ConversationState) -> dict:
        """
        Use LLM to extract maintenance information from user message.
        
        Args:
            message: User's message
            state: Current conversation state
            
        Returns:
            Dictionary with extracted fields
        """
        collected = state.collected_data.get("maintenance", {})
        missing_fields = [f for f in self.REQUIRED_FIELDS if f not in collected]
        
        if not missing_fields:
            return {}
        
        system_prompt = """You are a data extraction assistant for a maintenance request system.

Extract the following information from the user's message:
- issue_type: One of [plumbing, electrical, hvac, appliance, structural, other]
- location: Where the issue is located (e.g., kitchen, bathroom, bedroom)
- description: The maintenance issue description (must be at least 10 characters)
- urgency: One of [low, medium, high, emergency]

Respond in this exact format:
ISSUE_TYPE: <issue_type or NONE>
LOCATION: <location or NONE>
DESCRIPTION: <description or NONE>
URGENCY: <urgency or NONE>

Examples:

User: "The kitchen sink is leaking badly"
ISSUE_TYPE: plumbing
LOCATION: kitchen
DESCRIPTION: The kitchen sink is leaking badly
URGENCY: high

User: "AC not working in bedroom, it's really hot"
ISSUE_TYPE: hvac
LOCATION: bedroom
DESCRIPTION: AC not working in bedroom, it's really hot
URGENCY: emergency

User: "Light switch in living room doesn't work"
ISSUE_TYPE: electrical
LOCATION: living room
DESCRIPTION: Light switch in living room doesn't work
URGENCY: medium

User: "Fridge making strange noises"
ISSUE_TYPE: appliance
LOCATION: kitchen
DESCRIPTION: Fridge making strange noises
URGENCY: low

User: "plumbing"
ISSUE_TYPE: plumbing
LOCATION: NONE
DESCRIPTION: NONE
URGENCY: NONE

User: "kitchen"
ISSUE_TYPE: NONE
LOCATION: kitchen
DESCRIPTION: NONE
URGENCY: NONE

User: "emergency"
ISSUE_TYPE: NONE
LOCATION: NONE
DESCRIPTION: NONE
URGENCY: emergency
"""
        
        user_prompt = f"User message: {message}\n\nExtract the maintenance information."
        
        try:
            response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            extracted = self._parse_extraction_response(response.content)
            logger.info(f"Extracted maintenance data: {extracted}")
            return extracted
            
        except Exception as e:
            logger.error(f"Error extracting maintenance data: {e}")
            return {}
    
    def _parse_extraction_response(self, response: str) -> dict:
        """Parse LLM extraction response."""
        extracted = {}
        lines = response.strip().split("\n")
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("ISSUE_TYPE:"):
                value = line.split(":", 1)[1].strip()
                if value.lower() != "none":
                    extracted["issue_type"] = value.lower()
            
            elif line.startswith("LOCATION:"):
                value = line.split(":", 1)[1].strip()
                if value != "NONE" and len(value) >= 1:
                    extracted["location"] = value
            
            elif line.startswith("DESCRIPTION:"):
                value = line.split(":", 1)[1].strip()
                if value != "NONE" and len(value) >= 10:
                    extracted["description"] = value
            
            elif line.startswith("URGENCY:"):
                value = line.split(":", 1)[1].strip()
                if value.lower() != "none":
                    extracted["urgency"] = value.lower()
        
        return extracted
    
    def confirm_submission(self, request: MaintenanceRequest) -> str:
        """
        Generate confirmation message for maintenance request.
        
        Args:
            request: MaintenanceRequest to confirm
            
        Returns:
            Confirmation message
        """
        urgency_emoji = {
            "low": "📝",
            "medium": "⚠️",
            "high": "🚨",
            "emergency": "🆘"
        }
        
        emoji = urgency_emoji.get(request.urgency.lower(), "📝")
        
        return f"""Alright, let me make sure I got everything right:

{emoji} **Issue**: {request.issue_type.title()}
📍 **Location**: {request.location}
⏰ **Urgency**: {request.urgency.upper()}
📋 **Details**: {request.description}

Look good? Type 'yes' to send this to maintenance, or 'no' if you want to change anything."""
    
    @observe(as_type="span", name="submit_maintenance_request")
    async def submit_request(self, request: MaintenanceRequest) -> EmailResult:
        """
        Submit maintenance request via email.
        
        Args:
            request: MaintenanceRequest to submit
            
        Returns:
            EmailResult with submission status
        """
        try:
            result = await self.email_router.send_maintenance_request(request)
            
            if result.success:
                logger.info(f"Maintenance request submitted successfully for tenant {request.tenant_id}")
            else:
                logger.error(f"Failed to submit maintenance request for tenant {request.tenant_id}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error submitting maintenance request: {e}")
            return EmailResult(
                success=False,
                message="Failed to submit maintenance request",
                error=str(e)
            )
    
    def format_success_message(self, result: EmailResult) -> str:
        """
        Format success message after maintenance request submission.
        
        Args:
            result: EmailResult from submission
            
        Returns:
            Formatted message
        """
        if result.success:
            # Check if it was simulated
            if "simulated" in result.message.lower():
                return "✅ Got it! I've logged your maintenance request. (Note: Email service not configured - this is a simulation. In production, the maintenance team would receive an email.)"
            else:
                return "✅ Done! I've sent your request to the maintenance team. They'll get on it as soon as they can. You should hear back from them soon!"
        else:
            return f"Oops, something went wrong on my end: {result.message}. Could you try reaching out to maintenance directly? Or give it another shot in a bit."
