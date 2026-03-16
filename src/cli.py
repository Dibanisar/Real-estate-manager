"""Simple CLI interface for testing the chatbot."""

import asyncio
import os
from datetime import datetime

from dotenv import load_dotenv

from src.api.fake_customer_api import FakeCustomerAPI
from src.email_service.email_router import EmailRouter
from src.agents.intent_recognizer import IntentRecognizerAgent
from src.agents.customer_agent import CustomerDataAgent
from src.agents.complaint_agent import ComplaintAgent
from src.agents.maintenance_agent import MaintenanceAgent
from src.models.base import ConversationState, Message, IntentType
from config.logging_config import setup_logging

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logging()


class SimpleChatbot:
    """Simple chatbot for testing without full LangGraph orchestration."""
    
    def __init__(self, tenant_id: str):
        """Initialize chatbot with tenant ID."""
        self.tenant_id = tenant_id
        self.session_id = f"session_{datetime.now().timestamp()}"
        
        # Initialize components
        self.api_client = FakeCustomerAPI()
        self.email_router = EmailRouter()
        self.intent_recognizer = IntentRecognizerAgent()
        self.customer_agent = CustomerDataAgent(self.api_client)
        self.complaint_agent = ComplaintAgent(self.email_router)
        self.maintenance_agent = MaintenanceAgent(self.email_router)
        
        # Initialize state
        self.state = ConversationState(
            tenant_id=tenant_id,
            session_id=self.session_id,
            messages=[],
            collected_data={}
        )
    
    async def process_message(self, user_message: str) -> str:
        """
        Process user message and return response.
        
        Args:
            user_message: User's input message
            
        Returns:
            Bot's response
        """
        # Add user message to history
        self.state.messages.append(Message(role="user", content=user_message))
        
        # Classify intent
        intent = await self.intent_recognizer.classify_intent(
            user_message,
            self.state.messages
        )
        self.state.current_intent = intent
        
        # Route to appropriate handler
        if intent.type == IntentType.PERSONAL_DATA:
            response = await self._handle_personal_data()
        elif intent.type == IntentType.COMPLAINT:
            response = await self._handle_complaint(user_message)
        elif intent.type == IntentType.MAINTENANCE_REQUEST:
            response = await self._handle_maintenance(user_message)
        elif intent.type == IntentType.CLARIFICATION_NEEDED:
            response = "I'm not sure I understand. Could you please clarify? You can ask about:\n- Lease rules and policies\n- Your personal lease information\n- Submit a complaint\n- Request maintenance"
        else:
            response = "I understand you have a question about the lease. (Note: Lease retrieval requires ChromaDB setup - run: python scripts/load_lease_chromadb.py)"
        
        # Add bot response to history
        self.state.messages.append(Message(role="assistant", content=response))
        
        return response
    
    async def _handle_personal_data(self) -> str:
        """Handle personal data request."""
        data = await self.customer_agent.get_tenant_data(self.tenant_id)
        return self.customer_agent.format_data_response(data)
    
    async def _handle_complaint(self, user_message: str) -> str:
        """Handle complaint submission flow with LLM-based extraction."""
        # Initialize complaint data if not exists
        if "complaint" not in self.state.collected_data:
            self.state.collected_data["complaint"] = {}
        
        # Check if we're confirming
        if user_message.lower() in ["yes", "y", "confirm"]:
            complaint = self.complaint_agent.collect_complaint_details(self.state)
            if complaint:
                result = await self.complaint_agent.submit_complaint(complaint)
                # Clear collected data
                self.state.collected_data.pop("complaint", None)
                return self.complaint_agent.format_success_message(result)
        
        if user_message.lower() in ["no", "n", "cancel"]:
            self.state.collected_data.pop("complaint", None)
            return "Complaint submission cancelled."
        
        # Use LLM to extract information from message
        extracted = await self.complaint_agent.extract_complaint_data(user_message, self.state)
        
        # Update collected data with extracted information
        if extracted:
            self.state.collected_data["complaint"].update(extracted)
        
        # Check if we have all details
        complaint = self.complaint_agent.collect_complaint_details(self.state)
        if complaint:
            return self.complaint_agent.confirm_submission(complaint)
        
        # Ask next question
        return self.complaint_agent.get_next_question(self.state)
    
    async def _handle_maintenance(self, user_message: str) -> str:
        """Handle maintenance request flow with LLM-based extraction."""
        # Initialize maintenance data if not exists
        if "maintenance" not in self.state.collected_data:
            self.state.collected_data["maintenance"] = {}
        
        # Check if we're confirming
        if user_message.lower() in ["yes", "y", "confirm"]:
            request = self.maintenance_agent.collect_maintenance_details(self.state)
            if request:
                result = await self.maintenance_agent.submit_request(request)
                # Clear collected data
                self.state.collected_data.pop("maintenance", None)
                return self.maintenance_agent.format_success_message(result)
        
        if user_message.lower() in ["no", "n", "cancel"]:
            self.state.collected_data.pop("maintenance", None)
            return "Maintenance request cancelled."
        
        # Use LLM to extract information from message
        extracted = await self.maintenance_agent.extract_maintenance_data(user_message, self.state)
        
        # Update collected data with extracted information
        if extracted:
            self.state.collected_data["maintenance"].update(extracted)


async def main():
    """Main CLI loop."""
    print("=" * 60)
    print("Real Estate Management Chatbot - CLI Interface")
    print("=" * 60)
    print()
    
    # Get tenant ID
    tenant_id = input("Enter your tenant ID (e.g., T001): ").strip()
    if not tenant_id:
        tenant_id = "T001"
    
    print(f"\nWelcome, Tenant {tenant_id}!")
    print("Type 'quit' or 'exit' to end the conversation.")
    print("=" * 60)
    print()
    
    # Initialize chatbot
    chatbot = SimpleChatbot(tenant_id)
    
    # Chat loop
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["quit", "exit", "bye"]:
                print("\nThank you for using the Real Estate Management Chatbot!")
                break
            
            # Process message
            response = await chatbot.process_message(user_input)
            print(f"\nBot: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")
            logger.error(f"Error in chat loop: {e}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(main())
