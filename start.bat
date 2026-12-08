@echo off
title LessonIZI - tutor search platform

REM Switch the console to UTF-8 so Python's Russian output shows correctly.
REM Safe now: this .bat file itself is pure ASCII.
chcp 65001 >nul

REM ============================================================
REM  LessonIZI launcher.
REM  All text is ASCII on purpose: cmd.exe reads .bat files in
REM  the OEM codepage (cp866), so Cyrillic breaks the parsing.
REM ============================================================

REM Go to the project folder (where this file is)
cd /d "%~dp0"

REM -- 1. Find Python ------------------------------------------
set "PY="
py --version >nul 2>&1 && set "PY=py"
if not defined PY (
    python --version >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo [X] Python not found. Install it from python.org and run this file again.
    pause
    exit /b 1
)
echo [1/6] Python found: %PY%

REM -- 2. Virtual environment ----------------------------------
if not exist ".venv\Scripts\python.exe" (
    echo [2/6] Creating virtual environment .venv ...
    %PY% -m venv .venv
) else (
    echo [2/6] Virtual environment OK.
)
set "VPY=.venv\Scripts\python.exe"

REM -- 3. Dependencies (Django, Pillow) ------------------------
%VPY% -c "import django" >nul 2>&1
if errorlevel 1 (
    echo [3/6] Installing dependencies from requirements.txt ...
    %VPY% -m pip install -r requirements.txt
) else (
    echo [3/6] Dependencies OK.
)

REM -- 4. Database migrations ----------------------------------
echo [4/6] Applying database migrations ...
%VPY% manage.py makemigrations
%VPY% manage.py migrate

REM -- 5. Demo data (optional) --------------------------------
echo.
set "SEED="
set /p "SEED=Seed demo data - 11 tutors with photos, students, requests, reviews? [y/n]: "
if /i "%SEED%"=="y" %VPY% manage.py seed_demo
echo.
echo [5/6] Data ready.

REM -- setup mode: prepare everything and exit -----------------
if /i "%~1"=="setup" (
    echo.
    echo Setup complete. Server not started ^(setup mode^).
    echo Run this file again without arguments to start the site.
    pause
    exit /b 0
)

REM -- 6. Start the server ------------------------------------
echo.
echo ============================================================
echo   Ready! Open in your browser:
echo       http://127.0.0.1:8000
echo.
echo   Demo accounts:
echo       admin     - admin / admin12345
echo       tutor     - karpukhina / tutor12345
echo       student   - petya / student12345
echo.
echo   To stop the server press Ctrl + C in this window.
echo ============================================================
echo.
echo [6/6] Starting Django development server ...
%VPY% manage.py runserver

pause