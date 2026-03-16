"""Data models for customer/tenant information."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class PaymentInfo(BaseModel):
    """Payment information for a tenant."""
    amount: float = Field(gt=0)
    frequency: Literal["monthly", "quarterly"]
    next_payment_date: datetime
    payment_method: str


class DebitOrderStatus(BaseModel):
    """Debit order status for a tenant."""
    active: bool
    bank_name: str
    account_last_four: str = Field(min_length=4, max_length=4)


class CustomerData(BaseModel):
    """Complete customer data from API."""
    tenant_id: str
    lease_end_date: Optional[datetime] = None
    payment_info: Optional[PaymentInfo] = None
    debit_order_status: Optional[DebitOrderStatus] = None
