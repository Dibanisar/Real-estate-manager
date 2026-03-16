"""LangGraph orchestrator for multi-agent chatbot."""

import logging
from typing import Annotated, Literal
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from src.agents import (
    IntentRecognizerAgent,
    LeaseRetrievalAgent,
    CustomerDataAgent,
    ComplaintAgent,
    MaintenanceAgent,
    ReviewerNode,
    CorrectorNode
)
from src.api.fake_customer_api import FakeCustomerAPI
from src.database.weaviate_client import WeaviateLeaseDB
from src.email_service.email_router import EmailRouter
from src.models.base import Message, IntentType

logger = logging.getLogger(__name__)


class ChatbotState(TypedDict):
    """State for the chatbot graph."""
    messages: Annotated[list, add_messages]
    tenant_id: str
    session_id: str
    current_intent: str
    collected_data: dict
    current_response: str
    review_passed: bool
    correction_attempted: bool
    source_data: str


class ChatbotOrchestrator:
    """Orchestrates multi-agent chatbot using LangGraph."""
    
    def __init__(
        self,
        weaviate_client: WeaviateLeaseDB = None,
        api_client: FakeCustomerAPI = None,
        email_router: EmailRouter = None
    ):
        """
        Initialize orchestrator with all agents.
        
        Args:
            weaviate_client: Weaviate database client (optional)
            api_client: Customer API client
            email_router: Email router
        """
        # Initialize components
        self.api_client = api_client or FakeCustomerAPI()
        self.email_router = email_router or EmailRouter()
        self.weaviate_client = weaviate_client
        
        # Initialize agents
        self.intent_recognizer = IntentRecognizerAgent()
        self.customer_agent = CustomerDataAgent(self.api_client)
        self.complaint_agent = ComplaintAgent(self.email_router)
        self.maintenance_agent = MaintenanceAgent(self.email_router)
        self.reviewer = ReviewerNode()
        self.corrector = CorrectorNode()
        
        # Initialize lease agent only if Weaviate is available
        if self.weaviate_client:
            self.lease_agent = LeaseRetrievalAgent(self.weaviate_client)
        else:
            self.lease_agent = None
            logger.warning("Weaviate client not provided, lease Q&A will be unavailable")
        
        # Create graph
        self.graph = self.create_graph()
    
    def create_graph(self) -> StateGraph:
        """Create the LangGraph state machine."""
        # Define the graph
        workflow = StateGraph(ChatbotState)
        
        # Add nodes
        workflow.add_node("intent_recognizer", self.intent_recognizer_node)
        workflow.add_node("lease_agent", self.lease_agent_node)
        workflow.add_node("customer_agent", self.customer_agent_node)
        workflow.add_node("complaint_agent", self.complaint_agent_node)
        workflow.add_node("maintenance_agent", self.maintenance_agent_node)
        workflow.add_node("reviewer", self.reviewer_node)
        workflow.add_node("corrector", self.corrector_node)
        workflow.add_node("response_generation", self.response_generation_node)
        
        # Set entry point
        workflow.set_entry_point("intent_recognizer")
        
        # Add edges from intent recognizer to agents
        workflow.add_conditional_edges(
            "intent_recognizer",
            self.route_intent,
            {
                "lease_agent": "lease_agent",
                "customer_agent": "customer_agent",
                "complaint_agent": "complaint_agent",
                "maintenance_agent": "maintenance_agent",
                "end": END
            }
        )
        
        # All agents go to reviewer
        workflow.add_edge("lease_agent", "reviewer")
        workflow.add_edge("customer_agent", "reviewer")
        workflow.add_edge("complaint_agent", "reviewer")
        workflow.add_edge("maintenance_agent", "reviewer")
        
        # Reviewer decides: pass -> response, fail -> corrector
        workflow.add_conditional_edges(
            "reviewer",
            self.review_decision,
            {
                "response_generation": "response_generation",
                "corrector": "corrector"
            }
        )
        
        # Corrector goes to response generation
        workflow.add_edge("corrector", "response_generation")
        
        # Response generation ends
        workflow.add_edge("response_generation", END)
        
        return workflow.compile()
    
    async def intent_recognizer_node(self, state: ChatbotState) -> ChatbotState:
        """Intent recognition node."""
        logger.info("Intent recognizer node")
        
        # Get last user message
        user_message = state["messages"][-1]["content"]
        
        # Build conversation history
        history = [
            Message(role=msg["role"], content=msg["content"])
            for msg in state["messages"][:-1]
        ]
        
        # Classify intent
        intent = await self.intent_recognizer.classify_intent(user_message, history)
        
        state["current_intent"] = intent.type.value
        return state
    
    def route_intent(self, state: ChatbotState) -> str:
        """Route based on classified intent."""
        intent = state["current_intent"]
        
        routing = {
            IntentType.LEASE_QUESTION.value: "lease_agent",
            IntentType.PERSONAL_DATA.value: "customer_agent",
            IntentType.COMPLAINT.value: "complaint_agent",
            IntentType.MAINTENANCE_REQUEST.value: "maintenance_agent",
            IntentType.CLARIFICATION_NEEDED.value: "end"
        }
        
        route = routing.get(intent, "end")
        logger.info(f"Routing to: {route}")
        return route
    
    async def lease_agent_node(self, state: ChatbotState) -> ChatbotState:
        """Lease retrieval agent node."""
        logger.info("Lease agent node")
        
        if not self.lease_agent:
            state["current_response"] = "Lease Q&A is currently unavailable. Please contact management."
            state["source_data"] = ""
            return state
        
        user_message = state["messages"][-1]["content"]
        lease_response = await self.lease_agent.retrieve_lease_info(user_message)
        
        state["current_response"] = lease_response.answer
        state["source_data"] = str(lease_response.source_chunks)
        return state
    
    async def customer_agent_node(self, state: ChatbotState) -> ChatbotState:
        """Customer data agent node."""
        logger.info("Customer agent node")
        
        tenant_id = state["tenant_id"]
        data = await self.customer_agent.get_tenant_data(tenant_id)
        response = self.customer_agent.format_data_response(data)
        
        state["current_response"] = response
        state["source_data"] = str(data) if data else ""
        return state
    
    async def complaint_agent_node(self, state: ChatbotState) -> ChatbotState:
        """Complaint agent node."""
        logger.info("Complaint agent node")
        
        # Simplified: just acknowledge complaint
        state["current_response"] = "I understand you want to file a complaint. Please provide details and I'll help you submit it."
        state["source_data"] = ""
        return state
    
    async def maintenance_agent_node(self, state: ChatbotState) -> ChatbotState:
        """Maintenance agent node."""
        logger.info("Maintenance agent node")
        
        # Simplified: just acknowledge maintenance request
        state["current_response"] = "I understand you need maintenance. Please describe the issue and I'll help you submit a request."
        state["source_data"] = ""
        return state
    
    async def reviewer_node(self, state: ChatbotState) -> ChatbotState:
        """Reviewer node."""
        logger.info("Reviewer node")
        
        user_query = state["messages"][-1]["content"]
        response = state["current_response"]
        source_data = state.get("source_data", "")
        
        review_result = await self.reviewer.review_response(
            response,
            user_query,
            source_data
        )
        
        state["review_passed"] = review_result.passed
        
        if not review_result.passed:
            logger.info(f"Review failed: {review_result.fail_reason}")
        
        return state
    
    def review_decision(self, state: ChatbotState) -> str:
        """Decide whether to correct or generate response."""
        if state["review_passed"]:
            return "response_generation"
        
        # Only attempt correction once
        if state.get("correction_attempted", False):
            logger.warning("Correction already attempted, proceeding to response")
            return "response_generation"
        
        return "corrector"
    
    async def corrector_node(self, state: ChatbotState) -> ChatbotState:
        """Corrector node."""
        logger.info("Corrector node")
        
        user_query = state["messages"][-1]["content"]
        response = state["current_response"]
        source_data = state.get("source_data", "")
        
        # Re-review to get feedback
        review_result = await self.reviewer.review_response(
            response,
            user_query,
            source_data
        )
        
        # Correct response
        corrected = await self.corrector.correct_response(
            response,
            review_result,
            user_query,
            source_data
        )
        
        state["current_response"] = corrected
        state["correction_attempted"] = True
        state["review_passed"] = True  # Skip second review
        
        return state
    
    async def response_generation_node(self, state: ChatbotState) -> ChatbotState:
        """Response generation node."""
        logger.info("Response generation node")
        
        # Add response to messages
        state["messages"].append({
            "role": "assistant",
            "content": state["current_response"]
        })
        
        return state
    
    async def process_message(self, message: str, tenant_id: str, session_id: str) -> str:
        """
        Process a user message through the graph.
        
        Args:
            message: User's message
            tenant_id: Tenant identifier
            session_id: Session identifier
            
        Returns:
            Bot's response
        """
        # Initialize state
        initial_state = ChatbotState(
            messages=[{"role": "user", "content": message}],
            tenant_id=tenant_id,
            session_id=session_id,
            current_intent="",
            collected_data={},
            current_response="",
            review_passed=False,
            correction_attempted=False,
            source_data=""
        )
        
        # Run graph
        final_state = await self.graph.ainvoke(initial_state)
        
        # Return last assistant message
        for msg in reversed(final_state["messages"]):
            if msg["role"] == "assistant":
                return msg["content"]
        
        return "I'm sorry, I couldn't process your request."
