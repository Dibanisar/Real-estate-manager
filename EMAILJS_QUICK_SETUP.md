# 📧 EmailJS Quick Setup (No Templates Needed!)

## Super Simple Setup - 3 Minutes

Since you already have your Service ID and Public Key, you just need to create ONE simple template.

## Step 1: Create Universal Template

1. Go to https://dashboard.emailjs.com/admin/templates
2. Click **Create New Template**
3. Name it: `Universal Notification`

### Template Configuration:

**To Email:**
```
{{to_email}}
```

**From Name:**
```
MARK - Real Estate Assistant
```

**Subject:**
```
{{subject}}
```

**Content (Message):**
```
{{message}}
```

That's it! Just 3 fields: `to_email`, `subject`, and `message`.

4. Click **Save**
5. Copy the **Template ID** (e.g., `template_abc123`)

## Step 2: Update .env

Add these 2 lines to your `.env`:

```env
EMAILJS_TEMPLATE_COMPLAINT=template_abc123
EMAILJS_TEMPLATE_MAINTENANCE=template_abc123
EMAILJS_TO_EMAIL=your_email@example.com
```

Use the SAME template ID for both! And set your email address.

## Step 3: Test

```bash
python test_emailjs.py
```

Check your inbox! 📧

## Why This Works

The template is universal - it just passes through whatever we send:
- `to_email` → Your email address
- `subject` → `[COMPLAINT] NOISE` or `[MAINTENANCE] PLUMBING`
- `message` → Full formatted complaint/maintenance details

MARK formats the email content dynamically, and EmailJS just delivers it!

## Your Current Config

You already have:
- ✅ `EMAILJS_SERVICE_ID=service_3hl52fv`
- ✅ `EMAILJS_PUBLIC_KEY=GpsO2JIB6U3pzwzXX`
- ✅ `EMAILJS_PRIVATE_KEY=Ni1zzovafVzjLXDPUevXl`

Just need:
- ⏳ Create 1 template (2 minutes)
- ⏳ Add template ID to .env
- ⏳ Add your email to .env

Done! 🎉
