@echo off
REM ====================================================================
REM RAG System Auto Start Script (Basic UI)
REM ====================================================================

chcp 65001 >nul
echo.
echo ========================================
echo    RAG System (Basic UI)
echo ========================================
echo.

cd /d C:\Users\hyeon\Desktop\projrct\251105

echo [1/3] Checking Ollama...
curl -s http://127.0.0.1:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo   [WARNING] Ollama is not running
    start /B ollama serve
    timeout /t 5 /nobreak >nul
)
echo   [OK] Ollama is running

echo.
echo [2/3] Starting RAG System (Basic UI)...
start "RAG System Basic" venv311\Scripts\python.exe app.py

timeout /t 5 /nobreak >nul

echo [3/3] Opening browser...
start http://localhost:7860

echo.
echo [SUCCESS] System started!
echo    URL: http://localhost:7860
echo.

pause
