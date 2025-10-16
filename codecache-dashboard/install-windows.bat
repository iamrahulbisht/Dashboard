@echo off
echo Installing CodeCache Dashboard on Windows...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Python found. Installing dependencies...

REM Install backend dependencies (using simple requirements first)
cd backend
echo Installing backend dependencies...
pip install -r requirements-simple.txt

if errorlevel 1 (
    echo Failed to install backend dependencies
    echo Trying alternative approach...
    pip install Flask Flask-SocketIO Flask-CORS requests zeroconf
)

cd ..

REM Install frontend dependencies
cd frontend
echo Installing frontend dependencies...
npm install

if errorlevel 1 (
    echo Failed to install frontend dependencies
    echo Please ensure Node.js is installed from https://nodejs.org
    pause
    exit /b 1
)

cd ..

echo.
echo Installation completed successfully!
echo.
echo To start the application:
echo 1. Run: start.bat
echo 2. Or manually: 
echo    - Backend: cd backend && python app.py
echo    - Frontend: cd frontend && npm start
echo.
pause
