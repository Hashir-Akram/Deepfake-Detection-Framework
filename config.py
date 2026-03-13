"""
Configuration file for Deepfake Detection Framework
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Main configuration class"""
    
    # Project paths
    BASE_DIR = Path(__file__).parent
    UPLOAD_FOLDER = BASE_DIR / 'uploads'
    RESULTS_FOLDER = BASE_DIR / 'results'
    MODELS_FOLDER = BASE_DIR / 'models' / 'pretrained'
    
    # API Configuration
    LONGCAT_API_KEY = os.getenv('LONGCAT_API_KEY', '')
    LONGCAT_API_URL = os.getenv('LONGCAT_API_URL', 'https://api.longcat.ai/v1')
    
    # Model Configuration
    CONFIDENCE_THRESHOLD = float(os.getenv('MODEL_CONFIDENCE_THRESHOLD', 0.5))
    EXPLANATION_DETAIL = os.getenv('EXPLANATION_DETAIL_LEVEL', 'high')
    
    # Server Configuration
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
    
    # File Upload Configuration
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE_MB', 100)) * 1024 * 1024  # Convert to bytes
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm'}
    ALLOWED_AUDIO_EXTENSIONS = {'mp3', 'wav', 'ogg', 'flac', 'm4a'}
    
    # XAI Configuration
    XAI_METHODS = {
        'image': ['gradcam', 'lime', 'shap'],
        'video': ['gradcam', 'temporal_attention'],
        'audio': ['spectrogram_analysis', 'shap']
    }
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist"""
        for folder in [cls.UPLOAD_FOLDER, cls.RESULTS_FOLDER, cls.MODELS_FOLDER]:
            folder.mkdir(parents=True, exist_ok=True)
