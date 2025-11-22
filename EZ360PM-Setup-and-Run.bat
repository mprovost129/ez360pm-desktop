@echo off
title EZ360PM Desktop - Setup and Run (Clean)
echo.
echo === EZ360PM Desktop - Setup and Run (Clean) ===
echo.

cd /d "%~dp0"

IF EXIST ".venv" (
    echo Removing existing virtual environment...
    rmdir /S /Q ".venv"
)

echo [1/3] Creating virtual environment...
py -3 -m venv .venv
IF ERRORLEVEL 1 (
    echo Failed to create virtual environment. Make sure Python is installed and 'py' is on PATH.
    pause
    exit /b 1
)

echo [2/3] Installing EZ360PM in editable mode...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\pip.exe" install -e .

IF ERRORLEVEL 1 (
    echo.
    echo Installation failed. Check the messages above.
    pause
    exit /b 1
)

echo.
echo [3/3] Launching EZ360PM Desktop...
".venv\Scripts\python.exe" -m ez360pm

echo.
echo EZ360PM Desktop has exited.
pause
