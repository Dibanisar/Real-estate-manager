"""Data models for response review and correction."""

from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class ReviewResult(BaseModel):
    """Result of response quality review."""
    passed: bool
    issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    pass_reason: Optional[str] = None  # Explanation when review passes
    fail_reason: Optional[str] = None  # Explanation when review fails
    criteria_scores: Dict[str, float] = Field(default_factory=dict)  # Individual criterion scores
