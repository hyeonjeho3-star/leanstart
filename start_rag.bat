@echo off
REM ====================================================================
REM RAG System Auto Start Script
REM ====================================================================

chcp 65001 >nul
echo.
echo ========================================
echo    RAG System Starting
echo ========================================
echo.

REM Change to project directory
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

REM Start RAG system
echo [2/3] Starting RAG System...
echo   Running app_advanced.py
echo.

start "RAG System" venv311\Scripts\python.exe app_advanced.py

REM Wait for server startup
timeout /t 5 /nobreak >nul

REM Open browser
echo [3/3] Opening browser...
start http://localhost:7860

echo.
echo ========================================
echo [SUCCESS] System started!
echo ========================================
echo.
echo   URL: http://localhost:7860
echo   To stop: Close 'RAG System' window or Ctrl+C
echo.
echo ========================================
echo.

pause
