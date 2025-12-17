import requests
import logging
from typing import Dict, List, Optional, Tuple
import time

logger = logging.getLogger(__name__)


class CobaltService:
    """Service for downloading YouTube videos using Cobalt API"""
    
    COBALT_API_URL = "https://api.cobalt.tools"
    API_VERSION = "9"
    
    # Quality mapping from Cobalt to user-friendly names
    QUALITY_MAP = {
        'max': 'max',
        '4k': '2160',
        '1440p': '1440',
        '1080p': '1080',
        '720p': '720',
        '480p': '480',
        '360p': '360',
    }
    
    @staticmethod
    def extract_video_info(url: str) -> Dict:
        """
        Extract video information using Cobalt API
        
        Args:
            url: YouTube video URL
            
        Returns:
            Dictionary containing video metadata and available formats
            
        Raises:
            Exception: If extraction fails
        """
        try:
            logger.info(f"Extracting video info via Cobalt API for: {url}")
            
            # Cobalt API requires specific headers
            headers = {
                "Accept": "application/json",
                "Content-Type": "application/json"
            }
            
            # First, get basic video info with max quality
            payload = {
                "url": url
            }
            
            response = requests.post(
                CobaltService.COBALT_API_URL,
                json=payload,
                headers=headers,
                timeout=30
            )
            
            if response.status_code != 200:
                raise Exception(f"Cobalt API returned status {response.status_code}: {response.text}")
            
            data = response.json()
            
            if data.get('status') == 'error':
                error_msg = data.get('text', 'Unknown error from Cobalt API')
                raise Exception(f"Cobalt API error: {error_msg}")
            
            # Extract video metadata
            video_data = CobaltService._parse_cobalt_response(url, data)
            
            logger.info(f"Successfully extracted video info via Cobalt: {video_data.get('title', 'Unknown')}")
            return video_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error with Cobalt API: {str(e)}")
            raise Exception(f"Failed to connect to Cobalt API: {str(e)}")
        except Exception as e:
            logger.error(f"Error extracting video info via Cobalt: {str(e)}")
            raise
    
    @staticmethod
    def _parse_cobalt_response(url: str, cobalt_data: Dict) -> Dict:
        """
        Parse Cobalt API response into our standard format
        
        Args:
            url: Original video URL
            cobalt_data: Response from Cobalt API
            
        Returns:
            Standardized video data dictionary
        """
        # Get basic metadata from Cobalt response
        status = cobalt_data.get('status', 'error')
        
        # Create format list with available qualities
        formats = CobaltService._generate_format_list(url)
        
        # Build video data structure matching our existing format
        video_data = {
            'title': cobalt_data.get('title', 'YouTube Video'),
            'description': '',  # Cobalt doesn't provide description
            'thumbnail': cobalt_data.get('thumbnail', ''),
            'uploader': '',  # Cobalt doesn't provide uploader
            'upload_date': '',
            'view_count': 0,
            'duration': 0,
            'webpage_url': url,
            'ext': 'mp4',
            'filesize': 0,
            'resolution': '',
            'formats': formats,
            'subtitles': {},
            'automatic_captions': {},
            'cobalt_status': status,  # Track that this came from Cobalt
        }
        
        return video_data
    
    @staticmethod
    def _generate_format_list(url: str) -> List[Dict]:
        """
        Generate a list of available formats for Cobalt downloads
        
        Since Cobalt handles format selection internally, we create
        a predefined list of quality options that users can choose from.
        
        Args:
            url: Video URL
            
        Returns:
            List of format dictionaries
        """
        formats = []
        
        # Define available quality options
        quality_options = [
            {'id': 'max', 'height': 2160, 'label': '4K (Max Quality)'},
            {'id': '1080', 'height': 1080, 'label': '1080p (Full HD)'},
            {'id': '720', 'height': 720, 'label': '720p (HD)'},
            {'id': '480', 'height': 480, 'label': '480p'},
            {'id': '360', 'height': 360, 'label': '360p'},
        ]
        
        for idx, quality in enumerate(quality_options):
            format_info = {
                'format_id': quality['id'],
                'ext': 'mp4',
                'format': quality['label'],
                'resolution': f"{quality['height']}p",
                'height': quality['height'],
                'width': int(quality['height'] * 16 / 9),  # Assume 16:9 aspect ratio
                'fps': 30,
                'vcodec': 'h264',
                'acodec': 'aac',
                'abr': 128,
                'tbr': 0,
                'filesize': 0,
                'url': '',  # Cobalt provides download URL dynamically
            }
            formats.append(format_info)
        
        # Add audio-only option
        formats.append({
            'format_id': 'audio',
            'ext': 'mp3',
            'format': 'Audio Only (MP3)',
            'resolution': 'audio only',
            'height': 0,
            'width': 0,
            'fps': 0,
            'vcodec': 'none',
            'acodec': 'mp3',
            'abr': 128,
            'tbr': 128,
            'filesize': 0,
            'url': '',
        })
        
        return formats
    
    @staticmethod
    def download_video(url: str, quality: str = 'max') -> Tuple[bytes, str]:
        """
        Download video using Cobalt API
        
        Args:
            url: YouTube video URL
            quality: Quality setting (max, 1080, 720, 480, 360, audio)
            
        Returns:
            Tuple of (video_bytes, filename)
            
        Raises:
            Exception: If download fails
        """
        try:
            logger.info(f"Downloading video via Cobalt API: {url} (quality: {quality})")
            
            # Build payload
            payload = {
                "url": url
            }
            
            # Add quality-specific options if not max
            if quality != 'max':
                if quality == 'audio':
                    payload["downloadMode"] = "audio"
                    payload["audioFormat"] = "mp3"
                else:
                    payload["videoQuality"] = quality
            
            headers = {
                "Accept": "application/json",
                "Content-Type": "application/json"
            }
            
            # Request download from Cobalt
            response = requests.post(
                CobaltService.COBALT_API_URL,
                json=payload,
                headers=headers,
                timeout=30
            )
            
            if response.status_code != 200:
                raise Exception(f"Cobalt API returned status {response.status_code}: {response.text}")
            
            data = response.json()
            
            if data.get('status') == 'error':
                error_msg = data.get('text', 'Unknown error from Cobalt API')
                raise Exception(f"Cobalt API error: {error_msg}")
            
            # Get download URL from response
            download_url = None
            filename = "video.mp4"
            
            status = data.get('status')
            
            if status == 'redirect' or status == 'stream' or status == 'tunnel':
                # Direct download URL
                download_url = data.get('url')
                filename = data.get('filename', filename)
            elif status == 'picker':
                # Multiple options available (e.g., video + audio separate)
                # Pick the first video option
                picker_items = data.get('picker', [])
                if picker_items:
                    download_url = picker_items[0].get('url')
                    filename = picker_items[0].get('filename', filename)
            
            if not download_url:
                raise Exception(f"No download URL received from Cobalt API. Status: {status}, Response: {data}")
            
            logger.info(f"Downloading from Cobalt URL: {download_url}")
            
            # Download the actual file
            download_response = requests.get(download_url, timeout=300, stream=True)
            
            if download_response.status_code != 200:
                raise Exception(f"Failed to download file: HTTP {download_response.status_code}")
            
            video_bytes = download_response.content
            
            logger.info(f"Successfully downloaded {len(video_bytes)} bytes via Cobalt")
            
            return video_bytes, filename
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error downloading via Cobalt: {str(e)}")
            raise Exception(f"Failed to download via Cobalt API: {str(e)}")
        except Exception as e:
            logger.error(f"Error downloading video via Cobalt: {str(e)}")
            raise
    
    @staticmethod
    def is_available() -> bool:
        """
        Check if Cobalt API is available
        
        Returns:
            True if Cobalt API is reachable, False otherwise
        """
        try:
            response = requests.get("https://api.cobalt.tools", timeout=5)
            return response.status_code == 200
        except:
            return False
