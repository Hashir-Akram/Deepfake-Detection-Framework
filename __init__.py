"""Main package initialization"""
__version__ = "1.0.0"
__author__ = "Deepfake Detection Team"
__description__ = "Interpretable Deepfake Detection Framework with XAI"

from config import Config

# Initialize configuration on import
Config.create_directories()
