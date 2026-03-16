"""Tests for Fake Customer API."""

import asyncio
import time

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.api.fake_customer_api import FakeCustomerAPI


@pytest.fixture
def api():
    """Create FakeCustomerAPI instance."""
    return FakeCustomerAPI()


# Unit Tests

@pytest.mark.unit
@pytest.mark.asyncio
async def test_valid_tenant_returns_data(api):
    """Test that valid tenant ID returns data."""
    tenant_data = await api.get_tenant_data("T001")
    
    assert tenant_data is not None
    assert tenant_data.tenant_id == "T001"
    assert tenant_data.lease_end_date is not None
    assert tenant_data.payment_info is not None
    assert tenant_data.debit_order_status is not None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_invalid_tenant_returns_none(api):
    """Test that invalid tenant ID returns None."""
    tenant_data = await api.get_tenant_data("INVALID")
    
    assert tenant_data is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_get_lease_end_date(api):
    """Test getting lease end date."""
    lease_end = await api.get_lease_end_date("T001")
    
    assert lease_end is not None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_get_payment_info(api):
    """Test getting payment info."""
    payment_info = await api.get_payment_info("T002")
    
    assert payment_info is not None
    assert payment_info.amount > 0
    assert payment_info.frequency in ["monthly", "quarterly"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_get_debit_order_status(api):
    """Test getting debit order status."""
    debit_status = await api.get_debit_order_status("T003")
    
    assert debit_status is not None
    assert isinstance(debit_status.active, bool)
    assert len(debit_status.account_last_four) == 4


@pytest.mark.unit
def test_tenant_exists(api):
    """Test tenant existence check."""
    assert api.tenant_exists("T001") is True
    assert api.tenant_exists("INVALID") is False


@pytest.mark.unit
def test_at_least_10_tenants(api):
    """Test that at least 10 tenants are available."""
    assert len(api._tenants) >= 10


# Property-Based Tests

@pytest.mark.property
@pytest.mark.asyncio
@settings(max_examples=100, deadline=None)
@given(tenant_id=st.sampled_from([f"T{i:03d}" for i in range(1, 13)]))
async def test_property_api_data_consistency(tenant_id):
    """
    Feature: real-estate-chatbot, Property 18: API Data Consistency
    
    For any tenant ID, querying the Customer API multiple times 
    should return identical data each time.
    """
    api = FakeCustomerAPI()
    
    # Query the same tenant multiple times
    result1 = await api.get_tenant_data(tenant_id)
    result2 = await api.get_tenant_data(tenant_id)
    result3 = await api.get_tenant_data(tenant_id)
    
    # All results should be identical
    assert result1 == result2 == result3
    
    if result1 is not None:
        # Verify specific fields are consistent
        assert result1.tenant_id == result2.tenant_id == result3.tenant_id
        assert result1.lease_end_date == result2.lease_end_date == result3.lease_end_date


@pytest.mark.property
@pytest.mark.asyncio
@settings(max_examples=50, deadline=None)
@given(tenant_id=st.sampled_from([f"T{i:03d}" for i in range(1, 13)]))
async def test_property_api_response_time(tenant_id):
    """
    Feature: real-estate-chatbot, Property 19: API Response Time Simulation
    
    For any Customer API call, the response time should be 
    between 100ms and 500ms.
    """
    api = FakeCustomerAPI()
    
    start_time = time.time()
    await api.get_tenant_data(tenant_id)
    elapsed_time = time.time() - start_time
    
    # Response time should be between 100ms and 500ms
    assert 0.1 <= elapsed_time <= 0.6  # Adding small buffer for processing
