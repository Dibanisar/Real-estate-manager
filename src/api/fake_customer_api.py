"""Fake Customer API for simulating tenant data."""

import asyncio
import random
from datetime import datetime, timedelta
from typing import Optional

from src.models.customer import CustomerData, DebitOrderStatus, PaymentInfo

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator


class FakeCustomerAPI:
    """Simulated API providing tenant data."""
    
    def __init__(self):
        """Initialize with simulated tenant data."""
        self._tenants = self._generate_tenant_data()
    
    def _generate_tenant_data(self) -> dict:
        """Generate simulated data for 10+ tenants."""
        tenants = {}
        
        tenant_configs = [
            ("T001", "John Smith", 850.00, "monthly", "FNB", "1234", True),
            ("T002", "Sarah Johnson", 1200.00, "monthly", "Standard Bank", "5678", True),
            ("T003", "Michael Brown", 950.00, "monthly", "Nedbank", "9012", False),
            ("T004", "Emily Davis", 2400.00, "quarterly", "Absa", "3456", True),
            ("T005", "David Wilson", 1100.00, "monthly", "Capitec", "7890", True),
            ("T006", "Lisa Anderson", 875.00, "monthly", "FNB", "2345", True),
            ("T007", "James Taylor", 3600.00, "quarterly", "Standard Bank", "6789", False),
            ("T008", "Maria Garcia", 1050.00, "monthly", "Nedbank", "0123", True),
            ("T009", "Robert Martinez", 925.00, "monthly", "Absa", "4567", True),
            ("T010", "Jennifer Lee", 1300.00, "monthly", "Capitec", "8901", True),
            ("T011", "William Clark", 1150.00, "monthly", "FNB", "3456", False),
            ("T012", "Patricia White", 2700.00, "quarterly", "Standard Bank", "7890", True),
        ]
        
        for tenant_id, name, amount, frequency, bank, last_four, active in tenant_configs:
            # Generate lease end date (random between 1-18 months from now)
            months_until_end = random.randint(1, 18)
            lease_end = datetime.now() + timedelta(days=30 * months_until_end)
            
            # Calculate next payment date
            if frequency == "monthly":
                next_payment = datetime.now() + timedelta(days=random.randint(1, 30))
            else:  # quarterly
                next_payment = datetime.now() + timedelta(days=random.randint(1, 90))
            
            tenants[tenant_id] = CustomerData(
                tenant_id=tenant_id,
                lease_end_date=lease_end,
                payment_info=PaymentInfo(
                    amount=amount,
                    frequency=frequency,
                    next_payment_date=next_payment,
                    payment_method="Debit Order" if active else "Manual Transfer"
                ),
                debit_order_status=DebitOrderStatus(
                    active=active,
                    bank_name=bank,
                    account_last_four=last_four
                )
            )
        
        return tenants
    
    @observe(as_type="span", name="api_get_lease_end_date")
    async def get_lease_end_date(self, tenant_id: str) -> Optional[datetime]:
        """Get lease end date for a tenant."""
        await self._simulate_delay()
        
        tenant = self._tenants.get(tenant_id)
        if not tenant:
            return None
        
        return tenant.lease_end_date
    
    @observe(as_type="span", name="api_get_payment_info")
    async def get_payment_info(self, tenant_id: str) -> Optional[PaymentInfo]:
        """Get payment information for a tenant."""
        await self._simulate_delay()
        
        tenant = self._tenants.get(tenant_id)
        if not tenant:
            return None
        
        return tenant.payment_info
    
    @observe(as_type="span", name="api_get_debit_order_status")
    async def get_debit_order_status(self, tenant_id: str) -> Optional[DebitOrderStatus]:
        """Get debit order status for a tenant."""
        await self._simulate_delay()
        
        tenant = self._tenants.get(tenant_id)
        if not tenant:
            return None
        
        return tenant.debit_order_status
    
    @observe(as_type="span", name="api_get_tenant_data")
    async def get_tenant_data(self, tenant_id: str) -> Optional[CustomerData]:
        """Get complete tenant data."""
        await self._simulate_delay()
        
        return self._tenants.get(tenant_id)
    
    async def _simulate_delay(self):
        """Simulate realistic API response time (100-500ms)."""
        delay = random.uniform(0.1, 0.5)
        await asyncio.sleep(delay)
    
    def tenant_exists(self, tenant_id: str) -> bool:
        """Check if tenant exists in the system."""
        return tenant_id in self._tenants
