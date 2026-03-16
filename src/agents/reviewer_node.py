"""Reviewer node for validating response quality."""

import logging
from typing import Any

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.models.review import ReviewResult

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class ReviewerNode:
    """Node that validates response quality and correctness."""
    
    PASS_THRESHOLD = 0.7
    
    def __init__(self, llm: ChatOpenAI = None):
        """
        Initialize reviewer node.
        
        Args:
            llm: Language model for review
        """
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    @observe(as_type="generation", name="review_response")
    async def review_response(
        self, 
        response: str, 
        user_query: str,
        source_data: Any = None
    ) -> ReviewResult:
        """
        Review response quality and correctness.
        
        Args:
            response: Generated response to review
            user_query: Original user query
            source_data: Source data used to generate response
            
        Returns:
            ReviewResult with pass/fail decision and detailed feedback
        """
        try:
            # Create review prompt
            system_prompt = self._get_system_prompt()
            user_prompt = self._build_review_prompt(response, user_query, source_data)
            
            # Get LLM review
            review_response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            # Parse review result
            result = self._parse_review_response(review_response.content)
            
            logger.info(f"Review result: {'PASS' if result.passed else 'FAIL'} (confidence: {result.confidence})")
            
            return result
            
        except Exception as e:
            logger.error(f"Error during review: {e}")
            # On error, pass the response through (fail-open)
            return ReviewResult(
                passed=True,
                confidence=0.5,
                pass_reason=f"Review failed due to error, passing through: {str(e)}"
            )
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for review."""
        return """You are a quality assurance reviewer for a real estate chatbot.

Your task is to evaluate responses based on these criteria:

1. ACCURACY (0.0-1.0): Does the response match the source data? No fabricated information?
2. COMPLETENESS (0.0-1.0): Does it address all parts of the user's question?
3. RELEVANCE (0.0-1.0): Is the response relevant to the user's intent?
4. TONE (0.0-1.0): Is the tone professional and helpful?
5. NO_HALLUCINATION (0.0-1.0): Does it only include information from source data?

Respond in this exact format:

DECISION: PASS or FAIL
CONFIDENCE: <0.0-1.0>
ACCURACY: <0.0-1.0>
COMPLETENESS: <0.0-1.0>
RELEVANCE: <0.0-1.0>
TONE: <0.0-1.0>
NO_HALLUCINATION: <0.0-1.0>
REASON: <detailed explanation of decision>
ISSUES: <comma-separated list of specific issues, or "none">
SUGGESTIONS: <comma-separated list of improvements, or "none">

If PASS: Explain why the response meets quality standards.
If FAIL: Explain which criteria failed and why.
"""
    
    def _build_review_prompt(self, response: str, user_query: str, source_data: Any) -> str:
        """Build review prompt with context."""
        source_str = self._format_source_data(source_data)
        
        return f"""USER QUERY:
{user_query}

SOURCE DATA:
{source_str}

GENERATED RESPONSE:
{response}

Please review this response."""
    
    def _format_source_data(self, source_data: Any) -> str:
        """Format source data for review prompt."""
        if source_data is None:
            return "No source data provided"
        
        if isinstance(source_data, str):
            return source_data
        
        if isinstance(source_data, list):
            # Assume list of DocumentChunk or similar
            parts = []
            for i, item in enumerate(source_data, 1):
                if hasattr(item, 'content'):
                    parts.append(f"[Source {i}] {item.content}")
                else:
                    parts.append(f"[Source {i}] {str(item)}")
            return "\n\n".join(parts)
        
        if hasattr(source_data, '__dict__'):
            # Pydantic model or similar
            return str(source_data)
        
        return str(source_data)
    
    def _parse_review_response(self, response: str) -> ReviewResult:
        """Parse LLM review response into ReviewResult."""
        lines = response.strip().split("\n")
        
        decision = "PASS"
        confidence = 0.8
        criteria_scores = {}
        reason = ""
        issues = []
        suggestions = []
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("DECISION:"):
                decision = line.split(":", 1)[1].strip().upper()
            
            elif line.startswith("CONFIDENCE:"):
                try:
                    confidence = float(line.split(":", 1)[1].strip())
                except ValueError:
                    pass
            
            elif line.startswith("ACCURACY:"):
                try:
                    criteria_scores["accuracy"] = float(line.split(":", 1)[1].strip())
                except ValueError:
                    pass
            
            elif line.startswith("COMPLETENESS:"):
                try:
                    criteria_scores["completeness"] = float(line.split(":", 1)[1].strip())
                except ValueError:
                    pass
            
            elif line.startswith("RELEVANCE:"):
                try:
                    criteria_scores["relevance"] = float(line.split(":", 1)[1].strip())
                except ValueError:
                    pass
            
            elif line.startswith("TONE:"):
                try:
                    criteria_scores["tone"] = float(line.split(":", 1)[1].strip())
                except ValueError:
                    pass
            
            elif line.startswith("NO_HALLUCINATION:"):
                try:
                    criteria_scores["no_hallucination"] = float(line.split(":", 1)[1].strip())
                except ValueError:
                    pass
            
            elif line.startswith("REASON:"):
                reason = line.split(":", 1)[1].strip()
            
            elif line.startswith("ISSUES:"):
                issues_str = line.split(":", 1)[1].strip()
                if issues_str.lower() != "none":
                    issues = [i.strip() for i in issues_str.split(",")]
            
            elif line.startswith("SUGGESTIONS:"):
                suggestions_str = line.split(":", 1)[1].strip()
                if suggestions_str.lower() != "none":
                    suggestions = [s.strip() for s in suggestions_str.split(",")]
        
        # Determine pass/fail
        passed = decision == "PASS"
        
        # Check if any criterion is below threshold
        if criteria_scores:
            avg_score = sum(criteria_scores.values()) / len(criteria_scores)
            if avg_score < self.PASS_THRESHOLD:
                passed = False
        
        return ReviewResult(
            passed=passed,
            issues=issues,
            suggestions=suggestions,
            confidence=confidence,
            pass_reason=reason if passed else None,
            fail_reason=reason if not passed else None,
            criteria_scores=criteria_scores
        )
