@echo off
echo Starting CodeCache Dashboard (Final Version)...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)

echo Installing dependencies...

REM Install backend dependencies
echo Installing backend dependencies...
cd backend
pip install Flask Flask-SocketIO Flask-CORS requests
if errorlevel 1 (
    echo Failed to install backend dependencies
    pause
    exit /b 1
)

REM Start backend
echo Starting backend server...
start "CodeCache Backend" cmd /k "python app_final.py"

REM Wait for backend to start
timeout /t 3 /nobreak >nul

REM Install frontend dependencies
echo Installing frontend dependencies...
cd ..\frontend
npm install
if errorlevel 1 (
    echo Failed to install frontend dependencies
    pause
    exit /b 1
)

REM Start frontend
echo Starting frontend...
start "CodeCache Frontend" cmd /k "npm start"

echo.
echo ========================================
echo CodeCache Dashboard is starting...
echo ========================================
echo.
echo Backend:  http://localhost:5000
echo Frontend: http://localhost:3000
echo.
echo Features:
echo - Real-time statistics updates
echo - Dark/light mode toggle
echo - Interactive charts
echo - Recent files list
echo - Responsive design
echo.
echo Press any key to exit this window...
pause >nul
