"""Tests for Email Router."""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.email_service.email_router import EmailRouter
from src.models.submission import Complaint, MaintenanceRequest


@pytest.fixture
def email_router():
    """Create EmailRouter instance with test configuration."""
    return EmailRouter(
        smtp_host="smtp.test.com",
        smtp_port=587,
        smtp_username="test@example.com",
        smtp_password="testpass",
        management_email="management@test.com",
        maintenance_email="maintenance@test.com"
    )


# Unit Tests

@pytest.mark.unit
@pytest.mark.asyncio
async def test_send_complaint_success(email_router):
    """Test successful complaint email sending."""
    complaint = Complaint(
        tenant_id="T001",
        category="noise",
        description="Loud music from neighbor at night",
        urgency="high"
    )
    
    with patch.object(email_router, '_send_email', new_callable=AsyncMock) as mock_send:
        mock_send.return_value = True
        
        result = await email_router.send_complaint(complaint)
        
        assert result.success is True
        assert "management@test.com" in result.message
        mock_send.assert_called_once()
        
        # Verify email details
        call_args = mock_send.call_args
        assert call_args.kwargs['to_email'] == "management@test.com"
        assert "[COMPLAINT]" in call_args.kwargs['subject']
        assert "NOISE" in call_args.kwargs['subject']
        assert "T001" in call_args.kwargs['body']


@pytest.mark.unit
@pytest.mark.asyncio
async def test_send_complaint_failure(email_router):
    """Test complaint email sending failure."""
    complaint = Complaint(
        tenant_id="T001",
        category="billing",
        description="Incorrect charge on my account",
        urgency="medium"
    )
    
    with patch.object(email_router, '_send_email', new_callable=AsyncMock) as mock_send:
        mock_send.return_value = False
        
        result = await email_router.send_complaint(complaint)
        
        assert result.success is False
        assert result.error is not None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_send_maintenance_request_success(email_router):
    """Test successful maintenance request email sending."""
    request = MaintenanceRequest(
        tenant_id="T002",
        issue_type="plumbing",
        location="Kitchen sink",
        description="Leaking faucet needs repair",
        urgency="medium"
    )
    
    with patch.object(email_router, '_send_email', new_callable=AsyncMock) as mock_send:
        mock_send.return_value = True
        
        result = await email_router.send_maintenance_request(request)
        
        assert result.success is True
        assert "maintenance@test.com" in result.message
        mock_send.assert_called_once()
        
        # Verify email details
        call_args = mock_send.call_args
        assert call_args.kwargs['to_email'] == "maintenance@test.com"
        assert "[MAINTENANCE]" in call_args.kwargs['subject']
        assert "PLUMBING" in call_args.kwargs['subject']
        assert "T002" in call_args.kwargs['body']
        assert "Kitchen sink" in call_args.kwargs['body']


@pytest.mark.unit
@pytest.mark.asyncio
async def test_send_maintenance_request_failure(email_router):
    """Test maintenance request email sending failure."""
    request = MaintenanceRequest(
        tenant_id="T003",
        issue_type="electrical",
        location="Living room",
        description="Light switch not working",
        urgency="low"
    )
    
    with patch.object(email_router, '_send_email', new_callable=AsyncMock) as mock_send:
        mock_send.return_value = False
        
        result = await email_router.send_maintenance_request(request)
        
        assert result.success is False
        assert result.error is not None


@pytest.mark.unit
def test_format_complaint_email(email_router):
    """Test complaint email formatting."""
    complaint = Complaint(
        tenant_id="T001",
        category="neighbor",
        description="Test complaint description",
        urgency="low"
    )
    
    body = email_router._format_complaint_email(complaint)
    
    assert "T001" in body
    assert "NEIGHBOR" in body
    assert "LOW" in body
    assert "Test complaint description" in body
    assert "COMPLAINT SUBMISSION" in body


@pytest.mark.unit
def test_format_maintenance_email(email_router):
    """Test maintenance email formatting."""
    request = MaintenanceRequest(
        tenant_id="T002",
        issue_type="hvac",
        location="Bedroom",
        description="AC not cooling properly",
        urgency="high"
    )
    
    body = email_router._format_maintenance_email(request)
    
    assert "T002" in body
    assert "HVAC" in body
    assert "Bedroom" in body
    assert "HIGH" in body
    assert "AC not cooling properly" in body
    assert "MAINTENANCE REQUEST" in body


# Property-Based Tests

@pytest.mark.property
@pytest.mark.asyncio
@settings(max_examples=50, deadline=None)
@given(
    tenant_id=st.text(min_size=1, max_size=10),
    category=st.sampled_from(["noise", "maintenance", "neighbor", "billing", "other"]),
    urgency=st.sampled_from(["low", "medium", "high"])
)
async def test_property_email_content_completeness_complaint(tenant_id, category, urgency):
    """
    Feature: real-estate-chatbot, Property 10: Email Content Completeness
    
    For any email sent by the email router, it should include tenant identifier,
    timestamp, issue type/category, description, urgency, and have a properly 
    formatted subject line.
    """
    email_router = EmailRouter()
    
    complaint = Complaint(
        tenant_id=tenant_id,
        category=category,
        description="Test description for property test",
        urgency=urgency
    )
    
    with patch.object(email_router, '_send_email', new_callable=AsyncMock) as mock_send:
        mock_send.return_value = True
        
        await email_router.send_complaint(complaint)
        
        # Verify email was sent
        assert mock_send.called
        
        # Extract email details
        call_args = mock_send.call_args
        subject = call_args.kwargs['subject']
        body = call_args.kwargs['body']
        
        # Verify subject format
        assert "[COMPLAINT]" in subject
        assert category.upper() in subject
        
        # Verify body contains all required fields
        assert tenant_id in body
        assert category.upper() in body
        assert urgency.upper() in body
        assert "Test description for property test" in body
        # Timestamp should be present (checking for date format)
        assert any(char.isdigit() for char in body)


@pytest.mark.property
@pytest.mark.asyncio
@settings(max_examples=50, deadline=None)
@given(
    tenant_id=st.text(min_size=1, max_size=10),
    issue_type=st.sampled_from(["plumbing", "electrical", "hvac", "appliance", "structural", "other"]),
    urgency=st.sampled_from(["low", "medium", "high", "emergency"])
)
async def test_property_email_content_completeness_maintenance(tenant_id, issue_type, urgency):
    """
    Feature: real-estate-chatbot, Property 10: Email Content Completeness
    
    For any maintenance request email, it should include all required fields
    and have a properly formatted subject line.
    """
    email_router = EmailRouter()
    
    request = MaintenanceRequest(
        tenant_id=tenant_id,
        issue_type=issue_type,
        location="Test location",
        description="Test maintenance description",
        urgency=urgency
    )
    
    with patch.object(email_router, '_send_email', new_callable=AsyncMock) as mock_send:
        mock_send.return_value = True
        
        await email_router.send_maintenance_request(request)
        
        # Verify email was sent
        assert mock_send.called
        
        # Extract email details
        call_args = mock_send.call_args
        subject = call_args.kwargs['subject']
        body = call_args.kwargs['body']
        
        # Verify subject format
        assert "[MAINTENANCE]" in subject
        assert issue_type.upper() in subject
        
        # Verify body contains all required fields
        assert tenant_id in body
        assert issue_type.upper() in body
        assert "Test location" in body
        assert urgency.upper() in body
        assert "Test maintenance description" in body
        # Timestamp should be present
        assert any(char.isdigit() for char in body)
