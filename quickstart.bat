@echo off
REM Quick Start Script for Autonomous AI Agent Demo (Windows)
REM Automates setup and runs the full demo

echo.
echo ======================================================================
echo Autonomous AI Agent - 60-Minute Build Challenge
echo Quick Start ^& Demo Setup (Windows)
echo ======================================================================
echo.

REM Check Python installation
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10+
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python %PYTHON_VERSION% found
echo.

REM Setup virtual environment
echo [2/5] Setting up virtual environment...
if not exist "venv" (
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)
echo.

REM Activate virtual environment
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Install dependencies
echo [4/5] Installing dependencies...
pip install -q -r requirements.txt
echo ✓ Dependencies installed
echo.

REM Check .env file
echo [5/5] Checking configuration...
if not exist ".env" (
    echo ⚠ WARNING: .env file not found!
    echo   Please create .env file with: GEMINI_API_KEY=your_key_here
    echo   Get your free API key from: https://ai.google.dev/
    echo.
    set /p API_KEY="  Enter your Gemini API Key: "
    echo GEMINI_API_KEY=%API_KEY%> .env
    echo ✓ .env file created
) else (
    echo ✓ .env file found
)
echo.

REM Summary
echo ======================================================================
echo Setup Complete!
echo ======================================================================
echo.
echo To run the server:
echo   uvicorn app.main:app --reload
echo.
echo To run tests (in another terminal):
echo   python test_agent.py
echo.
echo API Documentation:
echo   http://localhost:8000/docs
echo.
echo For more information, see README.md
echo.
pause
