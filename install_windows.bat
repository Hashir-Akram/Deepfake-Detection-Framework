@echo off
REM Simple installation script that avoids Windows Long Path issues

echo ========================================
echo Deepfake Detection - Simple Installation
echo ========================================
echo.
echo This script will install the framework step by step.
echo.

cd "C:\Users\Akram Alimaad\Desktop\Sonal"

echo Step 1: Upgrading pip...
python -m pip install --upgrade pip
echo.

echo Step 2: Installing PyTorch (CPU version)...
echo This may take a few minutes...
pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cpu

if errorlevel 1 (
    echo.
    echo ========================================
    echo PyTorch installation failed
    echo ========================================
    echo.
    echo SOLUTION:
    echo 1. Close this window
    echo 2. Right-click on PowerShell and select "Run as Administrator"
    echo 3. Run this command:
    echo.
    echo    New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
    echo.
    echo 4. Restart your computer
    echo 5. Run this script again
    echo.
    pause
    exit /b 1
)

echo.
echo PyTorch installed successfully!
echo.

echo Step 3: Installing other packages...
pip install -r requirements_simple.txt

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.

echo Testing installation...
python -c "import torch; import gradio; import flask; print('✓ All packages working!')"

if errorlevel 0 (
    echo.
    echo SUCCESS! Everything is installed correctly.
    echo.
    echo To start the web interface, run:
    echo    python web_interface.py
    echo.
    echo To start the API server, run:
    echo    python app.py
    echo.
) else (
    echo.
    echo Some packages may not be working properly.
    echo Please check the errors above.
    echo.
)

pause
