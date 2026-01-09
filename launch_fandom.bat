@echo off
setlocal
title Fandom Perfection Launcher v2.0 (Production)
color 0b

echo [!] Cleaning up existing processes...
:: Kill ONLY processes that are LISTENING on our ports
for /f "tokens=5" %%a in ('netstat -aon ^| findStr /R /C:":3000 .* LISTENING"') do (
    taskkill /f /pid %%a >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -aon ^| findStr /R /C:":3001 .* LISTENING"') do (
    taskkill /f /pid %%a >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -aon ^| findStr /R /C:":1337 .* LISTENING"') do (
    taskkill /f /pid %%a >nul 2>&1
)

:: DEEP CLEAN Next.js cache to fix "Failed to write app endpoint" errors after move
echo [!] Cleaning Next.js cache...
if exist "frontend\.next" (
    rmdir /s /q "frontend\.next" >nul 2>&1
)

echo.
echo ==================================================
echo       FANDOM PERFECTION IS STARTING...
echo ==================================================
echo.

:: Start the Python backend
echo [1/2] Launching Backend...
start /b cmd /c "cd backend && venv\Scripts\python server.py"

:: Start the Web Frontend
echo [2/2] Launching Frontend...
echo.
echo [INFO] Close this window to stop everything.
echo.

:: Automatically open the browser after a short delay
start /b cmd /c "timeout /t 8 >nul && start http://localhost:3000"

cd frontend
:: Launching via npx to ensure we use the local installation
npx next dev
