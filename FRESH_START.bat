@echo off
cls
echo ====================================================================
echo MARK - Real Estate Assistant
echo ====================================================================
echo.
echo Step 1: Stopping all Python processes...
taskkill /F /IM python.exe 2>nul
if %errorlevel% == 0 (
    echo    Done! Waiting 3 seconds...
    timeout /t 3 /nobreak >nul
) else (
    echo    No Python processes found
)

echo.
echo Step 2: Checking ChromaDB...
if exist "chroma_db" (
    echo    ✓ ChromaDB database found
) else (
    echo    X ChromaDB not found
    echo    Run: python scripts/load_lease_chromadb.py "data/Africrest Lease And House Rules.pdf"
)

echo.
echo Step 3: Starting MARK (will find available port automatically)...
echo.
echo ====================================================================
echo IMPORTANT: 
echo 1. MARK will automatically find an available port
echo 2. Your browser will open automatically
echo 3. Close ALL old browser tabs with localhost
echo ====================================================================
echo.
timeout /t 2 /nobreak >nul

python start_mark.py

pause
