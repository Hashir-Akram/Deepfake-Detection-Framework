# Interpretable Deepfake Detection Framework

An advanced deepfake detection system that not only identifies fake content but **explains why** using Explainable AI (XAI) techniques. Supports images, videos, and audio files.

## 🌟 Features

- **Multi-Modal Detection**: Analyze images, videos, and audio files
- **Explainable AI**: Understand *why* content is classified as fake or real
- **Multiple XAI Techniques**:
  - **GradCAM**: Visual attention maps showing focus areas
  - **LIME**: Local interpretable model-agnostic explanations
  - **SHAP**: Feature importance analysis
  - **Temporal Analysis**: Frame-by-frame consistency checking for videos
  - **Spectral Analysis**: Frequency domain analysis for audio
- **Web Interface**: User-friendly Gradio interface
- **REST API**: Integration-ready Flask API
- **AI Integration**: Optional Longcat AI enhancement for detailed explanations

## 📋 Requirements

- Python 3.8+
- CUDA-capable GPU (optional, for faster processing)
- 4GB+ RAM

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd "C:\Users\Akram Alimaad\Desktop\Sonal"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
copy .env.example .env

# Edit .env and add your Longcat AI API key (optional)
# LONGCAT_API_KEY=your_api_key_here
```

### 3. Run Web Interface

```bash
python web_interface.py
```

The web interface will be available at `http://localhost:7860`

### 4. Run API Server (Alternative)

```bash
python app.py
```

The API will be available at `http://localhost:5000`

## 📖 Usage

### Web Interface

1. Open `http://localhost:7860` in your browser
2. Select the appropriate tab (Image, Video, or Audio)
3. Upload your file
4. Click "Analyze"
5. View the detection results and explanations

### API Usage

#### Detect Image

```bash
curl -X POST http://localhost:5000/api/detect/image \
  -F "file=@path/to/image.jpg"
```

#### Detect Video

```bash
curl -X POST http://localhost:5000/api/detect/video \
  -F "file=@path/to/video.mp4"
```

#### Detect Audio

```bash
curl -X POST http://localhost:5000/api/detect/audio \
  -F "file=@path/to/audio.mp3"
```

### Python API

```python
from pathlib import Path
from detectors.image_detector import ImageDeepfakeDetector
from config import Config

# Initialize
Config.create_directories()
detector = ImageDeepfakeDetector()

# Analyze image
image_path = Path("test_image.jpg")
output_dir = Path("results")
results = detector.generate_explanation(image_path, output_dir)

# Print results
print(f"Prediction: {results['detection']['prediction']}")
print(f"Confidence: {results['detection']['confidence']:.2%}")
print(f"\nExplanation:\n{results['reasoning']}")
```

## 🧠 How It Works

### Image Detection

1. **Feature Extraction**: Uses pre-trained CNN (ResNet50) to extract features
2. **Classification**: Binary classification (Real vs Fake)
3. **Explanation Generation**:
   - **GradCAM**: Highlights important regions in the image
   - **LIME**: Identifies contributing segments
   - **SHAP**: Shows feature importance

### Video Detection

1. **Frame Extraction**: Samples frames uniformly from the video
2. **Per-Frame Analysis**: Analyzes each frame independently
3. **Temporal Aggregation**: Combines frame-level results
4. **Temporal Inconsistency Detection**: Identifies suspicious transitions
5. **Attention Visualization**: Shows focus areas in key frames

### Audio Detection

1. **Spectral Analysis**: Converts audio to mel-spectrogram
2. **Feature Extraction**: Extracts MFCC, spectral features, etc.
3. **Anomaly Detection**: Identifies suspicious patterns
4. **Classification**: Detects voice cloning/synthesis artifacts
5. **Explanation**: Highlights anomalous regions in spectrogram

## 📊 Output Examples

For each detection, the system provides:

1. **Prediction**: FAKE or REAL
2. **Confidence Score**: 0-100%
3. **Visual Explanations**:
   - Heatmaps showing important regions
   - Feature importance plots
   - Temporal/spectral analysis charts
4. **Textual Explanation**: Human-readable reasoning
5. **Key Findings**: Bullet-point summary

## 🔧 Configuration

Edit `config.py` or `.env` file:

```python
# API Configuration
LONGCAT_API_KEY=your_api_key_here

# Model Configuration
MODEL_CONFIDENCE_THRESHOLD=0.5  # 0.0 to 1.0

# Server Configuration
FLASK_PORT=5000
FLASK_DEBUG=True

# File Upload
MAX_FILE_SIZE_MB=100
```

## 📁 Project Structure

```
Sonal/
├── app.py                      # Flask API server
├── web_interface.py            # Gradio web interface
├── config.py                   # Configuration
├── requirements.txt            # Dependencies
├── .env.example               # Environment template
│
├── detectors/
│   ├── __init__.py
│   ├── image_detector.py      # Image detection + XAI
│   ├── video_detector.py      # Video detection + XAI
│   └── audio_detector.py      # Audio detection + XAI
│
├── utils/
│   ├── __init__.py
│   ├── file_utils.py          # File handling utilities
│   └── visualization.py        # Visualization functions
│
├── models/
│   └── pretrained/            # Pre-trained models (optional)
│
├── uploads/                   # Uploaded files (auto-created)
└── results/                   # Analysis results (auto-created)
```

## 🎯 Performance Tips

1. **GPU Acceleration**: Install CUDA-enabled PyTorch for faster processing
2. **Model Optimization**: Use quantized or pruned models for speed
3. **Batch Processing**: Process multiple files together via API
4. **Caching**: Results are cached by file hash

## 🔒 Security Considerations

- Files are stored with hash-based names to prevent conflicts
- Automatic cleanup of old files (24 hours by default)
- File type validation
- Size limits enforced
- API rate limiting recommended for production

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **CUDA/GPU Issues**: Install CPU-only PyTorch
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   ```

3. **Memory Issues**: Reduce batch size or frame sampling rate in detectors

4. **Model Not Found**: Pre-trained models will use ImageNet weights by default

## 🤝 Contributing

Feel free to:
- Add new detection models
- Improve XAI methods
- Enhance visualizations
- Add more file format support

## 📄 License

This project is for educational and research purposes.

## 🙏 Acknowledgments

- Uses PyTorch, TensorFlow for deep learning
- LIME, SHAP, Captum for explainability
- Librosa for audio processing
- OpenCV for video processing
- Gradio for web interface

## 📧 Contact

For questions or issues, please refer to the project documentation.

---

**Note**: This system provides interpretable predictions but should be used as a tool alongside human judgment, especially for critical decisions. No AI system is 100% accurate.
