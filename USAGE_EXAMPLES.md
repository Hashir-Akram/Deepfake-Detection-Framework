# Example Usage Guide

This guide demonstrates how to use the Deepfake Detection Framework.

## Basic Usage Examples

### 1. Using the Web Interface

```bash
# Start the web interface
python web_interface.py

# Open browser to http://localhost:7860
# Upload file and click "Analyze"
```

### 2. Using the API

```python
import requests

# Image detection
with open('test_image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/api/detect/image',
        files={'file': f}
    )
    results = response.json()
    print(f"Prediction: {results['detection']['prediction']}")
    print(f"Confidence: {results['detection']['confidence']:.2%}")
```

### 3. Programmatic Usage

```python
from pathlib import Path
from detectors.image_detector import ImageDeepfakeDetector
from config import Config

# Initialize
Config.create_directories()
detector = ImageDeepfakeDetector()

# Detect
image_path = Path("test_image.jpg")
output_dir = Path("results")
output_dir.mkdir(exist_ok=True)

results = detector.generate_explanation(image_path, output_dir)

# Results
print(f"Prediction: {results['detection']['prediction']}")
print(f"Confidence: {results['detection']['confidence']:.2%}")
print(f"\nKey Findings:")
for finding in results['key_findings']:
    print(f"  - {finding}")
print(f"\nReasoning:\n{results['reasoning']}")

# Visualizations saved in output_dir
print(f"\nVisualizations:")
for name, path in results['explanations'].items():
    print(f"  {name}: {path}")
```

## Advanced Examples

### Batch Processing

```python
from pathlib import Path
from detectors.image_detector import ImageDeepfakeDetector
import json

detector = ImageDeepfakeDetector()

# Process multiple images
image_folder = Path("test_images")
results_folder = Path("batch_results")
results_folder.mkdir(exist_ok=True)

all_results = []

for image_path in image_folder.glob("*.jpg"):
    print(f"Processing {image_path.name}...")
    
    output_dir = results_folder / image_path.stem
    output_dir.mkdir(exist_ok=True)
    
    results = detector.generate_explanation(image_path, output_dir)
    
    all_results.append({
        'filename': image_path.name,
        'prediction': results['detection']['prediction'],
        'confidence': results['detection']['confidence'],
        'key_findings': results['key_findings']
    })

# Save summary
with open(results_folder / 'summary.json', 'w') as f:
    json.dump(all_results, f, indent=2)

print(f"\nProcessed {len(all_results)} images")
```

### Video Analysis with Custom Frame Sampling

```python
from pathlib import Path
from detectors.video_detector import VideoDeepfakeDetector

detector = VideoDeepfakeDetector()

# Customize frame sampling
detector.frame_sample_rate = 3  # Analyze every 3rd frame

video_path = Path("test_video.mp4")
output_dir = Path("video_results")

results = detector.generate_explanation(video_path, output_dir)

# Temporal analysis
temporal = results['detection']['temporal_analysis']
print(f"Frames analyzed: {temporal['num_frames_analyzed']}")
print(f"Average fake probability: {temporal['mean_fake_prob']:.2%}")
print(f"Temporal inconsistency: {temporal['temporal_inconsistency']:.3f}")

# Pattern analysis
patterns = results['temporal_patterns']
print(f"\nTemporal Patterns:")
print(f"  Consistency score: {patterns['consistency_score']:.3f}")
print(f"  Suspicious transitions: {len(patterns.get('suspicious_transition_frames', []))}")
```

### Audio Analysis with Feature Extraction

```python
from pathlib import Path
from detectors.audio_detector import AudioDeepfakeDetector
import pandas as pd

detector = AudioDeepfakeDetector()

audio_path = Path("test_audio.wav")
output_dir = Path("audio_results")

results = detector.generate_explanation(audio_path, output_dir)

# Extract audio features
features = results['detection']['audio_features']

# Convert to DataFrame for analysis
df = pd.DataFrame([features])
print("\nAudio Features:")
print(df.T)

# Analyze artifacts
artifacts = results['artifacts']
print("\nSpectral Artifacts:")
for key, value in artifacts.items():
    print(f"  {key}: {value:.4f}")
```

### Custom XAI Method

```python
from detectors.image_detector import ImageDeepfakeDetector
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

detector = ImageDeepfakeDetector()
image_path = Path("test_image.jpg")

# Get GradCAM explanation
gradcam_heatmap = detector.explain_with_gradcam(image_path)

# Custom visualization
from utils.visualization import create_heatmap_overlay
_, original = detector.preprocess_image(image_path)
overlay = create_heatmap_overlay(original, gradcam_heatmap)

# Save custom visualization
plt.figure(figsize=(12, 4))
plt.subplot(1, 3, 1)
plt.imshow(original)
plt.title("Original")
plt.axis('off')

plt.subplot(1, 3, 2)
plt.imshow(gradcam_heatmap, cmap='jet')
plt.title("GradCAM Heatmap")
plt.axis('off')

plt.subplot(1, 3, 3)
plt.imshow(overlay)
plt.title("Overlay")
plt.axis('off')

plt.tight_layout()
plt.savefig("custom_explanation.png", dpi=150)
print("Saved custom_explanation.png")
```

## Testing with Sample Data

### Create Test Files

```python
# Generate test image (for testing only)
from PIL import Image, ImageDraw
import numpy as np

# Real test image (simple pattern)
img_real = Image.new('RGB', (224, 224), color='white')
draw = ImageDraw.Draw(img_real)
draw.ellipse([50, 50, 174, 174], fill='blue')
img_real.save('test_real.jpg')

# Fake test image (with artifacts)
img_fake = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
img_fake = Image.fromarray(img_fake)
img_fake.save('test_fake.jpg')

print("Created test_real.jpg and test_fake.jpg")
```

## Integration Examples

### Flask API Client

```python
import requests
import json

class DeepfakeDetectorClient:
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url
    
    def detect_image(self, image_path):
        with open(image_path, 'rb') as f:
            response = requests.post(
                f'{self.base_url}/api/detect/image',
                files={'file': f}
            )
        return response.json()
    
    def detect_video(self, video_path):
        with open(video_path, 'rb') as f:
            response = requests.post(
                f'{self.base_url}/api/detect/video',
                files={'file': f}
            )
        return response.json()
    
    def detect_audio(self, audio_path):
        with open(audio_path, 'rb') as f:
            response = requests.post(
                f'{self.base_url}/api/detect/audio',
                files={'file': f}
            )
        return response.json()

# Usage
client = DeepfakeDetectorClient()
results = client.detect_image('test_image.jpg')
print(json.dumps(results, indent=2))
```

### Async Processing

```python
import asyncio
import aiohttp
from pathlib import Path

async def detect_file_async(session, file_path, file_type):
    url = f'http://localhost:5000/api/detect/{file_type}'
    
    data = aiohttp.FormData()
    data.add_field('file',
                   open(file_path, 'rb'),
                   filename=file_path.name)
    
    async with session.post(url, data=data) as response:
        return await response.json()

async def batch_detect(file_paths, file_type):
    async with aiohttp.ClientSession() as session:
        tasks = [detect_file_async(session, fp, file_type) 
                for fp in file_paths]
        results = await asyncio.gather(*tasks)
        return results

# Process multiple files concurrently
image_files = list(Path("images").glob("*.jpg"))
results = asyncio.run(batch_detect(image_files, 'image'))

for file, result in zip(image_files, results):
    print(f"{file.name}: {result['detection']['prediction']}")
```

## Command Line Interface

```python
# cli.py - Simple CLI tool
import argparse
from pathlib import Path
from detectors.image_detector import ImageDeepfakeDetector
from detectors.video_detector import VideoDeepfakeDetector
from detectors.audio_detector import AudioDeepfakeDetector
from config import Config

def main():
    parser = argparse.ArgumentParser(description='Deepfake Detection CLI')
    parser.add_argument('file', type=Path, help='File to analyze')
    parser.add_argument('--type', choices=['image', 'video', 'audio'],
                       required=True, help='File type')
    parser.add_argument('--output', type=Path, default=Path('results'),
                       help='Output directory')
    
    args = parser.parse_args()
    
    Config.create_directories()
    args.output.mkdir(exist_ok=True)
    
    # Select detector
    if args.type == 'image':
        detector = ImageDeepfakeDetector()
    elif args.type == 'video':
        detector = VideoDeepfakeDetector()
    else:
        detector = AudioDeepfakeDetector()
    
    # Analyze
    print(f"Analyzing {args.file}...")
    results = detector.generate_explanation(args.file, args.output)
    
    # Print results
    print(f"\nPrediction: {results['detection']['prediction']}")
    print(f"Confidence: {results['detection']['confidence']:.2%}")
    print(f"\nKey Findings:")
    for finding in results['key_findings']:
        print(f"  - {finding}")
    print(f"\nResults saved to: {args.output}")

if __name__ == '__main__':
    main()

# Usage:
# python cli.py test_image.jpg --type image --output results
```

---

For more examples, see the test scripts in the `tests/` directory.
