@echo off
echo =========================================
echo   🌸 Launching Alicia Desktop App 🌸
echo =========================================

REM Start backend
start "Alicia Backend" cmd /k "cd /d d:\Alicia\LocalAI_Assistant\backend && venv\Scripts\activate && python main.py"

REM Wait for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend dev server (hidden)
start /min "Alicia Frontend" cmd /c "cd /d d:\Alicia\LocalAI_Assistant\frontend && npm run dev"

REM Wait for frontend to start
timeout /t 5 /nobreak >nul

REM Launch in Chrome App Mode (frameless window)
start chrome --app=http://localhost:5173 --window-size=600,900 --window-position=1200,100

echo.
echo Alicia is starting...
echo Close this window to keep her running in the background.
pause
