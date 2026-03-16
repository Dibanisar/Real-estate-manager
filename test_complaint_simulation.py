"""Test complaint flow with email simulation."""

import asyncio
from dotenv import load_dotenv
from src.email_service.email_router import EmailRouter
from src.agents.complaint_agent import ComplaintAgent
from src.models.submission import Complaint

# Load environment variables
load_dotenv()


async def test_complaint_flow():
    """Test complete complaint flow."""
    print("=" * 60)
    print("Testing Complaint Flow")
    print("=" * 60)
    
    # Initialize email router and complaint agent
    email_router = EmailRouter()
    complaint_agent = ComplaintAgent(email_router)
    
    # Create a test complaint
    complaint = Complaint(
        tenant_id="T001",
        category="noise",
        description="Neighbor plays loud music every night after 11pm",
        urgency="high"
    )
    
    print("\n📋 Test Complaint:")
    print(f"   Tenant: {complaint.tenant_id}")
    print(f"   Category: {complaint.category}")
    print(f"   Urgency: {complaint.urgency}")
    print(f"   Description: {complaint.description}")
    
    # Submit the complaint
    print("\n📧 Submitting complaint...")
    result = await complaint_agent.submit_complaint(complaint)
    
    print(f"\n📊 Result:")
    print(f"   Success: {result.success}")
    print(f"   Message: {result.message}")
    if result.error:
        print(f"   Error: {result.error}")
    
    # Format success message
    print("\n💬 User-facing message:")
    message = complaint_agent.format_success_message(result)
    print(f"   {message}")
    
    print("\n" + "=" * 60)
    if result.success:
        print("✅ Test PASSED - Complaint flow works!")
    else:
        print("❌ Test FAILED - Check error above")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_complaint_flow())
