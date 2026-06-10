@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ============================================================
echo    Email to Excel Automator - Starting...
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add to PATH
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js and add to PATH
    pause
    exit /b 1
)

echo ✓ Python and Node.js found
echo.

REM Install backend dependencies if not already installed
echo Checking backend dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo Installing Python dependencies...
    pip install -r backend\requirements.txt
    echo ✓ Backend dependencies installed
) else (
    echo ✓ Backend dependencies already installed
)
echo.

REM Install frontend dependencies if not already installed
echo Checking frontend dependencies...
if not exist "frontend\node_modules" (
    echo Installing Node.js dependencies...
    cd frontend
    npm install
    cd ..
    echo ✓ Frontend dependencies installed
) else (
    echo ✓ Frontend dependencies already installed
)
echo.

echo ============================================================
echo    Starting Services...
echo ============================================================
echo.
echo [1] Starting Backend Server (FastAPI on port 8000)...
start "Backend Server" cmd /k "python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --log-level info"

timeout /t 3 /nobreak > NUL

echo [2] Starting Frontend (React on port 5173)...
start "Frontend Server" cmd /k "cd frontend && npm run dev -- --host"

timeout /t 4 /nobreak > NUL

echo.
echo ============================================================
echo    Opening App in Browser...
echo ============================================================
echo.
start http://localhost:5173

echo.
echo ✓ Both services are starting...
echo   - Frontend:    http://localhost:5173
echo   - Backend API: http://localhost:8000/api/health
echo.
echo NOTE: Keep all windows open. Close them to stop servers.
echo       If you see errors, make sure both black windows say "running"
echo.
pause
