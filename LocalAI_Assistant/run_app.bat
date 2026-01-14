@echo off
cd /d "%~dp0"
echo Starting Local AI Assistant...

start "Backend Server" cmd /k "cd backend && venv\Scripts\activate && python main.py"
start "Frontend Client" cmd /k "cd frontend && npm run dev"

echo System Started.
