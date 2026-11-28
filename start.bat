@echo off
REM ===========================================================
REM  Campus Dining Dashboard - one-click start for Windows
REM  Double-click this file. It sets everything up the first
REM  time (about a minute) and then opens the site.
REM ===========================================================
cd /d "%~dp0"
title Campus Dining Dashboard
echo.
echo  ===== Fisk Campus Dining Dashboard =====
echo.

REM ---- find Python (the "py" launcher first, then "python") ----
set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul && set "PY=python"
if not defined PY (
    echo  [!] Python 3.9 or newer was not found.
    echo      Install it from https://www.python.org/downloads/
    echo      IMPORTANT: check the box "Add python.exe to PATH" during install.
    echo      Then double-click start.bat again.
    echo.
    pause
    exit /b 1
)

REM ---- make the virtual environment the first time ----
if not exist ".venv\Scripts\python.exe" (
    echo  [1/3] Creating a virtual environment ^(first time only^)...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo  [!] Could not create the virtual environment.
        pause
        exit /b 1
    )
) else (
    echo  [1/3] Virtual environment found.
)

REM ---- install packages ----
echo  [2/3] Installing packages ^(needs internet the first time^)...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
    echo  [!] Package install failed. Check your internet connection and try again.
    pause
    exit /b 1
)

REM ---- start the app ----
echo  [3/3] Starting the app. Your browser should open by itself.
echo        Keep this window open while you use the site. Close it to stop.
".venv\Scripts\python.exe" run.py --open
pause
