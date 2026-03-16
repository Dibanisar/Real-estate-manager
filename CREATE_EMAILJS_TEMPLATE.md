# 📧 Create EmailJS Template - 2 Minutes

## You're Almost Done!

You have:
- ✅ Service ID: `service_3hl52fv`
- ✅ Public Key: `GpsO2JIB6U3pzwzXX`
- ✅ Email: `mlondidlamini28@gmail.com`

You just need to create ONE template!

## Step-by-Step

### 1. Go to EmailJS Dashboard
https://dashboard.emailjs.com/admin/templates

### 2. Click "Create New Template"

### 3. Fill in These Fields:

**Template Name:**
```
Universal Notification
```

**To Email:**
```
{{to_email}}
```

**From Name:**
```
MARK Assistant
```

**Subject:**
```
{{subject}}
```

**Content (Message):**
```
{{message}}
```

### 4. Save Template

Click "Save" button

### 5. Copy Template ID

You'll see something like: `template_abc123xyz`

Copy this ID!

### 6. Update .env

Open your `.env` file and replace BOTH lines:

```env
EMAILJS_TEMPLATE_COMPLAINT=template_abc123xyz
EMAILJS_TEMPLATE_MAINTENANCE=template_abc123xyz
```

Use YOUR template ID (the one you just copied)!

### 7. Test

```bash
python test_emailjs.py
```

### 8. Check Email

Check `mlondidlamini28@gmail.com` inbox!

## That's It!

The template just has 3 variables:
- `{{to_email}}` - Where to send
- `{{subject}}` - Email subject
- `{{message}}` - Email body

MARK will fill these in automatically with the complaint/maintenance details!

---

**Time:** 2 minutes
**Templates Needed:** 1
**Your Email:** mlondidlamini28@gmail.com
