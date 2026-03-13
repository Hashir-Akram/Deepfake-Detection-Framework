@echo off
REM Quick Start Script for Deepfake Detection Framework
REM This script helps you get started quickly

echo ========================================
echo Deepfake Detection Framework - Quick Start
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Check if dependencies are installed
echo Checking dependencies...
python -c "import torch" 2>nul
if errorlevel 1 (
    echo Installing dependencies... This may take a few minutes...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    echo.
    echo Dependencies installed!
    echo.
) else (
    echo Dependencies already installed.
    echo.
)

REM Check if .env exists
if not exist ".env" (
    echo Creating .env configuration file...
    copy .env.example .env
    echo.
    echo IMPORTANT: Edit .env file to add your Longcat AI API key if you have one
    echo.
)

REM Show menu
:menu
echo ========================================
echo What would you like to do?
echo ========================================
echo 1. Run Web Interface (Gradio)
echo 2. Run API Server (Flask)
echo 3. Run Test Script
echo 4. Exit
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" goto web
if "%choice%"=="2" goto api
if "%choice%"=="3" goto test
if "%choice%"=="4" goto end

echo Invalid choice. Please try again.
echo.
goto menu

:web
echo.
echo Starting Web Interface...
echo Open your browser at: http://localhost:7860
echo Press Ctrl+C to stop
echo.
python web_interface.py
goto end

:api
echo.
echo Starting API Server...
echo API will be available at: http://localhost:5000
echo Press Ctrl+C to stop
echo.
python app.py
goto end

:test
echo.
echo Running test script...
echo.
python test_detector.py
echo.
pause
goto menu

:end
echo.
echo Thank you for using Deepfake Detection Framework!
pause
