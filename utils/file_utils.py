"""
File handling utilities
"""
import os
import hashlib
from pathlib import Path
from typing import Tuple, Optional
from werkzeug.utils import secure_filename
from config import Config


def allowed_file(filename: str, file_type: str) -> bool:
    """
    Check if file extension is allowed
    
    Args:
        filename: Name of the file
        file_type: Type of file ('image', 'video', 'audio')
    
    Returns:
        bool: True if file is allowed, False otherwise
    """
    if '.' not in filename:
        return False
    
    ext = filename.rsplit('.', 1)[1].lower()
    
    if file_type == 'image':
        return ext in Config.ALLOWED_IMAGE_EXTENSIONS
    elif file_type == 'video':
        return ext in Config.ALLOWED_VIDEO_EXTENSIONS
    elif file_type == 'audio':
        return ext in Config.ALLOWED_AUDIO_EXTENSIONS
    
    return False


def get_file_hash(file_path: Path) -> str:
    """
    Calculate MD5 hash of a file
    
    Args:
        file_path: Path to the file
    
    Returns:
        str: MD5 hash of the file
    """
    md5_hash = hashlib.md5()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            md5_hash.update(chunk)
    return md5_hash.hexdigest()


def save_uploaded_file(file, file_type: str) -> Tuple[Path, str]:
    """
    Save uploaded file to disk
    
    Args:
        file: File object from request
        file_type: Type of file ('image', 'video', 'audio')
    
    Returns:
        Tuple[Path, str]: Path to saved file and file hash
    """
    filename = secure_filename(file.filename)
    file_ext = filename.rsplit('.', 1)[1].lower()
    
    # Generate unique filename using hash
    temp_path = Config.UPLOAD_FOLDER / filename
    file.save(temp_path)
    
    file_hash = get_file_hash(temp_path)
    unique_filename = f"{file_hash}.{file_ext}"
    final_path = Config.UPLOAD_FOLDER / unique_filename
    
    # Rename to unique filename
    if temp_path != final_path:
        temp_path.rename(final_path)
    
    return final_path, file_hash


def cleanup_old_files(folder: Path, max_age_hours: int = 24):
    """
    Remove files older than specified hours
    
    Args:
        folder: Folder to clean up
        max_age_hours: Maximum age of files in hours
    """
    import time
    current_time = time.time()
    max_age_seconds = max_age_hours * 3600
    
    for file_path in folder.iterdir():
        if file_path.is_file():
            file_age = current_time - file_path.stat().st_mtime
            if file_age > max_age_seconds:
                file_path.unlink()
