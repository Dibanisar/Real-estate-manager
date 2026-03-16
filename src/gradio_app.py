"""Gradio web interface for the Real Estate Chatbot."""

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


async def chat(message: str, history: list, tenant_id: str):
    """Process chat message."""
    if not tenant_id:
        return "Please enter your Tenant ID first."
    
    session = get_or_create_session(tenant_id)
    response = await session.process_message(message)
    return response


def create_interface():
    """Create Gradio interface."""
    with gr.Blocks(title="Real Estate Chatbot") as demo:
        gr.Markdown(
            """
            # 🏠 Real Estate Management Chatbot
            
            Welcome! I can help you with:
            - 📋 Personal lease information (dates, payments, debit orders)
            - 📝 Filing complaints
            - 🔧 Requesting maintenance
            
            **Note:** Lease Q&A requires ChromaDB setup. Currently available: Personal data, Complaints, Maintenance.
            
            To enable Lease Q&A, run: python scripts/load_lease_chromadb.py "data/your_lease.pdf"
            """
        )
        
        with gr.Row():
            with gr.Column(scale=1):
                tenant_id_input = gr.Textbox(
                    label="Tenant ID",
                    placeholder="Enter your tenant ID (e.g., T001)",
                    value="T001"
                )
                
                gr.Markdown(
                    """
                    ### Available Tenant IDs:
                    - T001 to T012
                    
                    ### Try These:
                    - "When does my lease end?"
                    - "I want to file a complaint"
                    - "My sink is leaking"
                    """
                )
            
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(
                    label="Chat",
                    height=500
                )
                
                with gr.Row():
                    msg = gr.Textbox(
                        label="Message",
                        placeholder="Type your message here...",
                        scale=4
                    )
                    submit_btn = gr.Button("Send", scale=1, variant="primary")
                
                clear_btn = gr.Button("Clear Chat")
        
        # Handle message submission
        async def respond(message, chat_history, tenant_id):
            if not message.strip():
                return chat_history, ""
            
            # Get bot response
            bot_response = await chat(message, chat_history, tenant_id)
            
            # Add both messages to history
            chat_history.append((message, bot_response))
            
            return chat_history, ""
        
        # Connect events
        msg.submit(respond, [msg, chatbot, tenant_id_input], [chatbot, msg])
        submit_btn.click(respond, [msg, chatbot, tenant_id_input], [chatbot, msg])
        clear_btn.click(lambda: [], None, chatbot)
    
    return demo


def main():
    """Launch Gradio app."""
    print("=" * 60)
    print("Starting Real Estate Chatbot - Gradio Interface")
    print("=" * 60)
    print()
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not found in .env file")
        print("   Run: python setup_api_key.py")
        print()
    
    demo = create_interface()
    
    print("🚀 Launching Gradio interface...")
    print("   Open your browser to the URL shown below")
    print()
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        inbrowser=True
    )


if __name__ == "__main__":
    main()
