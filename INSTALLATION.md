# Installation and Setup Guide

## Prerequisites

Before installing the Deepfake Detection Framework, ensure you have:

- Python 3.8 or higher
- pip (Python package manager)
- 4GB+ RAM
- (Optional) NVIDIA GPU with CUDA support for faster processing

## Step-by-Step Installation

### Windows

1. **Open PowerShell or Command Prompt**

2. **Navigate to the project directory**
   ```powershell
   cd "C:\Users\Akram Alimaad\Desktop\Sonal"
   ```

3. **Create a virtual environment**
   ```powershell
   python -m venv venv
   ```

4. **Activate the virtual environment**
   ```powershell
   .\venv\Scripts\activate
   ```

5. **Upgrade pip**
   ```powershell
   python -m pip install --upgrade pip
   ```

6. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

   **Note**: If you encounter issues with PyTorch/CUDA, install CPU version:
   ```powershell
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   ```

7. **Configure environment**
   ```powershell
   copy .env.example .env
   ```
   
   Edit `.env` file with your preferred text editor:
   ```powershell
   notepad .env
   ```
   
   Add your Longcat AI API key if you have one:
   ```
   LONGCAT_API_KEY=your_actual_api_key_here
   ```

8. **Test the installation**
   ```powershell
   python test_detector.py
   ```

### Linux / macOS

1. **Open Terminal**

2. **Navigate to the project directory**
   ```bash
   cd ~/Desktop/Sonal
   ```

3. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   ```

4. **Activate the virtual environment**
   ```bash
   source venv/bin/activate
   ```

5. **Upgrade pip**
   ```bash
   pip install --upgrade pip
   ```

6. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

7. **Configure environment**
   ```bash
   cp .env.example .env
   nano .env  # or use your preferred editor
   ```

8. **Test the installation**
   ```bash
   python test_detector.py
   ```

## Verifying Installation

### Quick Test

```bash
# Activate virtual environment first
# Windows: .\venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Run test script
python test_detector.py
```

Expected output:
```
Testing Image Detection...
--------------------------------------------------
✓ Created test image: test_image.jpg
✓ Initialized image detector
...
✓ Test completed successfully!
```

### Test Web Interface

```bash
python web_interface.py
```

Then open your browser to `http://localhost:7860`

### Test API Server

```bash
python app.py
```

Then in another terminal:
```bash
curl http://localhost:5000/health
```

## Common Installation Issues

### Issue 1: PyTorch Installation Fails

**Solution**: Install CPU-only version
```bash
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### Issue 2: librosa Installation Fails

**Solution**: Install audio dependencies
```bash
# Windows
pip install --upgrade pip setuptools wheel
pip install librosa

# Linux
sudo apt-get install libsndfile1
pip install librosa
```

### Issue 3: ImportError for specific packages

**Solution**: Install missing package individually
```bash
pip install package-name --upgrade
```

### Issue 4: Permission Errors on Windows

**Solution**: Run PowerShell as Administrator

### Issue 5: Virtual Environment Activation Issues

**Windows PowerShell Execution Policy Error:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## GPU Support (Optional)

For faster processing with NVIDIA GPU:

1. **Check CUDA availability**
   ```bash
   nvidia-smi
   ```

2. **Install CUDA-enabled PyTorch**
   Visit: https://pytorch.org/get-started/locally/
   
   Example for CUDA 11.8:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

3. **Verify GPU detection**
   ```python
   import torch
   print(torch.cuda.is_available())  # Should print True
   ```

## Longcat AI Configuration (Optional)

If you have a Longcat AI API key:

1. Edit `.env` file:
   ```
   LONGCAT_API_KEY=your_api_key_here
   LONGCAT_API_URL=https://api.longcat.ai/v1
   ```

2. The system will automatically use it for enhanced explanations

## Directory Structure After Installation

```
Sonal/
├── venv/                  # Virtual environment (ignored by git)
├── uploads/              # Auto-created on first run
├── results/              # Auto-created on first run
├── models/
│   └── pretrained/       # Auto-created on first run
├── app.py
├── web_interface.py
├── config.py
├── requirements.txt
├── .env                  # Your local configuration
└── ...
```

## Updating the Framework

```bash
# Activate virtual environment
# Windows: .\venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Update dependencies
pip install -r requirements.txt --upgrade

# Test after update
python test_detector.py
```

## Uninstallation

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment directory
# Windows:
rmdir /s venv

# Linux/Mac:
rm -rf venv

# Optionally remove uploads and results
rmdir /s uploads results  # Windows
rm -rf uploads results    # Linux/Mac
```

## Next Steps

After successful installation:

1. Review [README.md](README.md) for usage overview
2. Check [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md) for detailed examples
3. Run the web interface: `python web_interface.py`
4. Or start the API server: `python app.py`

## Support

If you encounter issues:

1. Check Python version: `python --version` (should be 3.8+)
2. Check pip version: `pip --version`
3. Verify virtual environment is activated
4. Review error messages carefully
5. Try reinstalling dependencies: `pip install -r requirements.txt --force-reinstall`

---

**Installation complete!** You're ready to use the Deepfake Detection Framework.
