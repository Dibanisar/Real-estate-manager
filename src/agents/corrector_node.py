"""
Production-grade Corrector Node for response refinement.

- Strict source grounding
- Configurable thresholds
- Structured logging
- Safe async handling
- Designed for multi-agent real estate systems
"""

import logging
from typing import Any, Dict, List, Optional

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


class CorrectorNode:
    """
    Refines responses based on structured review feedback.
    Designed for production use in grounded, regulated domains.
    """

    DEFAULT_THRESHOLDS = {
        "accuracy": 0.90,
        "hallucination": 0.95,
        "completeness": 0.80,
        "relevance": 0.80,
        "tone": 0.70,
    }

    def __init__(
        self,
        llm: Optional[ChatOpenAI] = None,
        thresholds: Optional[Dict[str, float]] = None,
        temperature: float = 0.2,
    ):
        self.llm = llm or ChatOpenAI(
            model="gpt-4o-mini",
            temperature=temperature,
        )

        self.thresholds = thresholds or self.DEFAULT_THRESHOLDS

    # ============================================================
    # PUBLIC METHOD
    # ============================================================

    @observe(as_type="generation", name="correct_response")
    async def correct_response(
        self,
        response: str,
        review_result: ReviewResult,
        user_query: str,
        source_data: Any = None,
    ) -> str:
        """
        Refine response using structured review feedback.

        Returns original response if correction fails.
        """

        try:
            if not self._needs_correction(review_result):
                logger.info("Correction skipped: all criteria above thresholds")
                return response

            logger.info(
                "Correction started",
                extra={
                    "issues": review_result.issues,
                    "fail_reason": review_result.fail_reason,
                    "scores": review_result.criteria_scores,
                },
            )

            system_prompt = self._get_system_prompt()
            user_prompt = self._build_correction_prompt(
                response=response,
                review_result=review_result,
                user_query=user_query,
                source_data=source_data,
            )

            result = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ])

            corrected_text = (
                result.content.strip()
                if hasattr(result, "content")
                else str(result).strip()
            )

            logger.info(
                "Correction completed",
                extra={
                    "original_length": len(response),
                    "corrected_length": len(corrected_text),
                },
            )

            return corrected_text or response

        except Exception as e:
            logger.exception("Correction failed")
            return response

    # ============================================================
    # CORRECTION LOGIC
    # ============================================================

    def _needs_correction(self, review_result: ReviewResult) -> bool:
        """
        Determine whether correction is required
        based on configurable thresholds.
        """
        if not review_result.criteria_scores:
            return False

        for criterion, score in review_result.criteria_scores.items():
            threshold = self.thresholds.get(criterion.lower(), 0.8)
            if score < threshold:
                return True

        return False

    def _build_correction_prompt(
        self,
        response: str,
        review_result: ReviewResult,
        user_query: str,
        source_data: Any,
    ) -> str:
        """
        Build structured, low-cognitive-load correction prompt.
        """

        source_str = self._format_source_data(source_data)

        structured_issues = self._structure_issues(review_result)

        return f"""
USER QUERY:
{user_query}

SOURCE DATA:
{source_str}

ORIGINAL RESPONSE:
{response}

IDENTIFIED ISSUES:
{structured_issues}

INSTRUCTIONS:
- Fix only the issues listed above.
- If a claim is not directly supported by SOURCE DATA, remove it.
- Do not infer missing details.
- If required information is missing from SOURCE DATA, state that clearly.
- Maintain professional, helpful tone.
- Be concise but complete.

Return ONLY the corrected response text.
"""

    def _structure_issues(self, review_result: ReviewResult) -> str:
        """
        Convert raw review feedback into structured repair instructions.
        """

        lines: List[str] = []

        if review_result.criteria_scores:
            for criterion, score in sorted(
                review_result.criteria_scores.items(),
                key=lambda x: x[1],
            ):
                threshold = self.thresholds.get(criterion.lower(), 0.8)
                if score < threshold:
                    lines.append(
                        f"- {criterion.upper()} (score: {score:.2f}) requires improvement."
                    )

        if review_result.issues:
            for issue in review_result.issues:
                lines.append(f"- Specific issue: {issue}")

        if review_result.fail_reason:
            lines.append(f"- Failure reason: {review_result.fail_reason}")

        return "\n".join(lines) if lines else "No structured issues provided."

    # ============================================================
    # SOURCE FORMATTING
    # ============================================================

    def _format_source_data(self, source_data: Any) -> str:
        """
        Format source data consistently and safely.
        """

        if source_data is None:
            return "No source data provided."

        if isinstance(source_data, str):
            return source_data

        if isinstance(source_data, list):
            parts = []
            for idx, item in enumerate(source_data, 1):
                if hasattr(item, "content"):
                    parts.append(f"[Source {idx}] {item.content}")
                else:
                    parts.append(f"[Source {idx}] {str(item)}")
            return "\n\n".join(parts)

        if hasattr(source_data, "__dict__"):
            return str(vars(source_data))

        return str(source_data)

    # ============================================================
    # SYSTEM PROMPT
    # ============================================================

    def _get_system_prompt(self) -> str:
        """
        Strict grounding-focused system prompt.
        """

        return """
You are a response correction system for a real estate assistant.

Your role is to repair flawed responses using ONLY the provided SOURCE DATA.

Grounding Rules:
- If a statement is not directly supported by SOURCE DATA, remove it.
- Do not assume or infer missing details.
- Do not introduce new information.
- If necessary information is missing, explicitly state that it is not available.

Repair Guidelines:
- Fix accuracy errors.
- Add missing supported details.
- Remove irrelevant sections.
- Adjust tone if needed.

Return only the corrected response text.
Do not explain what you changed.
"""