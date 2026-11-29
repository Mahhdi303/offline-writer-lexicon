@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\pythonw.exe" (
    echo ==============================================================
    echo   First-time setup for Lexicon (Dictionary + Phrasebook)
    echo ==============================================================
    echo.

    set "PY_CMD="
    py -3.11 --version >nul 2>&1 && set "PY_CMD=py -3.11"
    if not defined PY_CMD (
        py -3.12 --version >nul 2>&1 && set "PY_CMD=py -3.12"
    )
    if not defined PY_CMD (
        python --version >nul 2>&1 && set "PY_CMD=python"
    )

    if not defined PY_CMD (
        echo [ERROR] Python 3.11 or 3.12 was not found on this computer.
        echo Download Python 3.11 from https://www.python.org/downloads/
        echo IMPORTANT: check "Add Python to PATH" during installation.
        echo.
        pause
        exit /b 1
    )

    echo [1/5] Creating virtual environment (.venv)...
    %PY_CMD% -m venv .venv
    if errorlevel 1 (
        echo Failed to create .venv.
        pause
        exit /b 1
    )

    echo [2/5] Installing Python dependencies (a few minutes)...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Failed to install dependencies. Please check your Internet connection.
        pause
        exit /b 1
    )
)

if not exist "expressions.json" (
    ".venv\Scripts\python.exe" generate_expressions.py
)

if not exist "expressions_fr.json" (
    ".venv\Scripts\python.exe" generate_expressions_fr.py
)

if not exist "data\lexicon.db" (
    echo [3/5] Downloading WordNet and building English lexicon index...
    ".venv\Scripts\python.exe" build_lexicon.py
    if errorlevel 1 (
        echo Failed to build English lexicon database.
        pause
        exit /b 1
    )
)

if not exist "data\lexicon_fr.db" (
    echo [4/5] Downloading and indexing French dictionary...
    ".venv\Scripts\python.exe" build_lexicon_fr.py
    if errorlevel 1 (
        echo Failed to build French lexicon database.
        pause
        exit /b 1
    )
)

if not exist "data\fr_en.db" (
    echo [5/5] Building FR-EN database and downloading Argos offline models...
    ".venv\Scripts\python.exe" setup_translator.py
    if errorlevel 1 (
        echo Failed to set up offline translator models.
        pause
        exit /b 1
    )
)

start "" ".venv\Scripts\pythonw.exe" app.py
