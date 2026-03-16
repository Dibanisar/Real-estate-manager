# Fix "Weaviate Setup" Error

## The Problem

You're seeing: "I understand you have a lease question. (Lease Q&A requires Weaviate setup)"

This is an **old cached version** in your browser. The code is actually working correctly!

## ✅ Proof It's Working

I just tested it and got this response:
```
Question: What is the pet policy?

Response: The pet policy is outlined in Section 16.1.16 and Section 16.1.17 
of the lease. If pets are permitted on the premises (as indicated in item 
1.11 of the schedule), the tenant must ensure that the pets do not cause 
any damage to the property...
```

**✅ SUCCESS: Lease Q&A is working!**

## 🔧 Solution

### Step 1: Stop ALL Python Processes
```bash
taskkill /F /IM python.exe
```

### Step 2: Close ALL Browser Tabs
- Close all tabs with localhost:7861
- Close all tabs with 127.0.0.1:7861

### Step 3: Clear Browser Cache (Important!)
**Chrome/Edge:**
- Press `Ctrl + Shift + Delete`
- Select "Cached images and files"
- Click "Clear data"

**Or use Incognito/Private mode:**
- `Ctrl + Shift + N` (Chrome)
- `Ctrl + Shift + P` (Edge/Firefox)

### Step 4: Restart the App
```bash
python start_chatbot.py
```

### Step 5: Open Fresh Browser Tab
- Wait for "Running on local URL: http://127.0.0.1:7861"
- Open a **NEW** browser tab (or incognito window)
- Go to: http://127.0.0.1:7861

## 🎯 Test It

1. Enter Tenant ID: `T001`
2. Ask: "What is the pet policy?"
3. You should get a detailed answer about pets (not an error!)

## Still Seeing the Error?

### Check Which File Is Running

Run this to see what's actually running:
```bash
python test_app_response.py
```

You should see:
```
✅ SUCCESS: Lease Q&A is working!
```

If you see this, then the **code is fine** - it's just your browser cache.

### Nuclear Option: Use Different Port

If browser cache won't clear, use a different port:

1. Open `src/app.py`
2. Find line 256: `server_port=7861`
3. Change to: `server_port=7862`
4. Restart: `python src/app.py`
5. Open: http://127.0.0.1:7862

## Why This Happened

You had multiple versions of the app running:
- Old version on port 7861 (with Weaviate error)
- New version trying to start but port was taken

The browser cached the old version's JavaScript/HTML.

## Verification

After restarting, you should see in the terminal:
```
✅ OpenAI API key configured
✅ ChromaDB lease database ready
🚀 Starting at http://127.0.0.1:7861
```

And when you ask a lease question, you should get a real answer, not an error!
