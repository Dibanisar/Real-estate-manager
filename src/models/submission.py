"""Data models for complaints and maintenance requests."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class Complaint(BaseModel):
    """A tenant complaint submission."""
    tenant_id: str
    category: Literal["noise", "maintenance", "neighbor", "billing", "other"]
    description: str = Field(min_length=10, max_length=1000)
    urgency: Literal["low", "medium", "high"]
    timestamp: datetime = Field(default_factory=datetime.now)


class MaintenanceRequest(BaseModel):
    """A maintenance request submission."""
    tenant_id: str
    issue_type: Literal["plumbing", "electrical", "hvac", "appliance", "structural", "other"]
    location: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=10, max_length=1000)
    urgency: Literal["low", "medium", "high", "emergency"]
    timestamp: datetime = Field(default_factory=datetime.now)


class EmailResult(BaseModel):
    """Result of email sending operation."""
    success: bool
    message: str
    error: Optional[str] = None
