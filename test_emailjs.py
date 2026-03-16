"""Test EmailJS integration."""

import asyncio
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from src.email_service.emailjs_client import EmailJSClient
from src.models.submission import Complaint, MaintenanceRequest


async def test_emailjs():
    """Test sending emails via EmailJS."""
    print("=" * 60)
    print("Testing EmailJS Integration")
    print("=" * 60)
    
    # Initialize client
    client = EmailJSClient()
    
    # Check configuration
    print("\n📋 Configuration Status:")
    if client.is_configured():
        print("✅ EmailJS is configured")
        print(f"   Service ID: {client.service_id}")
        print(f"   Complaint Template: {client.template_id_complaint}")
        print(f"   Maintenance Template: {client.template_id_maintenance}")
        print(f"   Public Key: {client.public_key[:20]}...")
    else:
        print("❌ EmailJS is NOT configured")
        print("\n⚠️  To configure EmailJS:")
        print("   1. Create account at https://www.emailjs.com/")
        print("   2. Set up email service")
        print("   3. Create 2 templates (complaint + maintenance)")
        print("   4. Add keys to .env file")
        print("   5. See EMAILJS_SETUP.md for detailed instructions")
        print("\n   For now, emails will be simulated.")
    
    # Test 1: Send complaint
    print("\n" + "=" * 60)
    print("Test 1: Sending Complaint Email")
    print("=" * 60)
    
    complaint = Complaint(
        tenant_id="T001",
        category="noise",
        description="My neighbor plays loud music every night after 11pm. It's been going on for a week and I can't sleep.",
        urgency="high",
        timestamp=datetime.now()
    )
    
    print(f"\n📧 Sending complaint...")
    print(f"   Tenant: {complaint.tenant_id}")
    print(f"   Category: {complaint.category}")
    print(f"   Urgency: {complaint.urgency}")
    
    result = await client.send_complaint(complaint)
    
    if result.success:
        print(f"\n✅ {result.message}")
    else:
        print(f"\n❌ {result.message}")
        if result.error:
            print(f"   Error: {result.error}")
    
    # Test 2: Send maintenance request
    print("\n" + "=" * 60)
    print("Test 2: Sending Maintenance Request Email")
    print("=" * 60)
    
    maintenance = MaintenanceRequest(
        tenant_id="T001",
        issue_type="plumbing",
        location="kitchen",
        description="The kitchen sink is leaking badly. Water is dripping onto the floor.",
        urgency="high",
        timestamp=datetime.now()
    )
    
    print(f"\n🔧 Sending maintenance request...")
    print(f"   Tenant: {maintenance.tenant_id}")
    print(f"   Issue: {maintenance.issue_type}")
    print(f"   Location: {maintenance.location}")
    print(f"   Urgency: {maintenance.urgency}")
    
    result = await client.send_maintenance_request(maintenance)
    
    if result.success:
        print(f"\n✅ {result.message}")
    else:
        print(f"\n❌ {result.message}")
        if result.error:
            print(f"   Error: {result.error}")
    
    # Summary
    print("\n" + "=" * 60)
    print("✅ EmailJS Testing Complete!")
    print("=" * 60)
    
    if client.is_configured():
        print("\n📬 Check your email inbox for the test emails!")
        print("   (Don't forget to check spam folder)")
    else:
        print("\n💡 Configure EmailJS to send real emails")
        print("   See EMAILJS_SETUP.md for instructions")


if __name__ == "__main__":
    asyncio.run(test_emailjs())
