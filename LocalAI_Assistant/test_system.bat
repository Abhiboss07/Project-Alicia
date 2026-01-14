@echo off
cd /d "%~dp0"

echo ==========================================
echo   Testing Alicia System Components
echo ==========================================

echo.
echo [1/4] Testing Python Environment...
cd backend
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run setup_all.bat first
    pause
    exit /b 1
)

venv\Scripts\python.exe --version
if errorlevel 1 (
    echo ERROR: Python not working
    pause
    exit /b 1
)

echo [2/4] Testing Python Dependencies...
venv\Scripts\python.exe -c "import fastapi, uvicorn, edge_tts" 2>nul
if errorlevel 1 (
    echo WARNING: Some Python packages missing
    echo Installing missing packages...
    venv\Scripts\pip.exe install fastapi uvicorn edge-tts pygame -q
)

echo [3/4] Testing Node.js...
cd ..\frontend
where node >nul 2>nul
if errorlevel 1 (
    echo ERROR: Node.js not found in PATH
    pause
    exit /b 1
)

node --version

echo [4/4] Testing Frontend Dependencies...
if not exist "node_modules\" (
    echo Installing frontend packages...
    call npm install
)

echo.
echo ==========================================
echo   All Tests Passed!
echo ==========================================
pause
