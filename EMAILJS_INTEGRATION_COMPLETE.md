# ✅ EmailJS Integration - Complete

## What Was Done

Integrated EmailJS for sending real emails from MARK with SMTP as fallback.

## Changes Made

### 1. Created EmailJS Client (`src/email_service/emailjs_client.py`)

New client that sends emails via EmailJS REST API:

```python
class EmailJSClient:
    """Client for sending emails via EmailJS REST API."""
    
    async def send_complaint(self, complaint: Complaint) -> EmailResult
    async def send_maintenance_request(self, request: MaintenanceRequest) -> EmailResult
    async def _send_email(self, template_id: str, template_params: Dict) -> bool
```

**Features:**
- ✅ Sends via EmailJS REST API
- ✅ Template-based emails
- ✅ Async/await support
- ✅ Full Langfuse tracing
- ✅ Graceful fallback if not configured

### 2. Updated Email Router (`src/email_service/email_router.py`)

Now uses EmailJS as primary with SMTP fallback:

```python
class EmailRouter:
    def __init__(self, use_emailjs: bool = True, ...):
        self.emailjs_client = EmailJSClient()
        # SMTP config as fallback
    
    async def send_complaint(self, complaint):
        # Try EmailJS first
        if self.use_emailjs and self.emailjs_client.is_configured():
            result = await self.emailjs_client.send_complaint(complaint)
            if result.success:
                return result
        
        # Fallback to SMTP
        ...
```

**Flow:**
1. Try EmailJS (if configured)
2. If EmailJS fails → Fallback to SMTP
3. If SMTP not configured → Simulate (log only)

### 3. Configuration (`.env`)

Added EmailJS configuration:

```env
# EmailJS Configuration (Primary - Recommended)
EMAILJS_SERVICE_ID=your_service_id_here
EMAILJS_TEMPLATE_COMPLAINT=your_complaint_template_id
EMAILJS_TEMPLATE_MAINTENANCE=your_maintenance_template_id
EMAILJS_PUBLIC_KEY=your_public_key_here
EMAILJS_PRIVATE_KEY=your_private_key_here  # Optional
```

### 4. Documentation (`EMAILJS_SETUP.md`)

Complete setup guide with:
- Step-by-step EmailJS account creation
- Email service connection
- Template creation (2 templates)
- API key configuration
- Testing instructions
- Troubleshooting

### 5. Test Script (`test_emailjs.py`)

Tests EmailJS integration:
- Checks configuration
- Sends test complaint email
- Sends test maintenance request email
- Shows results

## How It Works

### Email Flow

```
User submits complaint/maintenance
         ↓
ComplaintAgent / MaintenanceAgent
         ↓
EmailRouter.send_complaint() / send_maintenance_request()
         ↓
    ┌─────────────────┐
    │ Try EmailJS     │
    │ (if configured) │
    └─────────────────┘
         ↓
    Success? ──Yes──> ✅ Email sent!
         │
         No
         ↓
    ┌─────────────────┐
    │ Fallback to     │
    │ SMTP            │
    └─────────────────┘
         ↓
    Success? ──Yes──> ✅ Email sent!
         │
         No
         ↓
    ❌ Email failed (logged)
```

### EmailJS API Call

```python
# Prepare payload
payload = {
    "service_id": "service_abc123",
    "template_id": "template_xyz789",
    "user_id": "user_abc123xyz",
    "template_params": {
        "tenant_id": "T001",
        "category": "NOISE",
        "urgency": "HIGH",
        "description": "Loud music at night",
        "timestamp": "2026-03-01 20:00:00",
        "subject": "[COMPLAINT] NOISE"
    }
}

# Send to EmailJS
POST https://api.emailjs.com/api/v1.0/email/send
```

EmailJS processes the template and sends the email!

## Setup Instructions

### Quick Start (5 minutes)

1. **Create EmailJS Account**
   ```
   https://www.emailjs.com/ → Sign Up
   ```

2. **Add Email Service**
   ```
   Dashboard → Email Services → Add New Service
   Choose Gmail/Outlook → Connect Account
   Note Service ID: service_abc123
   ```

3. **Create Templates**
   
   **Complaint Template:**
   ```
   Subject: {{subject}}
   
   COMPLAINT SUBMISSION
   ==================================================
   Tenant ID: {{tenant_id}}
   Category: {{category}}
   Urgency: {{urgency}}
   Timestamp: {{timestamp}}
   
   DESCRIPTION:
   {{description}}
   ==================================================
   ```
   Note Template ID: template_xyz789
   
   **Maintenance Template:**
   ```
   Subject: {{subject}}
   
   MAINTENANCE REQUEST
   ==================================================
   Tenant ID: {{tenant_id}}
   Issue Type: {{issue_type}}
   Location: {{location}}
   Urgency: {{urgency}}
   Timestamp: {{timestamp}}
   
   DESCRIPTION:
   {{description}}
   ==================================================
   ```
   Note Template ID: template_abc456

4. **Get API Keys**
   ```
   Dashboard → Account → General
   Copy Public Key: user_abc123xyz
   ```

5. **Update .env**
   ```env
   EMAILJS_SERVICE_ID=service_abc123
   EMAILJS_TEMPLATE_COMPLAINT=template_xyz789
   EMAILJS_TEMPLATE_MAINTENANCE=template_abc456
   EMAILJS_PUBLIC_KEY=user_abc123xyz
   ```

6. **Test**
   ```bash
   python test_emailjs.py
   ```

7. **Check Email**
   ```
   Check your inbox for 2 test emails!
   ```

## Testing

### Test EmailJS Integration
```bash
python test_emailjs.py
```

**Expected Output:**
```
✅ EmailJS is configured
   Service ID: service_abc123
   ...

📧 Sending complaint...
✅ Complaint sent successfully via EmailJS

🔧 Sending maintenance request...
✅ Maintenance request sent successfully via EmailJS

📬 Check your email inbox for the test emails!
```

### Test in Gradio
```bash
python src/gradio_app.py
```

1. File a complaint
2. Submit maintenance request
3. Check your email inbox!

## Benefits

### EmailJS Advantages

✅ **No Server Setup** - No SMTP configuration needed
✅ **Easy Setup** - 5 minutes to configure
✅ **Free Tier** - 200 emails/month free
✅ **Reliable** - Managed service, high deliverability
✅ **Template-Based** - Easy to customize emails
✅ **No Credentials** - No need to expose email passwords
✅ **Works Anywhere** - No firewall issues

### vs SMTP

| Feature | EmailJS | SMTP |
|---------|---------|------|
| Setup Time | 5 minutes | 30+ minutes |
| Configuration | 4 env vars | 6+ env vars |
| Security | OAuth | Password in .env |
| Reliability | High | Depends on provider |
| Deliverability | High | Can be blocked |
| Cost | Free (200/mo) | Free (if you have email) |
| Maintenance | None | Update passwords, etc. |

## Langfuse Tracing

All EmailJS operations are traced:

```
process_message
  ↓
extract_complaint_data
  ↓
submit_complaint
  ↓
email_send_complaint
  ↓
emailjs_send_complaint  ← NEW!
  ↓
emailjs_api_call  ← NEW!
```

Check Langfuse dashboard to see:
- EmailJS API calls
- Success/failure rates
- Response times
- Error messages

## Configuration Options

### Use EmailJS Only
```python
router = EmailRouter(use_emailjs=True)  # Default
```

### Use SMTP Only
```python
router = EmailRouter(use_emailjs=False)
```

### EmailJS with SMTP Fallback
```python
router = EmailRouter(use_emailjs=True)  # Tries EmailJS, falls back to SMTP
```

## Free Tier Limits

EmailJS Free Tier:
- ✅ 200 emails per month
- ✅ 2 email services
- ✅ 2 email templates
- ✅ Basic support

**For most properties:** Free tier is sufficient!

**If you need more:**
- Personal: $7/month - 1,000 emails
- Professional: $15/month - 5,000 emails

## Troubleshooting

### "EmailJS not configured"
```bash
# Check .env file
cat .env | grep EMAILJS

# Should see 4 variables with real values
```

### "Public Key is invalid"
```
# Get correct key from dashboard
https://dashboard.emailjs.com/admin/account

# Update .env
EMAILJS_PUBLIC_KEY=user_YOUR_REAL_KEY
```

### "Template not found"
```
# Check template IDs in dashboard
https://dashboard.emailjs.com/admin/templates

# Update .env with correct IDs
```

### Emails not arriving
1. Check spam folder
2. Verify service is connected in EmailJS dashboard
3. Test sending from EmailJS dashboard directly
4. Check EmailJS logs for errors

## Production Checklist

Before going live:

- [ ] EmailJS account created
- [ ] Email service connected (Gmail/Outlook)
- [ ] Complaint template created
- [ ] Maintenance template created
- [ ] API keys added to `.env`
- [ ] Test script run successfully (`python test_emailjs.py`)
- [ ] Test emails received in inbox
- [ ] Spam folder checked
- [ ] Usage monitored (stay under 200/month or upgrade)
- [ ] Langfuse tracing verified

## Files Created/Modified

- ✅ `src/email_service/emailjs_client.py` - EmailJS client
- ✅ `src/email_service/email_router.py` - Updated with EmailJS support
- ✅ `test_emailjs.py` - Test script
- ✅ `EMAILJS_SETUP.md` - Setup guide
- ✅ `EMAILJS_INTEGRATION_COMPLETE.md` - This document
- ✅ `.env` - Added EmailJS configuration

## Next Steps

1. **Set up EmailJS account** (5 minutes)
   - https://www.emailjs.com/
   
2. **Configure templates** (2 minutes)
   - Complaint template
   - Maintenance template
   
3. **Update .env** (1 minute)
   - Add 4 EmailJS variables
   
4. **Test** (1 minute)
   ```bash
   python test_emailjs.py
   ```
   
5. **Start using MARK with real emails!** 📧

---

**Status:** ✅ Complete and ready to use
**Setup Time:** ~10 minutes
**Cost:** Free (200 emails/month)
**Reliability:** High (managed service)
