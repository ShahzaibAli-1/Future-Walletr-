@echo off
REM Future Wallet - Quick Start Script for Windows

echo ================================
echo Future Wallet - Starting Services
echo ================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js is not installed
    exit /b 1
)

echo.
echo Installing backend dependencies...
cd backend
pip install -r requirements.txt
pip install -e ..

echo.
echo Installing frontend dependencies...
cd ..\frontend
call npm install

echo.
echo ================================
echo Starting Backend Server...
echo ================================
cd ..\backend
start "Future Wallet Backend" cmd /k "python main.py"

timeout /t 3 /nobreak >nul

echo.
echo ================================
echo Starting Frontend Server...
echo ================================
cd ..\frontend
start "Future Wallet Frontend" cmd /k "npm run dev"

echo.
echo ================================
echo Services Started Successfully!
echo ================================
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo.
echo Close the terminal windows to stop the services
echo.

pause
