# API Documentation

## Base URL
```
http://localhost:5000
```

## Endpoints

### 1. Health Check

Check if the API is running and detectors are initialized.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "detectors": {
    "image": true,
    "video": true,
    "audio": true
  }
}
```

---

### 2. Image Detection

Detect deepfakes in an image file.

**Endpoint:** `POST /api/detect/image`

**Headers:**
- `Content-Type: multipart/form-data`

**Body:**
- `file`: Image file (PNG, JPG, JPEG, GIF, BMP)

**Example Request (cURL):**
```bash
curl -X POST http://localhost:5000/api/detect/image \
  -F "file=@path/to/image.jpg"
```

**Example Request (Python):**
```python
import requests

url = "http://localhost:5000/api/detect/image"
files = {"file": open("image.jpg", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

**Response:**
```json
{
  "file_type": "image",
  "file_hash": "abc123...",
  "detection": {
    "prediction": "FAKE",
    "confidence": 0.87,
    "fake_probability": 0.87,
    "real_probability": 0.13,
    "raw_scores": {
      "fake_score": 0.87,
      "real_score": 0.13
    }
  },
  "explanations": {
    "gradcam": "results/abc123/gradcam_explanation.png",
    "lime": "results/abc123/lime_explanation.png",
    "feature_importance": "results/abc123/feature_importance.png",
    "confidence_plot": "results/abc123/confidence_scores.png",
    "summary_report": "results/abc123/summary_report.png"
  },
  "reasoning": "Based on the analysis, this image is classified as FAKE...",
  "key_findings": [
    "Classified as FAKE with 87% confidence",
    "Fake probability: 87%",
    "Detected synthetic artifacts in image",
    "Inconsistencies found in facial regions",
    "GAN-like patterns identified"
  ],
  "ai_enhanced_explanation": {
    "text": "Additional AI-generated explanation..."
  }
}
```

---

### 3. Video Detection

Detect deepfakes in a video file.

**Endpoint:** `POST /api/detect/video`

**Headers:**
- `Content-Type: multipart/form-data`

**Body:**
- `file`: Video file (MP4, AVI, MOV, MKV, WEBM)

**Example Request (cURL):**
```bash
curl -X POST http://localhost:5000/api/detect/video \
  -F "file=@path/to/video.mp4"
```

**Response:**
```json
{
  "file_type": "video",
  "file_hash": "def456...",
  "detection": {
    "prediction": "FAKE",
    "confidence": 0.92,
    "fake_probability": 0.92,
    "real_probability": 0.08,
    "temporal_analysis": {
      "mean_fake_prob": 0.92,
      "std_fake_prob": 0.05,
      "max_fake_prob": 0.98,
      "min_fake_prob": 0.85,
      "temporal_inconsistency": 0.05,
      "frame_scores": [0.89, 0.91, 0.95, ...],
      "num_frames_analyzed": 30
    },
    "raw_scores": {
      "avg_fake_score": 0.92,
      "avg_real_score": 0.08,
      "temporal_variance": 0.05
    }
  },
  "explanations": {
    "temporal_plot": "results/def456/temporal_analysis.png",
    "confidence_plot": "results/def456/confidence_scores.png",
    "attention_maps": {
      "frame_0": "results/def456/attention/frame_000_attention.png",
      "frame_1": "results/def456/attention/frame_001_attention.png",
      ...
    },
    "summary_report": "results/def456/summary_report.png"
  },
  "temporal_patterns": {
    "mean": 0.92,
    "std": 0.05,
    "min": 0.85,
    "max": 0.98,
    "range": 0.13,
    "max_change": 0.08,
    "avg_change": 0.03,
    "suspicious_transition_frames": [5, 12, 18],
    "consistency_score": 0.95
  },
  "reasoning": "Based on temporal analysis of 30 frames...",
  "key_findings": [
    "Video classified as FAKE with 92% confidence",
    "Average fake probability: 92%",
    "Analyzed 30 frames",
    "Temporal inconsistency: 0.05",
    "Detected 3 suspicious frame transitions",
    "Synthetic artifacts found in multiple frames"
  ]
}
```

---

### 4. Audio Detection

Detect deepfakes in an audio file.

**Endpoint:** `POST /api/detect/audio`

**Headers:**
- `Content-Type: multipart/form-data`

**Body:**
- `file`: Audio file (MP3, WAV, OGG, FLAC, M4A)

**Example Request (cURL):**
```bash
curl -X POST http://localhost:5000/api/detect/audio \
  -F "file=@path/to/audio.mp3"
```

**Response:**
```json
{
  "file_type": "audio",
  "file_hash": "ghi789...",
  "detection": {
    "prediction": "FAKE",
    "confidence": 0.85,
    "fake_probability": 0.85,
    "real_probability": 0.15,
    "raw_scores": {
      "fake_score": 0.85,
      "real_score": 0.15
    },
    "audio_features": {
      "spectral_centroid": 2543.2,
      "spectral_rolloff": 4821.5,
      "spectral_bandwidth": 2134.8,
      "zero_crossing_rate": 0.142,
      "mfcc_1": -285.4,
      "mfcc_2": 112.3,
      ...
      "tempo": 120.5,
      "rms_mean": 0.082,
      "rms_std": 0.023
    }
  },
  "explanations": {
    "spectrogram": "results/ghi789/spectrogram_analysis.png",
    "confidence_plot": "results/ghi789/confidence_scores.png",
    "features_plot": "results/ghi789/audio_features.png",
    "summary_report": "results/ghi789/summary_report.png"
  },
  "artifacts": {
    "high_freq_variance_ratio": 0.234,
    "temporal_variance": 0.156,
    "abrupt_transitions": 0.421,
    "avg_peaks_per_frame": 12.4,
    "peak_variance": 8.2,
    "phase_coherence": 0.652
  },
  "reasoning": "Based on spectral analysis, this audio is classified as FAKE...",
  "key_findings": [
    "Audio classified as FAKE with 85% confidence",
    "Fake probability: 85%",
    "Spectral artifacts detected",
    "Phase coherence anomaly: 0.652",
    "Temporal inconsistencies found",
    "Patterns consistent with voice synthesis"
  ]
}
```

---

### 5. Get Result File

Retrieve a specific result file (visualization, etc.)

**Endpoint:** `GET /api/results/<file_hash>/<filename>`

**Example:**
```bash
curl http://localhost:5000/api/results/abc123/gradcam_explanation.png -o gradcam.png
```

**Response:** Binary file content (image/video)

---

### 6. Cleanup Old Files

Remove uploaded and result files older than specified hours.

**Endpoint:** `POST /api/cleanup`

**Headers:**
- `Content-Type: application/json`

**Body:**
```json
{
  "max_age_hours": 24
}
```

**Response:**
```json
{
  "message": "Cleaned up files older than 24 hours"
}
```

---

## Error Responses

All endpoints may return error responses:

**400 Bad Request:**
```json
{
  "error": "No file provided"
}
```

**404 Not Found:**
```json
{
  "error": "File not found"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Error message describing what went wrong"
}
```

---

## Rate Limiting

- No rate limiting in development mode
- For production deployment, implement rate limiting using Flask-Limiter

---

## File Size Limits

- Maximum file size: 100 MB (configurable in `.env`)
- Exceeding the limit returns HTTP 413 (Request Entity Too Large)

---

## Supported File Formats

### Images
- PNG, JPG, JPEG, GIF, BMP

### Videos
- MP4, AVI, MOV, MKV, WEBM

### Audio
- MP3, WAV, OGG, FLAC, M4A

---

## Response Times

Approximate processing times:

- **Image:** 2-5 seconds
- **Video:** 10-30 seconds (depends on length)
- **Audio:** 3-8 seconds (depends on length)

Times vary based on:
- File size
- Hardware (CPU vs GPU)
- Number of frames/duration
- Complexity of analysis

---

## Integration Examples

### JavaScript (Fetch API)

```javascript
async function detectImage(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch('http://localhost:5000/api/detect/image', {
        method: 'POST',
        body: formData
    });
    
    const result = await response.json();
    return result;
}
```

### Python (Requests)

```python
import requests

def detect_video(video_path):
    url = 'http://localhost:5000/api/detect/video'
    with open(video_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(url, files=files)
    return response.json()
```

### cURL

```bash
# Image detection
curl -X POST http://localhost:5000/api/detect/image \
  -F "file=@image.jpg" \
  -o result.json

# Video detection
curl -X POST http://localhost:5000/api/detect/video \
  -F "file=@video.mp4" \
  -o result.json

# Audio detection
curl -X POST http://localhost:5000/api/detect/audio \
  -F "file=@audio.mp3" \
  -o result.json
```

---

## CORS

CORS is enabled for all origins in development mode. For production:

1. Edit [app.py](app.py)
2. Configure CORS with specific origins:

```python
from flask_cors import CORS
CORS(app, origins=['https://yourdomain.com'])
```

---

For more details, see the [README.md](README.md) and [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md).
