@echo off
echo Managing existing processes...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    if not "%%a"=="" (
        echo Found previous backend process %%a, terminating...
        taskkill /F /PID %%a >nul 2>&1
    )
)

echo Starting Cricket Chatbot backend...
cd /d "%~dp0backend"
start "Cricket Chatbot Backend" /min cmd /c "python api.py"

echo Starting Cricket Chatbot frontend locally...
cd /d "%~dp0frontend"
start "Cricket Chatbot Frontend" /min cmd /c "npm run dev"

timeout /t 5 /nobreak > NUL

echo Opening the Chatbot in your browser...
start http://localhost:5173/
