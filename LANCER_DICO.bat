@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\pythonw.exe" (
    echo ==============================================================
    echo   Premiere installation de Lexicon (Dictionnaire + Phrasier)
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
        echo [ERREUR] Python 3.11 ou 3.12 est introuvable sur cet ordinateur.
        echo Telechargez Python 3.11 sur https://www.python.org/downloads/
        echo IMPORTANT : cochez "Add Python to PATH" lors de l'installation.
        echo.
        pause
        exit /b 1
    )

    echo [1/5] Creation de l'environnement virtuel (.venv)...
    %PY_CMD% -m venv .venv
    if errorlevel 1 (
        echo Erreur lors de la creation de .venv.
        pause
        exit /b 1
    )

    echo [2/5] Installation des bibliotheques Python (quelques minutes)...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Erreur lors de l'installation des dependances. Verifiez votre connexion Internet.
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
    echo [3/5] Telechargement de WordNet et creation de l'index anglais...
    ".venv\Scripts\python.exe" build_lexicon.py
    if errorlevel 1 (
        echo Erreur lors de la generation de la base lexicale anglaise.
        pause
        exit /b 1
    )
)

if not exist "data\lexicon_fr.db" (
    echo [4/5] Telechargement et indexation du dictionnaire francais...
    ".venv\Scripts\python.exe" build_lexicon_fr.py
    if errorlevel 1 (
        echo Erreur lors de la generation de la base lexicale francaise.
        pause
        exit /b 1
    )
)

if not exist "data\fr_en.db" (
    echo [5/5] Creation de la base FR-EN et telechargement des modeles Argos...
    ".venv\Scripts\python.exe" setup_translator.py
    if errorlevel 1 (
        echo Erreur lors de l'installation du traducteur FR-EN.
        pause
        exit /b 1
    )
)

start "" ".venv\Scripts\pythonw.exe" app.py
