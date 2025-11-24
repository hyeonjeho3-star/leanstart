@echo off
REM ====================================================================
REM NH RAG System - React Frontend Start Script
REM ====================================================================

chcp 65001 >nul
echo.
echo ========================================
echo    NH RAG Frontend Starting
echo ========================================
echo.

cd /d C:\Users\hyeon\Desktop\projrct\251105\frontend

REM Check Node.js
echo [1/2] Checking Node.js...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo   [ERROR] Node.js is not installed
    echo   Please install Node.js 18+ from https://nodejs.org/
    pause
    exit /b 1
)
echo   [OK] Node.js is installed

echo.
echo [2/2] Installing dependencies and starting...
if not exist "node_modules" (
    echo   Installing npm packages... (This may take a while)
    call npm install --legacy-peer-deps
) else (
    echo   [OK] Dependencies already installed
)

echo.
echo ========================================
echo [SUCCESS] Frontend is starting!
echo ========================================
echo.
echo   Frontend:  http://localhost:3000
echo   Backend:   http://localhost:8000
echo.
echo   Press Ctrl+C to stop the server
echo ========================================
echo.

REM Start React dev server
call npm start

pause
