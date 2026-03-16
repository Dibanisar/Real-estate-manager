"""Working Gradio interface for Real Estate Chatbot."""

import asyncio
import os
from datetime import datetime, timedelta

import gradio as gr
from dotenv import load_dotenv

from src.api.fake_customer_api import FakeCustomerAPI
from src.email_service.email_router import EmailRouter
from src.agents.domain_classifier import DomainClassifier, Domain
from src.agents.conversational_agent import ConversationalAgent
from src.agents.intent_recognizer import IntentRecognizerAgent
from src.agents.customer_agent import CustomerDataAgent
from src.agents.complaint_agent import ComplaintAgent
from src.agents.maintenance_agent import MaintenanceAgent
from src.agents.lease_agent import LeaseRetrievalAgent
from src.agents.reviewer_node import ReviewerNode
from src.agents.corrector_node import CorrectorNode
from src.database.chromadb_client import ChromaDBLeaseDB
from src.models.base import ConversationState, Message, IntentType
from config.logging_config import setup_logging
from src.observability import (
    langfuse_manager,
    get_langfuse_client,
    is_tracing_enabled,
    flush_traces,
    observe
)

load_dotenv()
logger = setup_logging()

# Session timeout configuration
SESSION_TIMEOUT_MINUTES = 2


# Initialize ChromaDB client (global)
chroma_client = None
try:
    chroma_client = ChromaDBLeaseDB(persist_directory="./chroma_db")
    chroma_client.create_collection()
    logger.info("✅ ChromaDB initialized successfully")
except Exception as e:
    logger.warning(f"ChromaDB not available: {e}")
    logger.warning("Lease Q&A will be disabled. Run: python scripts/load_lease_chromadb.py data/your_lease.pdf")


class ChatbotSession:
    """Manages a chatbot session with automatic timeout."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.session_id = f"session_{datetime.now().timestamp()}"
        self.last_activity = datetime.now()
        
        self.api_client = FakeCustomerAPI()
        self.email_router = EmailRouter()
        self.domain_classifier = DomainClassifier()
        self.conversational_agent = ConversationalAgent()
        self.intent_recognizer = IntentRecognizerAgent()
        self.customer_agent = CustomerDataAgent(self.api_client)
        self.complaint_agent = ComplaintAgent(self.email_router)
        self.maintenance_agent = MaintenanceAgent(self.email_router)
        
        # Quality control nodes
        self.reviewer = ReviewerNode()
        self.corrector = CorrectorNode()
        
        # Initialize lease agent if ChromaDB is available
        self.lease_agent = None
        if chroma_client:
            self.lease_agent = LeaseRetrievalAgent(chroma_client)
        
        self.state = ConversationState(
            tenant_id=tenant_id,
            session_id=self.session_id,
            messages=[],
            collected_data={}
        )
    
    def is_expired(self) -> bool:
        """Check if session has expired."""
        timeout = timedelta(minutes=SESSION_TIMEOUT_MINUTES)
        return datetime.now() - self.last_activity > timeout
    
    def reset_session(self):
        """Reset session state and clear history."""
        logger.info(f"Resetting session for tenant {self.tenant_id}")
        self.session_id = f"session_{datetime.now().timestamp()}"
        self.last_activity = datetime.now()
        self.state = ConversationState(
            tenant_id=self.tenant_id,
            session_id=self.session_id,
            messages=[],
            collected_data={}
        )
    
    def update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = datetime.now()
    
    @observe(as_type="generation", name="process_message")
    async def process_message(self, user_message: str) -> str:
        # Check if session has expired
        if self.is_expired():
            self.reset_session()
            logger.info("Session expired - history cleared")
            return "⏱️ Your session timed out after 2 minutes of inactivity. I've cleared our conversation history to keep things fresh!\n\n" + get_greeting_message()
        
        # Update activity timestamp
        self.update_activity()
        
        self.state.messages.append(Message(role="user", content=user_message))
        
        # STEP 1: Domain Classification - Check if query is real estate related
        domain = await self.domain_classifier.classify_domain(
            user_message,
            self.state.messages
        )
        
        # If off-topic, handle with conversational agent
        if domain == Domain.OFF_TOPIC:
            response = await self.conversational_agent.respond(
                user_message,
                self.state.messages
            )
            self.state.messages.append(Message(role="assistant", content=response))
            return response
        
        # STEP 2: Real Estate Domain - Proceed with intent recognition
        # Determine current active intent
        active_intent = None
        if "complaint" in self.state.collected_data and self.state.collected_data["complaint"]:
            active_intent = IntentType.COMPLAINT
        elif "maintenance" in self.state.collected_data and self.state.collected_data["maintenance"]:
            active_intent = IntentType.MAINTENANCE_REQUEST
        
        # ALWAYS classify intent with context awareness
        # The classifier will check similarity to current intent if one exists
        current_intent = await self.intent_recognizer.classify_intent(
            user_message,
            self.state.messages,
            current_intent=active_intent
        )
        
        # Check if user is switching topics
        is_switching = False
        if active_intent and current_intent.type != active_intent:
            # User classified into different intent with high confidence
            if current_intent.confidence > 0.75:
                is_switching = True
                logger.info(f"User switching from {active_intent} to {current_intent.type}")
        
        if is_switching:
            # Clear old flow and start new one
            if "complaint" in self.state.collected_data:
                self.state.collected_data.pop("complaint", None)
            if "maintenance" in self.state.collected_data:
                self.state.collected_data.pop("maintenance", None)
            
            self.state.current_intent = current_intent
            response = await self._route_to_intent(current_intent, user_message)
        elif active_intent:
            # Continue current flow
            if active_intent == IntentType.COMPLAINT:
                response = await self._handle_complaint(user_message)
            else:
                response = await self._handle_maintenance(user_message)
        else:
            # No active flow - route based on intent
            self.state.current_intent = current_intent
            response = await self._route_to_intent(current_intent, user_message)
        
        self.state.messages.append(Message(role="assistant", content=response))
        return response
    
    async def _route_to_intent(self, intent, user_message: str) -> str:
        """Route message to appropriate handler based on intent."""
        if intent.type == IntentType.PERSONAL_DATA:
            return await self._handle_personal_data()
        elif intent.type == IntentType.COMPLAINT:
            return await self._handle_complaint(user_message)
        elif intent.type == IntentType.MAINTENANCE_REQUEST:
            return await self._handle_maintenance(user_message)
        elif intent.type == IntentType.LEASE_QUESTION:
            return await self._handle_lease_question(user_message)
        elif intent.type == IntentType.CLARIFICATION_NEEDED:
            return "I'm not quite sure what you need. I can help you with:\n• Lease questions - Ask about rules and policies\n• Personal info - Check your account details\n• Complaints - Report issues to management\n• Maintenance - Request repairs\n\nWhat would you like to know about?"
        else:
            return "I'm here to help! You can ask about your lease, file complaints, or request maintenance."
    
    async def _handle_personal_data(self) -> str:
        """Handle personal data requests with review and correction."""
        # Get tenant data
        data = await self.customer_agent.get_tenant_data(self.tenant_id)
        initial_response = self.customer_agent.format_data_response(data)
        
        # Review the response
        review_result = await self.reviewer.review_response(
            initial_response,
            "tenant personal data request",
            data
        )
        
        # If review fails, attempt correction
        if not review_result.passed:
            logger.info(f"Personal data response failed review: {review_result.fail_reason}")
            
            corrected_response = await self.corrector.correct_response(
                initial_response,
                review_result,
                "tenant personal data request",
                data
            )
            
            return corrected_response
        
        return initial_response
    
    async def _handle_lease_question(self, user_message: str) -> str:
        """Handle lease agreement questions using ChromaDB with review and correction."""
        if not self.lease_agent:
            return "⚠️ I'd love to help with that, but the lease database isn't set up yet.\n\nTo enable lease Q&A, run:\npython scripts/load_lease_chromadb.py data/your_lease.pdf"
        
        try:
            # Get lease information
            lease_response = await self.lease_agent.retrieve_lease_info(user_message)
            initial_response = self.lease_agent.format_response(lease_response)
            
            # Prepare source data for review
            source_sections = [chunk.content for chunk in lease_response.source_chunks]
            
            # Review the response
            review_result = await self.reviewer.review_response(
                initial_response,
                user_message,
                source_sections
            )
            
            # If review fails, attempt correction
            if not review_result.passed:
                logger.info(f"Lease response failed review: {review_result.fail_reason}")
                
                corrected_response = await self.corrector.correct_response(
                    initial_response,
                    review_result,
                    user_message,
                    source_sections
                )
                
                return corrected_response
            
            return initial_response
            
        except Exception as e:
            logger.error(f"Lease query error: {e}")
            return f"Oops, I ran into a problem searching the lease documents. Mind trying that again? If it keeps happening, let management know."
    
    async def _handle_complaint(self, user_message: str) -> str:
        if "complaint" not in self.state.collected_data:
            self.state.collected_data["complaint"] = {}
        
        if user_message.lower() in ["yes", "y", "confirm"]:
            complaint = self.complaint_agent.collect_complaint_details(self.state)
            if complaint:
                result = await self.complaint_agent.submit_complaint(complaint)
                self.state.collected_data.pop("complaint", None)
                return self.complaint_agent.format_success_message(result)
        
        if user_message.lower() in ["no", "n", "cancel"]:
            self.state.collected_data.pop("complaint", None)
            return "Complaint cancelled."
        
        extracted = await self.complaint_agent.extract_complaint_data(user_message, self.state)
        if extracted:
            self.state.collected_data["complaint"].update(extracted)
        
        complaint = self.complaint_agent.collect_complaint_details(self.state)
        if complaint:
            return self.complaint_agent.confirm_submission(complaint)
        
        return self.complaint_agent.get_next_question(self.state)
    
    async def _handle_maintenance(self, user_message: str) -> str:
        if "maintenance" not in self.state.collected_data:
            self.state.collected_data["maintenance"] = {}
        
        if user_message.lower() in ["yes", "y", "confirm"]:
            request = self.maintenance_agent.collect_maintenance_details(self.state)
            if request:
                result = await self.maintenance_agent.submit_request(request)
                self.state.collected_data.pop("maintenance", None)
                return self.maintenance_agent.format_success_message(result)
        
        if user_message.lower() in ["no", "n", "cancel"]:
            self.state.collected_data.pop("maintenance", None)
            return "Maintenance request cancelled."
        
        extracted = await self.maintenance_agent.extract_maintenance_data(user_message, self.state)
        if extracted:
            self.state.collected_data["maintenance"].update(extracted)
        
        request = self.maintenance_agent.collect_maintenance_details(self.state)
        if request:
            return self.maintenance_agent.confirm_submission(request)
        
        return self.maintenance_agent.get_next_question(self.state)


sessions = {}


def get_greeting_message() -> str:
    """Get MARK's greeting message."""
    return """👋 Hey there! I'm MARK, your Real Estate Management Assistant.

I'm here to make your life easier! Here's what I can help with:

📋 **Lease questions** - Wondering about the rules? Ask away!
👤 **Your account** - Check lease dates, payments, all that good stuff
📢 **Complaints** - Got an issue? I'll make sure it gets to the right people
🔧 **Maintenance** - Something broken? Let's get it fixed

💡 **Quick tip:** Sessions reset after 2 minutes of inactivity to keep things fresh!

So, what can I help you with today? 😊"""


def get_session(tenant_id: str) -> ChatbotSession:
    if tenant_id not in sessions:
        sessions[tenant_id] = ChatbotSession(tenant_id)
    return sessions[tenant_id]


def chat(message: str, history: list, tenant_id: str):
    """Process chat message - returns updated history in correct format."""
    if not tenant_id:
        # Return in the format Gradio 6.x expects
        return history + [{"role": "user", "content": message}, {"role": "assistant", "content": "⚠️ Please enter your Tenant ID first."}]
    
    if not message.strip():
        return history
    
    try:
        session = get_session(tenant_id)
        response = asyncio.run(session.process_message(message))
        
        # Flush Langfuse traces after each message
        if is_tracing_enabled():
            flush_traces()
        
        # Return in Gradio 6.x format: list of dicts with role and content
        return history + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": response}
        ]
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return history + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": f"❌ Error: {str(e)}"}
        ]


def load_chatbot_with_greeting():
    """Load chatbot with MARK's greeting message."""
    return [{"role": "assistant", "content": get_greeting_message()}]


# Create Gradio interface
with gr.Blocks(title="MARK - Real Estate Assistant") as app:
    gr.Markdown("# 🏠 MARK - Real Estate Management Assistant")
    gr.Markdown("Your friendly AI assistant for lease questions, complaints, and maintenance requests")
    
    with gr.Row():
        with gr.Column(scale=1):
            tenant_id = gr.Textbox(
                label="Tenant ID",
                value="T001",
                placeholder="e.g., T001"
            )
            gr.Markdown("""
            **Available IDs:** T001-T012
            
            **Try asking:**
            - When does my lease end?
            - What is the pet policy?
            - I want to file a complaint
            - My sink is leaking
            """)
        
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(
                label="Chat with MARK",
                height=500,
                value=load_chatbot_with_greeting()  # Load with greeting
            )
            
            with gr.Row():
                msg = gr.Textbox(
                    label="Your message",
                    placeholder="Type here...",
                    scale=4,
                    lines=1
                )
                send = gr.Button("Send", scale=1, variant="primary")
            
            clear = gr.Button("Clear Chat")
    
    # Event handlers
    msg.submit(chat, [msg, chatbot, tenant_id], chatbot).then(
        lambda: "", None, msg
    )
    send.click(chat, [msg, chatbot, tenant_id], chatbot).then(
        lambda: "", None, msg
    )
    clear.click(lambda: load_chatbot_with_greeting(), None, chatbot)  # Restore greeting on clear


if __name__ == "__main__":
    print("=" * 60)
    print("🏠 MARK - Real Estate Assistant")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key and not api_key.startswith("your_"):
        print("✅ OpenAI API key configured")
    else:
        print("⚠️  Run: python setup_api_key.py")
    
    if chroma_client:
        print("✅ ChromaDB lease database ready")
    else:
        print("⚠️  Lease Q&A disabled - run: python scripts/load_lease_chromadb.py data/your_lease.pdf")
    
    if is_tracing_enabled():
        print("✅ Langfuse tracing enabled")
        print(f"   Dashboard: {os.getenv('LANGFUSE_BASE_URL', 'https://cloud.langfuse.com')}")
    else:
        print("⚠️  Langfuse tracing disabled - configure in .env")
    
    print("\n🚀 Starting at http://127.0.0.1:7861")
    print("=" * 60)
    
    app.launch(
        server_name="127.0.0.1",
        server_port=7861,
        inbrowser=True,
        show_error=True
    )
