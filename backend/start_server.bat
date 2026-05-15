@echo off
echo Starting DriftGuardAI Backend Server...
echo.

cd /d "%~dp0"

echo Activating virtual environment...
call venv\Scripts\activate.bat

if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    echo Please run: python -m venv venv
    pause
    exit /b 1
)

echo Virtual environment activated!
echo.
echo Starting Uvicorn server on http://0.0.0.0:5000...
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
