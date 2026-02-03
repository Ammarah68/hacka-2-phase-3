@echo off
echo Starting RAG Chatbot Backend Server...
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo This script requires administrator privileges.
    echo Please run as administrator or check firewall settings.
    echo.
    pause
    exit /b 1
)

echo Attempting to start the server...
cd /d "%~dp0"

REM Kill any existing Python processes that might be using the port
echo Terminating any existing Python processes...
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I /N "python.exe">NUL
if "%ERRORLEVEL%"=="0" taskkill /F /IM python.exe 2>nul

REM Start the server
echo Starting server...
python run_server.py

pause