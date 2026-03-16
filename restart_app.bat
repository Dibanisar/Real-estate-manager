@echo off
echo ============================================================
echo Stopping all Python processes...
echo ============================================================
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo.
echo ============================================================
echo Starting Real Estate Chatbot...
echo ============================================================
echo.

python start_chatbot.py

pause
