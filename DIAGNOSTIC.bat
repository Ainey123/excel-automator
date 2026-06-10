@echo off
REM Quick diagnostic script to check what's wrong with connection

echo ============================================================
echo    Connection Diagnostic Tool
echo ============================================================
echo.

echo Checking if ports are in use...
netstat -ano | find "8000" >nul
if errorlevel 1 (
    echo ✗ Port 8000 (Backend) is NOT in use - backend may not be running
) else (
    echo ✓ Port 8000 (Backend) is in use
)

netstat -ano | find "5173" >nul
if errorlevel 1 (
    echo ✗ Port 5173 (Frontend) is NOT in use - frontend may not be running
) else (
    echo ✓ Port 5173 (Frontend) is in use
)

echo.
echo Testing Backend API directly...
echo Trying to reach: http://localhost:8000/api/settings
powershell -NoExit -Command "try { Invoke-WebRequest -Uri 'http://localhost:8000/api/settings' -ErrorAction Stop; Write-Host '✓ Backend is responding' -ForegroundColor Green } catch { Write-Host '✗ Backend is NOT responding - see error:' -ForegroundColor Red; $_ }"

pause
