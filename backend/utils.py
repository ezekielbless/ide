"""
Utility functions for the video downloader
"""

import os
import shutil
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def clean_temp_dir(temp_dir, max_age_hours=24):
    """
    Clean temporary directory, removing files older than max_age_hours
    
    Args:
        temp_dir: Path to temporary directory
        max_age_hours: Maximum age of files in hours
    """
    try:
        import time
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        for filename in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, filename)
            
            try:
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getmtime(file_path)
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        logger.info(f"Removed old temp file: {filename}")
                elif os.path.isdir(file_path):
                    if file_age > max_age_seconds:
                        shutil.rmtree(file_path)
                        logger.info(f"Removed old temp dir: {filename}")
            except Exception as e:
                logger.warning(f"Failed to remove temp file {filename}: {str(e)}")
    
    except Exception as e:
        logger.error(f"Error cleaning temp directory: {str(e)}")


def validate_url(url):
    """
    Validate if URL is a valid video URL
    
    Args:
        url: URL string to validate
    
    Returns:
        bool: True if URL is valid, False otherwise
    """
    try:
        from urllib.parse import urlparse
        result = urlparse(url)
        return all([result.scheme in ['http', 'https'], result.netloc])
    except Exception:
        return False


def detect_platform(url):
    """
    Detect the platform/source of a video URL
    
    Args:
        url: URL string to analyze
    
    Returns:
        dict: Platform information with 'name' and 'icon' keys
    """
    url_lower = url.lower()
    
    # Platform detection patterns
    platforms = [
        {
            'patterns': ['youtube.com', 'youtu.be'],
            'name': 'YouTube',
            'icon': '🎬',
            'color': '#FF0000'
        },
        {
            'patterns': ['facebook.com', 'fb.watch', 'fb.com'],
            'name': 'Facebook',
            'icon': '📘',
            'color': '#1877F2'
        },
        {
            'patterns': ['instagram.com'],
            'name': 'Instagram',
            'icon': '📷',
            'color': '#E4405F'
        },
        {
            'patterns': ['twitter.com', 'x.com'],
            'name': 'Twitter/X',
            'icon': '🐦',
            'color': '#1DA1F2'
        },
        {
            'patterns': ['tiktok.com'],
            'name': 'TikTok',
            'icon': '🎵',
            'color': '#000000'
        },
        {
            'patterns': ['vimeo.com'],
            'name': 'Vimeo',
            'icon': '🎥',
            'color': '#1AB7EA'
        },
        {
            'patterns': ['reddit.com', 'redd.it'],
            'name': 'Reddit',
            'icon': '🤖',
            'color': '#FF4500'
        },
        {
            'patterns': ['dailymotion.com'],
            'name': 'Dailymotion',
            'icon': '▶️',
            'color': '#0066DC'
        },
        {
            'patterns': ['twitch.tv'],
            'name': 'Twitch',
            'icon': '🎮',
            'color': '#9146FF'
        },
    ]
    
    # Check each platform
    for platform in platforms:
        if any(pattern in url_lower for pattern in platform['patterns']):
            return platform
    
    # Default/unknown platform
    return {
        'name': 'Unknown',
        'icon': '🌐',
        'color': '#666666'
    }


def validate_language_code(lang_code):
    """
    Validate language code format
    
    Args:
        lang_code: Language code (e.g., 'en', 'fr')
    
    Returns:
        bool: True if valid, False otherwise
    """
    if not isinstance(lang_code, str):
        return False
    
    # Simple validation: 2-3 character alphabetic codes
    return bool(lang_code) and len(lang_code) <= 5 and lang_code.replace('-', '').isalpha()


def validate_subtitle_format(sub_format):
    """
    Validate subtitle format
    
    Args:
        sub_format: Subtitle format string (e.g., 'srt', 'vtt')
    
    Returns:
        bool: True if valid format, False otherwise
    """
    valid_formats = ['srt', 'vtt', 'json3', 'txt']
    return sub_format.lower() in valid_formats


def format_file_size(size_bytes):
    """
    Format bytes to human readable size
    
    Args:
        size_bytes: Size in bytes
    
    Returns:
        str: Formatted size (e.g., '10.5 MB')
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def get_video_title_safe(title):
    """
    Make video title safe for file names
    
    Args:
        title: Original video title
    
    Returns:
        str: Safe filename
    """
    import re
    
    # Remove invalid filename characters
    safe_title = re.sub(r'[<>:"/\\|?*]', '', title)
    safe_title = safe_title.strip()
    
    # Limit length
    if len(safe_title) > 200:
        safe_title = safe_title[:200]
    
    return safe_title


def is_youtube_url(url):
    """
    Check if URL is YouTube URL
    
    Args:
        url: URL string
    
    Returns:
        bool: True if YouTube URL
    """
    return 'youtube.com' in url or 'youtu.be' in url


def is_vimeo_url(url):
    """
    Check if URL is Vimeo URL
    
    Args:
        url: URL string
    
    Returns:
        bool: True if Vimeo URL
    """
    return 'vimeo.com' in url


def extract_format_code_from_id(format_id):
    """
    Extract useful information from format ID
    
    Args:
        format_id: Format ID string (e.g., '22', '251')
    
    Returns:
        dict: Extracted information
    """
    return {
        'format_id': format_id,
        'is_audio_only': int(format_id) > 100 if format_id.isdigit() else False
    }
