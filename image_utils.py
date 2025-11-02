"""
Image utilities for random image selection and local file handling.

This module provides:
- Random image selection from local images folder
- Local file to base64 conversion for LinkedIn upload
- Image validation and error handling
"""

import os
import random
import logging
from typing import Optional, List
try:
    from .config import DEFAULT_IMAGES_FOLDER, SUPPORTED_IMAGE_FORMATS, MAX_IMAGE_SIZE_MB
except ImportError:
    from config import DEFAULT_IMAGES_FOLDER, SUPPORTED_IMAGE_FORMATS, MAX_IMAGE_SIZE_MB

logger = logging.getLogger(__name__)


def get_random_image_path(images_folder: str = DEFAULT_IMAGES_FOLDER) -> Optional[str]:
    """
    Get a random image path from the images folder
    
    Args:
        images_folder: Path to images folder (default: "images")
        
    Returns:
        Random image file path if found, None otherwise
    """
    try:
        if not os.path.exists(images_folder):
            logger.warning(f"Images folder not found: {images_folder}")
            return None
        
        # Get all image files
        image_files = []
        for file in os.listdir(images_folder):
            file_lower = file.lower()
            if any(file_lower.endswith(ext) for ext in SUPPORTED_IMAGE_FORMATS):
                image_files.append(os.path.join(images_folder, file))
        
        if not image_files:
            logger.warning(f"No supported image files found in {images_folder}")
            return None
        
        # Select random image
        selected_image = random.choice(image_files)
        logger.info(f"🖼️ Selected random image: {selected_image}")
        return selected_image
        
    except Exception as e:
        logger.error(f"Error selecting random image: {e}")
        return None


def get_available_images(images_folder: str = DEFAULT_IMAGES_FOLDER) -> List[str]:
    """
    Get list of all available image files
    
    Args:
        images_folder: Path to images folder
        
    Returns:
        List of image file paths
    """
    try:
        if not os.path.exists(images_folder):
            return []
        
        image_files = []
        for file in os.listdir(images_folder):
            file_lower = file.lower()
            if any(file_lower.endswith(ext) for ext in SUPPORTED_IMAGE_FORMATS):
                image_files.append(os.path.join(images_folder, file))
        
        return image_files
        
    except Exception as e:
        logger.error(f"Error getting available images: {e}")
        return []


def validate_image_file(image_path: str) -> bool:
    """
    Validate if image file exists and is supported format
    
    Args:
        image_path: Path to image file
        
    Returns:
        True if valid, False otherwise
    """
    try:
        if not os.path.exists(image_path):
            logger.error(f"Image file not found: {image_path}")
            return False
        
        file_lower = image_path.lower()
        if not any(file_lower.endswith(ext) for ext in SUPPORTED_IMAGE_FORMATS):
            logger.error(f"Unsupported image format: {image_path}")
            return False
        
        # Check file size (LinkedIn has limits)
        file_size = os.path.getsize(image_path)
        max_size = MAX_IMAGE_SIZE_MB * 1024 * 1024  # Convert MB to bytes
        if file_size > max_size:
            logger.error(f"Image file too large: {file_size} bytes (max: {max_size})")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Error validating image file: {e}")
        return False