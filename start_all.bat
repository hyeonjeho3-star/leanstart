@echo off
REM ====================================================================
REM NH RAG System - Start All (Backend + Frontend)
REM ====================================================================

chcp 65001 >nul
echo.
echo ========================================
echo    NH RAG System Starting
echo ========================================
echo.

cd /d C:\Users\hyeon\Desktop\projrct\251105

echo Starting Backend and Frontend in separate windows...
echo.

REM Start Backend in new window
echo [1/2] Starting Backend...
start "NH RAG Backend" cmd /c start_backend.bat

echo   Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

REM Start Frontend in new window
echo [2/2] Starting Frontend...
start "NH RAG Frontend" cmd /c start_frontend.bat

echo.
echo ========================================
echo [SUCCESS] System Started!
echo ========================================
echo.
echo Two new windows have been opened:
echo   1. NH RAG Backend  (Port 8000)
echo   2. NH RAG Frontend (Port 3000)
echo.
echo Wait for both servers to start, then:
echo   Open browser: http://localhost:3000
echo.
echo To stop: Close both windows or press Ctrl+C
echo ========================================
echo.

pause
