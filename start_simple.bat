@echo off
cd /d C:\Users\hyeon\Desktop\projrct\251105
start "RAG System" venv311\Scripts\python.exe app_advanced.py
timeout /t 3 >nul
start http://localhost:7860
