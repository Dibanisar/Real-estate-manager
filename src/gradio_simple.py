"""Simple Gradio web interface for the Real Estate Chatbot."""

import asyncio
import os
from datetime import datetime

import gradio as gr
from dotenv import load_dotenv

from src.api.fake_customer_api import FakeCustomerAPI
from src.email_service.email_router import EmailRouter
from src.agents.intent_recognizer import IntentRecognizerAgent
from src.agents.customer_agent import CustomerDataAgent
from src.agents.complaint_agent import ComplaintAgent
from src.agents.maintenance_agent import MaintenanceAgent
from src.models.base import ConversationState, Message, IntentType
from config.logging_config import setup_logging

# Load environment
load_dotenv()
logger = setup_logging()


class ChatbotSession:
    """Manages a chatbot session."""
    
    def __init__(self, tenant_id: str):
        """Initialize chatbot session."""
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
        """Process user message and return response."""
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
            response = "I'm not sure I understand. Could you please clarify? You can:\n\n• Ask about your personal lease information\n• Submit a complaint\n• Request maintenance"
        else:
            response = "I understand you have a question about the lease. (Note: Lease Q&A requires ChromaDB setup. For now, I can help with personal data, complaints, and maintenance requests.)"
        
        # Add bot response to history
        self.state.messages.append(Message(role="assistant", content=response))
        
        return response
    
    async def _handle_personal_data(self) -> str:
        """Handle personal data request."""
        data = await self.customer_agent.get_tenant_data(self.tenant_id)
        return self.customer_agent.format_data_response(data)
    
    async def _handle_complaint(self, user_message: str) -> str:
        """Handle complaint submission flow."""
        if "complaint" not in self.state.collected_data:
            self.state.collected_data["complaint"] = {}
        
        # Check if confirming
        if user_message.lower() in ["yes", "y", "confirm"]:
            complaint = self.complaint_agent.collect_complaint_details(self.state)
            if complaint:
                result = await self.complaint_agent.submit_complaint(complaint)
                self.state.collected_data.pop("complaint", None)
                return self.complaint_agent.format_success_message(result)
        
        if user_message.lower() in ["no", "n", "cancel"]:
            self.state.collected_data.pop("complaint", None)
            return "Complaint submission cancelled."
        
        # Use LLM to extract information
        extracted = await self.complaint_agent.extract_complaint_data(user_message, self.state)
        
        if extracted:
            self.state.collected_data["complaint"].update(extracted)
        
        # Check if we have all details
        complaint = self.complaint_agent.collect_complaint_details(self.state)
        if complaint:
            return self.complaint_agent.confirm_submission(complaint)
        
        return self.complaint_agent.get_next_question(self.state)
    
    async def _handle_maintenance(self, user_message: str) -> str:
        """Handle maintenance request flow."""
        if "maintenance" not in self.state.collected_data:
            self.state.collected_data["maintenance"] = {}
        
        # Check if confirming
        if user_message.lower() in ["yes", "y", "confirm"]:
            request = self.maintenance_agent.collect_maintenance_details(self.state)
            if request:
                result = await self.maintenance_agent.submit_request(request)
                self.state.collected_data.pop("maintenance", None)
                return self.maintenance_agent.format_success_message(result)
        
        if user_message.lower() in ["no", "n", "cancel"]:
            self.state.collected_data.pop("maintenance", None)
            return "Maintenance request cancelled."
        
        # Use LLM to extract information
        extracted = await self.maintenance_agent.extract_maintenance_data(user_message, self.state)
        
        if extracted:
            self.state.collected_data["maintenance"].update(extracted)
        
        # Check if we have all details
        request = self.maintenance_agent.collect_maintenance_details(self.state)
        if request:
            return self.maintenance_agent.confirm_submission(request)
        
        return self.maintenance_agent.get_next_question(self.state)


# Global session storage
sessions = {}


def get_or_create_session(tenant_id: str) -> ChatbotSession:
    """Get or create a chatbot session."""
    if tenant_id not in sessions:
        sessions[tenant_id] = ChatbotSession(tenant_id)
    return sessions[tenant_id]


def chat_sync(message: str, history: list, tenant_id: str):
    """Synchronous wrapper for chat."""
    if not tenant_id:
        history.append((message, "Please enter your Tenant ID first."))
        return history
    
    try:
        session = get_or_create_session(tenant_id)
        response = asyncio.run(session.process_message(message))
        history.append((message, response))
        return history
    except Exception as e:
        logger.error(f"Error in chat: {e}", exc_info=True)
        history.append((message, f"Error: {str(e)}"))
        return history


# Create interface
with gr.Blocks(title="Real Estate Chatbot") as demo:
    gr.Markdown(
        """
        # 🏠 Real Estate Management Chatbot
        
        Welcome! I can help you with:
        - 📋 Personal lease information (dates, payments, debit orders)
        - 📝 Filing complaints
        - 🔧 Requesting maintenance
        """
    )
    
    with gr.Row():
        with gr.Column(scale=1):
            tenant_id = gr.Textbox(
                label="Tenant ID",
                placeholder="e.g., T001",
                value="T001"
            )
            
            gr.Markdown(
                """
                ### Available IDs:
                T001 to T012
                
                ### Try:
                - "When does my lease end?"
                - "I want to file a complaint"
                - "My sink is leaking"
                """
            )
        
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(height=500)
            msg = gr.Textbox(label="Message", placeholder="Type here...")
            clear = gr.Button("Clear")
    
    msg.submit(chat_sync, [msg, chatbot, tenant_id], [chatbot]).then(
        lambda: "", None, msg
    )
    clear.click(lambda: [], None, chatbot)


if __name__ == "__main__":
    print("=" * 60)
    print("Real Estate Chatbot - Gradio Interface")
    print("=" * 60)
    print()
    
    # Check API key
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key.startswith("your_"):
        print("⚠️  WARNING: OpenAI API key not configured!")
        print("   Run: python setup_api_key.py")
        print()
    else:
        print("✅ OpenAI API key found")
        print()
    
    print("🚀 Starting Gradio interface...")
    print("   The browser will open automatically")
    print()
    
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        inbrowser=True
    )
