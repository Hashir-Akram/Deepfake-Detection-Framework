@echo off
setlocal

echo ========================================
echo Deepfake Detection - Quick Setup
echo ========================================
echo.

REM Always run from this script's directory so it works on any machine/path.
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    echo Install Python 3.10+ and enable "Add Python to PATH", then run again.
    pause
    exit /b 1
)

if not exist "venv\Scripts\python.exe" (
    echo [1/6] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment.
        pause
        exit /b 1
    )
) else (
    echo [1/6] Virtual environment already exists.
)

echo [2/6] Upgrading pip/setuptools/wheel...
call venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
if errorlevel 1 (
    echo ERROR: Failed while upgrading pip tools.
    pause
    exit /b 1
)

echo [3/6] Installing CPU PyTorch packages...
call venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.5.1+cpu torchvision==0.20.1+cpu torchaudio==2.5.1+cpu
if errorlevel 1 (
    echo ERROR: Failed to install CPU PyTorch packages.
    echo Try running this script as Administrator if your machine has policy restrictions.
    pause
    exit /b 1
)

echo [4/6] Installing project requirements...
call venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install requirements from requirements.txt.
    pause
    exit /b 1
)

if not exist ".env" (
    echo [5/6] Creating .env from .env.example...
    if exist ".env.example" (
        copy /Y ".env.example" ".env" >nul
    ) else (
        echo WARNING: .env.example not found. Skipping .env creation.
    )
) else (
    echo [5/6] .env already exists.
)

echo [6/6] Running quick import validation...
call venv\Scripts\python.exe -c "import torch, torchvision, torchaudio, gradio, flask; print('Environment OK')"
if errorlevel 1 (
    echo ERROR: Validation failed. Please review installation output above.
    pause
    exit /b 1
)

echo.
echo Setup complete.
echo Next step: run run_and_launch.bat
echo.
pause
endlocal
