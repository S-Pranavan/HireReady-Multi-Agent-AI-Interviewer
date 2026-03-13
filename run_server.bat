@echo off
echo ==========================================
echo   HireReady - Server Startup
echo ==========================================
echo.

REM Navigate to backend directory
cd /d "%~dp0backend"

echo [1/3] Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

echo.
echo [2/3] Installing dependencies...
echo This may take a few minutes on first run...
python -m pip install --user -r ../requirements.txt
if errorlevel 1 (
    echo WARNING: Some packages may have failed to install
)

echo.
echo [3/3] Starting HireReady API Server...
echo.
echo ==========================================
echo   Server will be available at:
echo   http://localhost:8000
echo.
echo   API Documentation:
echo   http://localhost:8000/docs
echo ==========================================
echo.

python main.py

pause
