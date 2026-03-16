# ✅ EmailJS Dynamic Emails - Ready!

## What Changed

MARK now supports sending emails with just ONE simple universal template instead of needing separate templates for complaints and maintenance.

## Your Current Setup

You already have:
- ✅ Service ID: `service_3hl52fv`
- ✅ Public Key: `GpsO2JIB6U3pzwzXX`
- ✅ Private Key: `Ni1zzovafVzjLXDPUevXl`

## What You Need (2 Minutes)

### Step 1: Create ONE Universal Template

1. Go to https://dashboard.emailjs.com/admin/templates
2. Click **Create New Template**
3. Name: `Universal Notification`

**Template Fields:**

**To Email:**
```
{{to_email}}
```

**Subject:**
```
{{subject}}
```

**Content:**
```
{{message}}
```

That's it! Just 3 variables.

4. Save and copy the Template ID (e.g., `template_abc123`)

### Step 2: Update .env

Replace these lines in your `.env`:

```env
EMAILJS_TEMPLATE_COMPLAINT=template_abc123
EMAILJS_TEMPLATE_MAINTENANCE=template_abc123
EMAILJS_TO_EMAIL=your_email@example.com
```

Use the SAME template ID for both lines!

### Step 3: Test

```bash
python test_emailjs.py
```

You should see:
```
✅ Complaint sent successfully to your_email@example.com
✅ Maintenance request sent successfully to your_email@example.com
```

Check your inbox! 📧

## How It Works

### Universal Template Approach

Instead of creating complex templates with many fields, we use ONE simple template that just passes through 3 things:

1. **to_email** - Where to send (your email)
2. **subject** - Email subject (e.g., `[COMPLAINT] NOISE`)
3. **message** - Full email body (formatted by MARK)

MARK formats the email content dynamically:

```
COMPLAINT SUBMISSION
==================================================

Tenant ID: T001
Category: NOISE
Urgency: HIGH
Timestamp: 2026-03-01 20:00:00

DESCRIPTION:
My neighbor plays loud music every night after 11pm.

==================================================
This is an automated message from MARK.
```

Then EmailJS just delivers it!

## Benefits

✅ **One Template** - Works for both complaints and maintenance
✅ **Dynamic Content** - MARK formats everything
✅ **Easy Setup** - 2 minutes instead of 10
✅ **Flexible** - Easy to change email format in code
✅ **No Template Editing** - Update email format without touching EmailJS

## Example Emails

### Complaint Email
```
To: your_email@example.com
Subject: [COMPLAINT] NOISE

COMPLAINT SUBMISSION
==================================================
Tenant ID: T001
Category: NOISE
Urgency: HIGH
...
```

### Maintenance Email
```
To: your_email@example.com
Subject: [MAINTENANCE] PLUMBING

MAINTENANCE REQUEST
==================================================
Tenant ID: T001
Issue Type: PLUMBING
Location: kitchen
...
```

## Testing

```bash
python test_emailjs.py
```

Expected output:
```
✅ EmailJS is configured
   Service ID: service_3hl52fv
   ...

📧 Sending complaint...
✅ Complaint sent successfully to your_email@example.com

🔧 Sending maintenance request...
✅ Maintenance request sent successfully to your_email@example.com

📬 Check your email inbox!
```

## Troubleshooting

### "Template not found"
- Make sure you created the template in EmailJS dashboard
- Copy the correct Template ID
- Update both COMPLAINT and MAINTENANCE lines in .env with the same ID

### "To email is required"
- Add `EMAILJS_TO_EMAIL=your_email@example.com` to .env
- Use your real email address

### Still not working?
- Check all 3 template fields are set: `to_email`, `subject`, `message`
- Verify Service ID and Public Key are correct
- Check EmailJS dashboard for error logs

## Production Ready

Once configured:
- ✅ Real emails sent to your inbox
- ✅ Complaints and maintenance requests tracked
- ✅ Full Langfuse tracing
- ✅ SMTP fallback if EmailJS fails
- ✅ 200 free emails per month

## Next Steps

1. Create universal template (2 min)
2. Update .env with template ID and your email
3. Run `python test_emailjs.py`
4. Check inbox
5. Start using MARK with real emails! 🎉

---

**Status:** ✅ Ready to configure
**Time:** 2 minutes
**Templates Needed:** 1 (universal)
