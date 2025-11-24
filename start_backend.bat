@echo off
REM ====================================================================
REM NH RAG System - FastAPI Backend Start Script
REM ====================================================================

chcp 65001 >nul
echo.
echo ========================================
echo    NH RAG Backend Starting
echo ========================================
echo.

cd /d C:\Users\hyeon\Desktop\projrct\251105

REM Check Ollama status
echo [1/3] Checking Ollama...
curl -s http://127.0.0.1:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo   [WARNING] Ollama is not running
    echo   Starting Ollama...
    start /B ollama serve
    timeout /t 5 /nobreak >nul
    echo   [OK] Ollama started
) else (
    echo   [OK] Ollama is running
)

echo.
echo [2/3] Checking qwen2.5:7b model...
ollama list | findstr "qwen2.5:7b" >nul
if %errorlevel% neq 0 (
    echo   [WARNING] qwen2.5:7b model not found
    echo   Pulling model... (This may take a while)
    ollama pull qwen2.5:7b
)
echo   [OK] qwen2.5:7b model ready

echo.
echo [3/3] Starting FastAPI Backend...
echo   Using venv311 Python environment
echo.

REM Install FastAPI if needed (silent)
venv311\Scripts\python.exe -m pip install --quiet fastapi uvicorn python-multipart 2>nul

echo ========================================
echo [SUCCESS] Backend is starting!
echo ========================================
echo.
echo   Backend API: http://localhost:8000
echo   API Docs:    http://localhost:8000/docs
echo.
echo   Press Ctrl+C to stop the server
echo ========================================
echo.

REM Start backend in this window (not background)
venv311\Scripts\python.exe backend_api.py

pause
