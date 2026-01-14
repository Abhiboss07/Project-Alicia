@echo off
cd /d "%~dp0"

echo ==========================================
echo   Launching Alicia Desktop AI
echo ==========================================

REM Start backend
cd backend
start "Alicia Backend" cmd /k "venv\Scripts\python.exe main.py"

echo Waiting for backend to start...
timeout /t 5 /nobreak >nul

REM Start frontend
cd ..\frontend
start /min "Alicia Frontend" cmd /c "npm run dev"

echo Waiting for frontend to start...
timeout /t 8 /nobreak >nul

REM Launch Electron
cd ..\electron
start "Alicia Desktop" cmd /c "npm start"

echo.
echo ==========================================
echo   Alicia is launching!
echo   Backend: http://localhost:8000
echo   Frontend: http://localhost:5173
echo ==========================================
