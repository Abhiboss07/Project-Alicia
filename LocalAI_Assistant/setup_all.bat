@echo off
cd /d "%~dp0"
echo ==========================================
echo    Local 3D AI Assistant - Setup Script
echo ==========================================

echo [1/4] Creating Python Virtual Environment...
cd backend

REM Use Python 3.11 specifically
set PYTHON_PATH=C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\python.exe

if not exist "%PYTHON_PATH%" (
    echo ERROR: Python 3.11 not found at %PYTHON_PATH%
    echo Please install Python 3.11 first!
    pause
    exit /b 1
)

echo Using Python: %PYTHON_PATH%
"%PYTHON_PATH%" -m venv venv
call venv\Scripts\activate

echo [2/4] Installing Backend Dependencies...
python.exe -m pip install --upgrade pip
pip install -r requirements.txt

echo [3/4] Installing Frontend Dependencies...
cd ..\frontend
call npm install
call npm install @react-three/fiber @react-three/drei @pixiv/three-vrm three framer-motion @react-three/postprocessing

echo.
echo ==========================================
echo    Setup Complete!
echo    To run the app, execute: run_app.bat
echo ==========================================
pause
