@echo off
setlocal

echo ========================================
echo Deepfake Detection - Check and Launch
echo ========================================
echo.

REM Always run from this script's directory so it works on any machine/path.
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo Virtual environment not found.
    echo Running quick setup first...
    call quick_setup.bat
    if errorlevel 1 (
        echo Setup failed. Cannot continue.
        pause
        exit /b 1
    )
)

echo Checking required imports...
call venv\Scripts\python.exe -c "import torch, gradio, flask; import detectors.image_detector, detectors.video_detector, detectors.audio_detector; print('Checks passed')"
if errorlevel 1 (
    echo Some dependencies are missing or broken.
    echo Running quick setup to repair...
    call quick_setup.bat
    if errorlevel 1 (
        echo Setup/repair failed. Cannot launch app.
        pause
        exit /b 1
    )
)

echo.
echo Launching web interface...
echo URL: http://localhost:7860
echo Press Ctrl+C in this window to stop the server.
echo.

start "" http://localhost:7860
call venv\Scripts\python.exe web_interface.py

endlocal
