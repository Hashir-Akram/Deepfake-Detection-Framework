"""
Unified Deepfake Detection API with Longcat AI Integration
"""
import os
import json
from pathlib import Path
from typing import Dict, Optional
import requests
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename

from config import Config
from detectors.image_detector import ImageDeepfakeDetector
from detectors.video_detector import VideoDeepfakeDetector
from detectors.audio_detector import AudioDeepfakeDetector
from utils.file_utils import allowed_file, save_uploaded_file, cleanup_old_files
from utils.visualization import create_summary_report


app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_FILE_SIZE

# Initialize detectors
image_detector = None
video_detector = None
audio_detector = None


def init_detectors():
    """Initialize all detectors"""
    global image_detector, video_detector, audio_detector
    
    print("Initializing detectors...")
    image_detector = ImageDeepfakeDetector()
    video_detector = VideoDeepfakeDetector()
    audio_detector = AudioDeepfakeDetector()
    print("Detectors initialized successfully!")


def query_longcat_ai(prompt: str, file_type: str) -> Optional[Dict]:
    """
    Query Longcat AI API for additional analysis
    
    Args:
        prompt: Analysis prompt
        file_type: Type of media ('image', 'video', 'audio')
    
    Returns:
        Dict containing AI response or None
    """
    if not Config.LONGCAT_API_KEY:
        return None
    
    try:
        headers = {
            'Authorization': f'Bearer {Config.LONGCAT_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'prompt': prompt,
            'context': f'Analyzing {file_type} for deepfake detection',
            'max_tokens': 500
        }
        
        response = requests.post(
            f"{Config.LONGCAT_API_URL}/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Longcat AI API error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Failed to query Longcat AI: {e}")
        return None


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'detectors': {
            'image': image_detector is not None,
            'video': video_detector is not None,
            'audio': audio_detector is not None
        }
    })


@app.route('/api/detect/image', methods=['POST'])
def detect_image():
    """Detect deepfake in uploaded image"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename, 'image'):
        return jsonify({'error': 'Invalid file type'}), 400
    
    try:
        # Save file
        file_path, file_hash = save_uploaded_file(file, 'image')
        
        # Create output directory
        output_dir = Config.RESULTS_FOLDER / file_hash
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate explanation
        results = image_detector.generate_explanation(file_path, output_dir)
        
        # Add file type
        results['file_type'] = 'image'
        results['file_hash'] = file_hash
        
        # Create summary report
        summary_path = output_dir / 'summary_report.png'
        create_summary_report(
            {
                'file_type': 'image',
                'prediction': results['detection']['prediction'],
                'confidence': results['detection']['confidence'],
                'scores': results['detection']['raw_scores'],
                'explanation': {
                    'key_findings': results['key_findings'],
                    'reasoning': results['reasoning']
                }
            },
            summary_path
        )
        results['explanations']['summary_report'] = str(summary_path)
        
        # Optionally query Longcat AI for enhanced explanation
        if Config.LONGCAT_API_KEY:
            ai_prompt = f"""
            An image was analyzed for deepfake detection with the following results:
            - Prediction: {results['detection']['prediction']}
            - Confidence: {results['detection']['confidence']:.2%}
            - Key findings: {', '.join(results['key_findings'][:3])}
            
            Provide a brief, user-friendly explanation of what this means and why the image was classified this way.
            """
            
            ai_response = query_longcat_ai(ai_prompt, 'image')
            if ai_response:
                results['ai_enhanced_explanation'] = ai_response
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/detect/video', methods=['POST'])
def detect_video():
    """Detect deepfake in uploaded video"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename, 'video'):
        return jsonify({'error': 'Invalid file type'}), 400
    
    try:
        # Save file
        file_path, file_hash = save_uploaded_file(file, 'video')
        
        # Create output directory
        output_dir = Config.RESULTS_FOLDER / file_hash
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate explanation
        results = video_detector.generate_explanation(file_path, output_dir)
        
        # Add file type
        results['file_type'] = 'video'
        results['file_hash'] = file_hash
        
        # Create summary report
        summary_path = output_dir / 'summary_report.png'
        create_summary_report(
            {
                'file_type': 'video',
                'prediction': results['detection']['prediction'],
                'confidence': results['detection']['confidence'],
                'scores': results['detection']['raw_scores'],
                'explanation': {
                    'key_findings': results['key_findings'],
                    'reasoning': results['reasoning']
                }
            },
            summary_path
        )
        results['explanations']['summary_report'] = str(summary_path)
        
        # Optionally query Longcat AI
        if Config.LONGCAT_API_KEY:
            ai_prompt = f"""
            A video was analyzed for deepfake detection with temporal analysis:
            - Prediction: {results['detection']['prediction']}
            - Confidence: {results['detection']['confidence']:.2%}
            - Frames analyzed: {results['detection']['temporal_analysis']['num_frames_analyzed']}
            - Key findings: {', '.join(results['key_findings'][:3])}
            
            Provide a brief explanation focusing on what temporal analysis revealed.
            """
            
            ai_response = query_longcat_ai(ai_prompt, 'video')
            if ai_response:
                results['ai_enhanced_explanation'] = ai_response
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/detect/audio', methods=['POST'])
def detect_audio():
    """Detect deepfake in uploaded audio"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename, 'audio'):
        return jsonify({'error': 'Invalid file type'}), 400
    
    try:
        # Save file
        file_path, file_hash = save_uploaded_file(file, 'audio')
        
        # Create output directory
        output_dir = Config.RESULTS_FOLDER / file_hash
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate explanation
        results = audio_detector.generate_explanation(file_path, output_dir)
        
        # Add file type
        results['file_type'] = 'audio'
        results['file_hash'] = file_hash
        
        # Create summary report
        summary_path = output_dir / 'summary_report.png'
        create_summary_report(
            {
                'file_type': 'audio',
                'prediction': results['detection']['prediction'],
                'confidence': results['detection']['confidence'],
                'scores': results['detection']['raw_scores'],
                'explanation': {
                    'key_findings': results['key_findings'],
                    'reasoning': results['reasoning']
                }
            },
            summary_path
        )
        results['explanations']['summary_report'] = str(summary_path)
        
        # Optionally query Longcat AI
        if Config.LONGCAT_API_KEY:
            ai_prompt = f"""
            An audio file was analyzed for deepfake detection:
            - Prediction: {results['detection']['prediction']}
            - Confidence: {results['detection']['confidence']:.2%}
            - Spectral artifacts: {results['artifacts']['phase_coherence']:.3f}
            - Key findings: {', '.join(results['key_findings'][:3])}
            
            Explain what spectral analysis revealed about voice authenticity.
            """
            
            ai_response = query_longcat_ai(ai_prompt, 'audio')
            if ai_response:
                results['ai_enhanced_explanation'] = ai_response
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/results/<file_hash>/<filename>', methods=['GET'])
def get_result_file(file_hash, filename):
    """Retrieve result file"""
    try:
        file_path = Config.RESULTS_FOLDER / file_hash / filename
        
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(file_path)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/cleanup', methods=['POST'])
def cleanup():
    """Clean up old files"""
    try:
        hours = request.json.get('max_age_hours', 24)
        cleanup_old_files(Config.UPLOAD_FOLDER, hours)
        cleanup_old_files(Config.RESULTS_FOLDER, hours)
        
        return jsonify({'message': f'Cleaned up files older than {hours} hours'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.before_request
def before_first_request():
    """Initialize on first request"""
    global image_detector, video_detector, audio_detector
    
    if image_detector is None:
        # Create necessary directories
        Config.create_directories()
        
        # Initialize detectors
        init_detectors()


if __name__ == '__main__':
    # Create directories
    Config.create_directories()
    
    # Initialize detectors
    init_detectors()
    
    # Run server
    print(f"Starting Deepfake Detection API on port {Config.FLASK_PORT}...")
    print(f"Longcat AI integration: {'Enabled' if Config.LONGCAT_API_KEY else 'Disabled'}")
    app.run(host='0.0.0.0', port=Config.FLASK_PORT, debug=Config.FLASK_DEBUG)
