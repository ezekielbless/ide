"""
Configuration settings for the video downloader backend
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Temporary directory for downloads
TEMP_DIR = os.path.join(os.path.expanduser('~'), '.video_downloader', 'temp')
os.makedirs(TEMP_DIR, exist_ok=True)

# Flask configuration
FLASK_DEBUG = True
FLASK_HOST = '0.0.0.0'
FLASK_PORT = 5000

# yt-dlp configuration
YDL_OPTS = {
    'quiet': False,
    'no_warnings': False,
    'socket_timeout': 30,
    'http_headers': {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
}

# CORS configuration
CORS_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:3001',
    'http://localhost:5173',
    'http://127.0.0.1:3000',
    'http://127.0.0.1:3001',
    'http://127.0.0.1:5173',
]

# Subtitle configuration
SUBTITLE_FORMATS = ['srt', 'vtt', 'json3']
DEFAULT_SUBTITLE_FORMAT = 'srt'

# Logging configuration
LOG_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, 'downloader.log')
LOG_LEVEL = 'INFO'
