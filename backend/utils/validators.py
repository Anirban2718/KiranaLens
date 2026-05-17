"""Validation utilities"""
import logging
from typing import List

logger = logging.getLogger(__name__)


def validate_images(image_files: List) -> bool:
    """
    Validate uploaded image files.
    
    Args:
        image_files: List of uploaded files
        
    Returns:
        True if valid, raises ValueError otherwise
    """
    if not image_files or len(image_files) == 0:
        raise ValueError("At least one image is required")
    
    if len(image_files) > 4:
        raise ValueError("Maximum 4 images allowed")
    
    allowed_types = {"image/jpeg", "image/png", "image/jpg", "image/webp"}
    
    for image_file in image_files:
        if not image_file.filename:
            raise ValueError("Image file has no name")
        
        if image_file.content_type not in allowed_types:
            raise ValueError(f"Invalid image format: {image_file.content_type}. Allowed: JPEG, PNG, WebP")
        
        if image_file.size > 10 * 1024 * 1024:  # 10MB limit
            raise ValueError(f"Image too large: {image_file.filename}. Max 10MB")
    
    return True


def validate_coordinates(latitude: float, longitude: float) -> bool:
    """Validate GPS coordinates"""
    if not (-90 <= latitude <= 90):
        raise ValueError(f"Invalid latitude: {latitude}")
    
    if not (-180 <= longitude <= 180):
        raise ValueError(f"Invalid longitude: {longitude}")
    
    return True
