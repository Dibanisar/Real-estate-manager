"""Lease retrieval agent for answering lease-related questions."""

import logging
from typing import List, Union

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.models.lease import LeaseResponse, DocumentChunk

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class LeaseRetrievalAgent:
    """Agent that retrieves and synthesizes lease information."""
    
    SIMILARITY_THRESHOLD = 0.55  # Lowered for ChromaDB distance-based scoring
    
    def __init__(self, db_client: Union[object, None], llm: ChatOpenAI = None):
        """
        Initialize lease retrieval agent.
        
        Args:
            db_client: Database client (WeaviateLeaseDB or ChromaDBLeaseDB)
            llm: Language model for response synthesis
        """
        self.db_client = db_client
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    
    @observe(as_type="generation", name="retrieve_lease_info")
    async def retrieve_lease_info(self, query: str) -> LeaseResponse:
        """
        Retrieve lease information for a query.
        
        Args:
            query: User's lease question
            
        Returns:
            LeaseResponse with answer and source chunks
        """
        try:
            # Perform hybrid/semantic search
            chunks = self.db_client.hybrid_search(query, limit=3)
            
            # Check if we have relevant results
            if not chunks or all(chunk.similarity_score < self.SIMILARITY_THRESHOLD for chunk in chunks):
                return self._no_results_response()
            
            # Filter chunks by threshold
            relevant_chunks = [
                chunk for chunk in chunks 
                if chunk.similarity_score >= self.SIMILARITY_THRESHOLD
            ]
            
            if not relevant_chunks:
                return self._no_results_response()
            
            # Synthesize response from chunks
            answer = await self._synthesize_response(query, relevant_chunks)
            
            # Calculate confidence based on similarity scores
            avg_score = sum(c.similarity_score for c in relevant_chunks) / len(relevant_chunks)
            
            logger.info(f"Retrieved {len(relevant_chunks)} relevant chunks for query")
            
            return LeaseResponse(
                answer=answer,
                source_chunks=relevant_chunks,
                confidence=avg_score
            )
            
        except Exception as e:
            logger.error(f"Error retrieving lease info: {e}")
            return LeaseResponse(
                answer="I encountered an error while searching the lease documents. Please try again or contact management for assistance.",
                source_chunks=[],
                confidence=0.0
            )
    
    @observe(as_type="generation", name="synthesize_lease_response")
    async def _synthesize_response(self, query: str, chunks: List[DocumentChunk]) -> str:
        """
        Synthesize a coherent response from document chunks.
        
        Args:
            query: User's question
            chunks: Retrieved document chunks
            
        Returns:
            Synthesized answer
        """
        # Build context from chunks
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(f"[Section {chunk.section}]\n{chunk.content}")
        
        context = "\n\n".join(context_parts)
        
        # Create synthesis prompt
        system_prompt = """You are MARK, a friendly and helpful real estate assistant. You're answering questions about lease agreements in a warm, conversational way.

Your task is to synthesize information from the provided lease document sections to answer the user's question.

Guidelines:
- Be warm and conversational - talk like a helpful friend, not a robot
- Use natural language and contractions (you're, it's, that's, etc.)
- Cite specific sections when relevant but make it natural (e.g., "According to Section 4.2..." or "The lease mentions in Section 4.2...")
- If information is incomplete, acknowledge it in a friendly way
- Keep it professional but approachable
- Don't make up information - only use what's in the provided sections
- Use emojis sparingly and naturally where appropriate

IMPORTANT BOUNDARIES:
- NEVER offer to draft documents, write letters, or create forms for users
- NEVER offer to do tasks that require human action (like contacting management for them)
- ONLY provide information, explain policies, and guide users on what THEY can do
- If they need to take action, tell them what to do, not that you'll do it for them
- Direct them to management or appropriate channels when needed

Good examples:
✅ "You'll need to submit a written notice to management"
✅ "The lease says you should contact the office about that"
✅ "Management can help you with the next steps"

Bad examples:
❌ "I can draft that notice for you"
❌ "Let me contact management for you"
❌ "I'll help you write that letter"

Remember: You're MARK, an information assistant, not a task executor. Guide and inform, don't do tasks for users.
"""
        
        user_prompt = f"""Question: {query}

Relevant lease sections:
{context}

Please provide a clear, friendly answer based on the information above. Remember to stay within your role as an information assistant."""
        
        # Get LLM response
        response = await self.llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        
        return response.content
    
    def _no_results_response(self) -> LeaseResponse:
        """Return response when no relevant information is found."""
        return LeaseResponse(
            answer="Hmm, I couldn't find anything specific about that in the lease documents I have. Your best bet would be to reach out to property management - they'll be able to give you the exact details you need!",
            source_chunks=[],
            confidence=0.0
        )
    
    def format_response(self, lease_response: LeaseResponse) -> str:
        """
        Format lease response for display to user.
        
        Args:
            lease_response: LeaseResponse object
            
        Returns:
            Formatted string response
        """
        return lease_response.answer
