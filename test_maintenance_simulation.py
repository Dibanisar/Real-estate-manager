"""Test maintenance request flow with email simulation."""

import asyncio
from dotenv import load_dotenv
from src.email_service.email_router import EmailRouter
from src.agents.maintenance_agent import MaintenanceAgent
from src.models.submission import MaintenanceRequest

# Load environment variables
load_dotenv()


async def test_maintenance_flow():
    """Test complete maintenance request flow."""
    print("=" * 60)
    print("Testing Maintenance Request Flow")
    print("=" * 60)
    
    # Initialize email router and maintenance agent
    email_router = EmailRouter()
    maintenance_agent = MaintenanceAgent(email_router)
    
    # Create a test maintenance request
    request = MaintenanceRequest(
        tenant_id="T001",
        issue_type="plumbing",
        location="bathroom",
        description="Sink is leaking badly",
        urgency="high"
    )
    
    print("\n📋 Test Request:")
    print(f"   Tenant: {request.tenant_id}")
    print(f"   Issue: {request.issue_type}")
    print(f"   Location: {request.location}")
    print(f"   Urgency: {request.urgency}")
    print(f"   Description: {request.description}")
    
    # Submit the request
    print("\n🔧 Submitting maintenance request...")
    result = await maintenance_agent.submit_request(request)
    
    print(f"\n📊 Result:")
    print(f"   Success: {result.success}")
    print(f"   Message: {result.message}")
    if result.error:
        print(f"   Error: {result.error}")
    
    # Format success message
    print("\n💬 User-facing message:")
    message = maintenance_agent.format_success_message(result)
    print(f"   {message}")
    
    print("\n" + "=" * 60)
    if result.success:
        print("✅ Test PASSED - Maintenance flow works!")
    else:
        print("❌ Test FAILED - Check error above")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_maintenance_flow())
