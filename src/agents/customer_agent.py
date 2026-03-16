"""Customer data agent for retrieving tenant-specific information."""

import logging
from typing import Optional

from src.api.fake_customer_api import FakeCustomerAPI
from src.models.customer import CustomerData

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class CustomerDataAgent:
    """Agent that retrieves tenant-specific data from API."""
    
    def __init__(self, api_client: FakeCustomerAPI):
        """
        Initialize customer data agent.
        
        Args:
            api_client: Customer API client
        """
        self.api_client = api_client
    
    @observe(as_type="span", name="get_tenant_data")
    async def get_tenant_data(self, tenant_id: str, data_type: str = "all") -> Optional[CustomerData]:
        """
        Get tenant data from API.
        
        Args:
            tenant_id: Tenant identifier
            data_type: Type of data to retrieve (all, lease_end, payment, debit_order)
            
        Returns:
            CustomerData object or None if not found
        """
        try:
            if data_type == "all":
                data = await self.api_client.get_tenant_data(tenant_id)
            elif data_type == "lease_end":
                lease_end = await self.api_client.get_lease_end_date(tenant_id)
                if lease_end:
                    data = CustomerData(tenant_id=tenant_id, lease_end_date=lease_end)
                else:
                    data = None
            elif data_type == "payment":
                payment_info = await self.api_client.get_payment_info(tenant_id)
                if payment_info:
                    data = CustomerData(tenant_id=tenant_id, payment_info=payment_info)
                else:
                    data = None
            elif data_type == "debit_order":
                debit_status = await self.api_client.get_debit_order_status(tenant_id)
                if debit_status:
                    data = CustomerData(tenant_id=tenant_id, debit_order_status=debit_status)
                else:
                    data = None
            else:
                logger.warning(f"Unknown data type: {data_type}")
                data = await self.api_client.get_tenant_data(tenant_id)
            
            if data:
                logger.info(f"Retrieved data for tenant {tenant_id}")
            else:
                logger.warning(f"No data found for tenant {tenant_id}")
            
            return data
            
        except Exception as e:
            logger.error(f"Error retrieving tenant data: {e}")
            return None
    
    def format_data_response(self, data: Optional[CustomerData]) -> str:
        """
        Format customer data for display to user in a conversational way.
        
        Args:
            data: CustomerData object or None
            
        Returns:
            Formatted string response
        """
        if not data:
            return "Hmm, I'm having trouble finding your account info. Could you double-check your tenant ID? If it's correct, feel free to reach out to management and they'll sort it out."
        
        response_parts = ["Here's what I found for you:"]
        
        # Lease end date
        if data.lease_end_date:
            response_parts.append(
                f"\n📅 Your lease runs until {data.lease_end_date.strftime('%B %d, %Y')}"
            )
        
        # Payment info
        if data.payment_info:
            response_parts.append(
                f"\n💰 You're paying R{data.payment_info.amount:.2f} {data.payment_info.frequency}"
            )
            response_parts.append(
                f"   Next payment is due on {data.payment_info.next_payment_date.strftime('%B %d, %Y')}"
            )
            response_parts.append(
                f"   Payment method: {data.payment_info.payment_method}"
            )
        
        # Debit order status
        if data.debit_order_status:
            if data.debit_order_status.active:
                response_parts.append(
                    f"\n✅ Your debit order is active with {data.debit_order_status.bank_name} (****{data.debit_order_status.account_last_four})"
                )
            else:
                response_parts.append(
                    f"\n⚠️ Your debit order is currently inactive"
                )
        
        if len(response_parts) == 1:  # Only has "Here's what I found"
            return "I found your account, but I'm not seeing the specific details you need. Let me connect you with management to help out."
        
        response_parts.append("\n\nNeed anything else? Just ask!")
        return "".join(response_parts)
