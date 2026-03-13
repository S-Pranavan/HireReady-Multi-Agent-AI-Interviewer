@echo off
REM Quick start script for Windows

echo.
echo ========================================
echo   HireReady - Quick Start
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error creating virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate

REM Check if dependencies are installed
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Error installing dependencies
        pause
        exit /b 1
    )
)

REM Check if .env exists
if not exist ".env" (
    echo Creating .env file...
    copy .env.template .env
    echo.
    echo ⚠️ WARNING: Please edit .env and add your GEMINI_API_KEY
    echo    Get it from: https://makersuite.google.com/app/apikey
    echo.
    pause
)

REM Load knowledge base if ChromaDB doesn't exist
if not exist "chroma_db\" (
    echo Loading knowledge base...
    python backend\rag\ingest.py
)

REM Start the server
echo.
echo Starting HireReady API server...
echo.
cd backend
python main.py

pause
