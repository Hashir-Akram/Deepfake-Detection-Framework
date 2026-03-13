# Windows Installation Fix

## Problem: Windows Long Path Issue

If you see this error:
```
OSError: [Errno 2] No such file or directory... 
HINT: This error might have occurred since this system does not have Windows Long Path support enabled.
```

## Solution Options

### Option 1: Enable Long Paths (Recommended)

1. **Open PowerShell as Administrator**:
   - Press Windows key
   - Type "PowerShell"
   - Right-click "Windows PowerShell"
   - Select "Run as administrator"

2. **Run this command**:
   ```powershell
   New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
   ```

3. **Restart your computer**

4. **Run the installation**:
   ```powershell
   cd "C:\Users\Akram Alimaad\Desktop\Sonal"
   .\install_windows.bat
   ```

### Option 2: Use Simple Installation Script

If you can't enable long paths:

1. **Double-click**: `install_windows.bat`
2. Follow the prompts

This script installs packages in a way that minimizes long path issues.

### Option 3: Use Virtual Environment in Shorter Path

1. **Create venv in shorter path**:
   ```powershell
   cd C:\
   mkdir dfdetect
   cd dfdetect
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. **Copy project files**:
   ```powershell
   Copy-Item "C:\Users\Akram Alimaad\Desktop\Sonal\*" -Destination "C:\dfdetect\" -Recurse
   ```

3. **Install**:
   ```powershell
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   pip install -r requirements_simple.txt
   ```

## Quick Test

After installation, test if it works:

```powershell
python -c "import torch; import gradio; import flask; print('Success!')"
```

If you see "Success!", you're ready to go!

## Run the Application

```powershell
python web_interface.py
```

Then open: http://localhost:7860

## Still Having Issues?

Try installing only what you need:

```powershell
# Minimum packages for image detection
pip install torch torchvision gradio flask flask-cors pillow opencv-python numpy matplotlib lime captum
```

Then run the web interface.
