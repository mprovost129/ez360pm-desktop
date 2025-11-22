@echo off
title EZ360PM Desktop - Run
cd /d "%~dp0"

IF NOT EXIST ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Run EZ360PM-Setup-and-Run.bat first.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -m ez360pm
