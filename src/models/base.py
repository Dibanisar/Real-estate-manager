"""Base data models for conversation and intent."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class IntentType(str, Enum):
    """Types of user intents."""
    LEASE_QUESTION = "lease_question"
    PERSONAL_DATA = "personal_data"
    COMPLAINT = "complaint"
    MAINTENANCE_REQUEST = "maintenance_request"
    CLARIFICATION_NEEDED = "clarification_needed"


class Message(BaseModel):
    """A single message in the conversation."""
    role: Literal["user", "assistant"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class Intent(BaseModel):
    """Classified user intent with confidence."""
    type: IntentType
    confidence: float = Field(ge=0.0, le=1.0)
    entities: Dict[str, Any] = Field(default_factory=dict)


class ConversationState(BaseModel):
    """State maintained across the conversation."""
    messages: List[Message] = Field(default_factory=list)
    current_intent: Optional[Intent] = None
    current_agent: Optional[str] = None
    collected_data: Dict[str, Any] = Field(default_factory=dict)
    tenant_id: str
    session_id: str
