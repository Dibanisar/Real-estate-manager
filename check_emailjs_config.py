"""Check EmailJS configuration."""
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("EmailJS Configuration Check")
print("=" * 60)

service_id = os.getenv("EMAILJS_SERVICE_ID", "")
public_key = os.getenv("EMAILJS_PUBLIC_KEY", "")
private_key = os.getenv("EMAILJS_PRIVATE_KEY", "")
template_complaint = os.getenv("EMAILJS_TEMPLATE_COMPLAINT", "")
template_maintenance = os.getenv("EMAILJS_TEMPLATE_MAINTENANCE", "")

print(f"\nService ID: {service_id}")
print(f"Public Key: {public_key}")
print(f"Private Key: {private_key}")
print(f"Template Complaint: {template_complaint}")
print(f"Template Maintenance: {template_maintenance}")

print("\n" + "=" * 60)

# Check if configured
if service_id and public_key and private_key and template_complaint and template_maintenance:
    print("✅ EmailJS is FULLY configured!")
    print("\nNow test with: python test_emailjs.py")
else:
    print("❌ EmailJS is NOT fully configured")
    print("\nMissing:")
    if not service_id:
        print("  - EMAILJS_SERVICE_ID")
    if not public_key:
        print("  - EMAILJS_PUBLIC_KEY")
    if not private_key:
        print("  - EMAILJS_PRIVATE_KEY")
    if not template_complaint:
        print("  - EMAILJS_TEMPLATE_COMPLAINT")
    if not template_maintenance:
        print("  - EMAILJS_TEMPLATE_MAINTENANCE")

print("=" * 60)
