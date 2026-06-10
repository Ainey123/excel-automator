@echo off
echo ========================================================
echo   Starting Fast Engineering Ticket Tracker Dashboard
echo ========================================================
echo.
echo Please wait while the local server starts up...
echo A browser window will automatically open.
echo.
cd /d "c:\Users\SL LAPTOP\Desktop\Ainy\ticket-tracker-app"
set PATH=%PATH%;C:\Program Files\nodejs\
start http://localhost:3000
npm run dev
