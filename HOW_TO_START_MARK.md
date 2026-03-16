# 🚀 How to Start MARK

## Easiest Way (Recommended)

### Option 1: Use the Smart Startup Script
```bash
python start_mark.py
```

This script will:
- ✅ Check all prerequisites
- ✅ Automatically find an available port
- ✅ Open your browser
- ✅ Show helpful tips

### Option 2: Double-Click the Batch File
```
FRESH_START.bat
```

This will:
- ✅ Stop old Python processes
- ✅ Start MARK with auto port detection
- ✅ Open your browser

## What You'll See

```
======================================================================
🏠 MARK - Real Estate Management Assistant
======================================================================

Checking prerequisites...
✅ Python version OK
✅ OpenAI API key configured
✅ ChromaDB database found

Finding available port...
✅ Using port: 7863

======================================================================
🚀 Starting MARK at http://127.0.0.1:7863
======================================================================

💡 Tips:
   - Enter your Tenant ID (T001-T012)
   - Ask MARK anything about your lease
   - File complaints or request maintenance
   - Press Ctrl+C to stop

======================================================================
```

## If Port is Busy

The script automatically finds the next available port:
- Tries 7860, 7861, 7862, 7863... up to 7880
- Shows you which port it's using
- Opens browser to correct URL

## Manual Start (If Needed)

If the scripts don't work, you can start manually:

```bash
# Stop old processes
taskkill /F /IM python.exe

# Start on specific port
python src/app.py
```

## Troubleshooting

### "Could not find available port"
**Solution**: Close other applications or restart computer

### "OpenAI API key not configured"
**Solution**: 
```bash
python setup_api_key.py
```

### "ChromaDB not initialized"
**Solution** (optional - for Lease Q&A):
```bash
python scripts/load_lease_chromadb.py "data/Africrest Lease And House Rules.pdf"
```

### Browser doesn't open
**Solution**: Manually go to the URL shown in terminal
```
http://127.0.0.1:7863  (or whatever port is shown)
```

### Old version showing in browser
**Solution**: 
1. Close ALL browser tabs with localhost
2. Clear browser cache (Ctrl+Shift+Delete)
3. Or use Incognito mode (Ctrl+Shift+N)
4. Restart MARK

## Quick Commands

| Command | What it does |
|---------|-------------|
| `python start_mark.py` | Smart start (recommended) |
| `FRESH_START.bat` | Windows batch file |
| `python src/app.py` | Direct start |
| `Ctrl+C` | Stop MARK |

## What MARK Can Do

Once started, MARK can help with:
- 📋 Lease questions
- 👤 Personal information
- 📢 Complaints
- 🔧 Maintenance requests

## First Time Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure API key:
   ```bash
   python setup_api_key.py
   ```

3. Load lease document (optional):
   ```bash
   python scripts/load_lease_chromadb.py "data/Africrest Lease And House Rules.pdf"
   ```

4. Start MARK:
   ```bash
   python start_mark.py
   ```

## Tips

- Use Tenant IDs: T001 through T012
- MARK greets you when you start
- Short answers work ("Bathroom", "high", "yes")
- You can switch topics anytime
- Clear chat to start fresh (greeting reappears)

## Support

If you have issues:
1. Check `logs/chatbot.log` for errors
2. Verify `.env` has valid OpenAI API key
3. Make sure port isn't blocked by firewall
4. Try restarting your computer

---

**Ready to start?**
```bash
python start_mark.py
```

MARK is waiting to help! 🏠✨
