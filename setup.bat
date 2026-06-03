@echo off
chcp 65001 >nul
echo ============================================
echo   Night Economy GIS - Backend Init
echo ============================================
echo.

REM ── Step 0: Find a working Python ───────────────────────
set PYTHON_EXE=

REM Priority 1: existing venv Python
if exist "venv\Scripts\python.exe" (
    set PYTHON_EXE=venv\Scripts\python.exe
    echo [INFO] Using existing venv Python
    goto :found_python
)

REM Priority 2: system PATH python (skip Microsoft Store stubs)
python --version >nul 2>&1
if %errorlevel% equ 0 (
    REM Make sure it's not the Store stub
    python -c "import sys; sys.exit(0)" >nul 2>&1
    if %errorlevel% equ 0 (
        set PYTHON_EXE=python
        goto :found_python
    )
)

REM Priority 3: QGIS bundled Python
if exist "C:\QGIS\apps\Python312\python.exe" (
    set PYTHON_EXE=C:\QGIS\apps\Python312\python.exe
    echo [INFO] Using QGIS Python
    goto :found_python
)

REM Priority 4: common install locations
for %%p in (
    "C:\Python312\python.exe"
    "C:\Python311\python.exe"
    "%LocalAppData%\Programs\Python\Python312\python.exe"
    "%LocalAppData%\Programs\Python\Python311\python.exe"
) do (
    if exist %%p (
        set PYTHON_EXE=%%~p
        goto :found_python
    )
)

echo [ERROR] Python not found! Please install from python.org
echo Download: https://www.python.org/downloads/
pause
exit /b 1

:found_python
echo [INFO] Python: %PYTHON_EXE%

REM ── Step 1: Create venv if it doesn't exist ─────────────
if exist "venv\Scripts\python.exe" (
    echo [1/3] venv already exists, skipping creation
    goto :install_deps
)

echo [1/3] Creating virtual environment venv ...
%PYTHON_EXE% -m venv venv
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

REM ── Step 2: Install dependencies ────────────────────────
:install_deps
echo [2/3] Installing dependencies ...
venv\Scripts\python.exe -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

REM ── Step 3: Verify ──────────────────────────────────────
echo [3/3] Verifying installation ...
venv\Scripts\python.exe -c "import fastapi, uvicorn, asyncpg, pydantic; print('All dependencies imported successfully!')"

echo.
echo ============================================
echo   Init complete! Run the following to start:
echo   venv\Scripts\activate.bat
echo   uvicorn main:app --reload --host 0.0.0.0 --port 8000
echo ============================================
pause
