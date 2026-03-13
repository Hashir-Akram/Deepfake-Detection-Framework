@echo off
REM Fix for Windows Long Path Support Issue

echo ========================================
echo Enabling Windows Long Path Support
echo ========================================
echo.
echo This script will enable long path support in Windows Registry.
echo This is required for PyTorch installation.
echo.
echo You may need to run this as Administrator.
echo.
pause

REM Enable Long Paths in Registry
reg add "HKLM\SYSTEM\CurrentControlSet\Control\FileSystem" /v LongPathsEnabled /t REG_DWORD /d 1 /f

if errorlevel 1 (
    echo.
    echo ========================================
    echo ERROR: Failed to enable long paths
    echo ========================================
    echo.
    echo Please run this script as Administrator:
    echo 1. Right-click on fix_windows_paths.bat
    echo 2. Select "Run as administrator"
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo Long Path Support Enabled Successfully!
echo ========================================
echo.
echo Now installing PyTorch with CPU support...
echo.

cd "C:\Users\Akram Alimaad\Desktop\Sonal"
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

if errorlevel 0 (
    echo.
    echo ========================================
    echo SUCCESS! PyTorch installed
    echo ========================================
    echo.
    echo Now installing remaining packages...
    pip install -r requirements.txt
    echo.
    echo ========================================
    echo Installation Complete!
    echo ========================================
    echo.
    echo You can now run: python web_interface.py
    echo.
) else (
    echo.
    echo ========================================
    echo Installation failed. Please check errors above.
    echo ========================================
    echo.
)

pause
