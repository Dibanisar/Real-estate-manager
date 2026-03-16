# 📧 EmailJS Setup Guide

## What is EmailJS?

EmailJS allows you to send emails directly from your application without needing your own email server. It's perfect for sending complaints and maintenance requests from MARK.

## Why EmailJS?

✅ No email server setup required
✅ No SMTP configuration needed
✅ Free tier available (200 emails/month)
✅ Easy to set up (5 minutes)
✅ Works from any environment
✅ Template-based emails

## Step 1: Create EmailJS Account

1. Go to [https://www.emailjs.com/](https://www.emailjs.com/)
2. Click "Sign Up" (top right)
3. Create account with your email
4. Verify your email address

## Step 2: Add Email Service

1. Go to **Email Services** in dashboard
2. Click **Add New Service**
3. Choose your email provider:
   - Gmail (recommended for testing)
   - Outlook
   - Yahoo
   - Or any SMTP service
4. Click **Connect Account**
5. Follow the OAuth flow to connect your email
6. Note your **Service ID** (e.g., `service_abc123`)

## Step 3: Create Email Templates

### Template 1: Complaint Template

1. Go to **Email Templates** in dashboard
2. Click **Create New Template**
3. Name it: `Complaint Notification`
4. Set up the template:

**Subject:**
```
{{subject}}
```

**Content:**
```
COMPLAINT SUBMISSION
==================================================

Tenant ID: {{tenant_id}}
Category: {{category}}
Urgency: {{urgency}}
Timestamp: {{timestamp}}

DESCRIPTION:
{{description}}

==================================================
This is an automated message from MARK - Real Estate Management Assistant.
```

5. Click **Save**
6. Note your **Template ID** (e.g., `template_xyz789`)

### Template 2: Maintenance Template

1. Click **Create New Template** again
2. Name it: `Maintenance Request`
3. Set up the template:

**Subject:**
```
{{subject}}
```

**Content:**
```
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
This is an automated message from MARK - Real Estate Management Assistant.
```

4. Click **Save**
5. Note your **Template ID** (e.g., `template_abc456`)

## Step 4: Get Your API Keys

1. Go to **Account** → **General**
2. Find your **Public Key** (e.g., `user_abc123xyz`)
3. (Optional) Find your **Private Key** for rate limiting bypass

## Step 5: Configure MARK

Add these to your `.env` file:

```env
# EmailJS Configuration
EMAILJS_SERVICE_ID=service_abc123
EMAILJS_TEMPLATE_COMPLAINT=template_xyz789
EMAILJS_TEMPLATE_MAINTENANCE=template_abc456
EMAILJS_PUBLIC_KEY=user_abc123xyz
EMAILJS_PRIVATE_KEY=your_private_key_here  # Optional
```

Replace with your actual IDs from EmailJS dashboard.

## Step 6: Test the Integration

Run the test script:

```bash
python test_emailjs.py
```

This will:
1. Send a test complaint email
2. Send a test maintenance request email
3. Verify both were sent successfully

Check your email inbox for the test emails!

## Email Routing

MARK will send emails to:
- **Complaints** → Your connected email address
- **Maintenance** → Your connected email address

To send to different addresses, update the templates in EmailJS dashboard to use different recipient addresses.

## Free Tier Limits

EmailJS Free Tier:
- ✅ 200 emails per month
- ✅ 2 email services
- ✅ 2 email templates
- ✅ Basic support

For production with more emails, upgrade to paid plan.

## Troubleshooting

### "EmailJS not configured"
- Check your `.env` file has all 4 required variables
- Restart MARK after updating `.env`

### "Failed to send email"
- Check your EmailJS service is connected
- Verify template IDs are correct
- Check you haven't exceeded free tier limit (200/month)
- Look at EmailJS dashboard for error logs

### Emails not arriving
- Check spam folder
- Verify email service is connected in EmailJS dashboard
- Test sending from EmailJS dashboard directly
- Check template configuration

### Rate limiting
- Free tier: 200 emails/month
- Add `EMAILJS_PRIVATE_KEY` to bypass rate limiting
- Or upgrade to paid plan

## Advanced Configuration

### Custom Recipient Addresses

Edit templates in EmailJS dashboard to send to specific addresses:

**To field in template:**
```
management@yourcompany.com
```

Or use template variables:
```
{{to_email}}
```

Then pass `to_email` in template params.

### Email Formatting

EmailJS supports:
- Plain text (current)
- HTML emails (upgrade template)
- Attachments (paid plans)
- CC/BCC (in template settings)

### Multiple Recipients

In template settings, add multiple emails:
```
management@company.com, supervisor@company.com
```

## Testing Without EmailJS

If you don't want to set up EmailJS yet, MARK will simulate email sending:

```
⚠️ EmailJS not configured - simulating email send
✅ Email simulated (EmailJS not configured)
```

The system will work, but no real emails will be sent.

## Production Checklist

Before going live:

- [ ] EmailJS account created
- [ ] Email service connected
- [ ] Both templates created (complaint + maintenance)
- [ ] API keys added to `.env`
- [ ] Test emails sent successfully
- [ ] Verified emails arrive in inbox
- [ ] Checked spam folder settings
- [ ] Monitored usage (stay under 200/month or upgrade)

## Cost

- **Free**: 200 emails/month
- **Personal**: $7/month - 1,000 emails
- **Professional**: $15/month - 5,000 emails
- **Enterprise**: Custom pricing

For most real estate properties, free tier is sufficient!

## Support

- EmailJS Docs: https://www.emailjs.com/docs/
- EmailJS Dashboard: https://dashboard.emailjs.com/
- MARK Issues: Check logs in `logs/chatbot.log`

---

**Next Steps:**
1. Create EmailJS account
2. Set up email service
3. Create 2 templates
4. Add keys to `.env`
5. Run `python test_emailjs.py`
6. Start using MARK with real emails! 📧
