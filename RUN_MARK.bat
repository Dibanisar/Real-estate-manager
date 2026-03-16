@echo off
echo ============================================================
echo Starting MARK - Real Estate Assistant
echo ============================================================
echo.

cd /d "%~dp0"

REM Activate virtual environment
call venv_manager\Scripts\activate.bat

REM Run the app
python src\app.py

pause
