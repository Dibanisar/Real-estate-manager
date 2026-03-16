@echo off
cls
echo ====================================================================
echo Starting MARK - Real Estate Assistant
echo ====================================================================
echo.

REM Kill old Python processes
echo Stopping old sessions...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo.
echo Activating virtual environment...
call venv_manager\Scripts\activate.bat

echo.
echo Starting MARK...
echo.
python start_mark.py

pause
