import os
import json
import tempfile
import yt_dlp
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from pathlib import Path
import logging
from io import BytesIO

# Import custom modules
try:
    from config import TEMP_DIR, FLASK_PORT, FLASK_HOST, CORS_ORIGINS
    from errors import register_error_handlers, VideoDownloaderError
    from utils import validate_url, validate_language_code, validate_subtitle_format
except ImportError:
    # Fallback values if config module not found
    TEMP_DIR = tempfile.gettempdir()
    FLASK_PORT = 5000
    FLASK_HOST = '0.0.0.0'
    CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:3001', 'http://localhost:5173']

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, origins=CORS_ORIGINS)

# Register error handlers
register_error_handlers(app)

# Global download progress store
download_progress = {}

def create_progress_hook(session_id):
    """Create a progress hook for yt-dlp that tracks download progress"""
    def progress_hook(d):
        if d['status'] == 'downloading':
            # Extract progress information
            total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
            downloaded_bytes = d.get('downloaded_bytes', 0)
            
            # Calculate percentage
            percentage = 0
            if total_bytes > 0:
                percentage = (downloaded_bytes / total_bytes) * 100
            
            # Update progress store
            download_progress[session_id] = {
                'status': 'downloading',
                'percentage': round(percentage, 2),
                'downloaded_bytes': downloaded_bytes,
                'total_bytes': total_bytes,
                'speed': d.get('speed', 0),
                'eta': d.get('eta', 0),
                'filename': d.get('filename', 'Unknown')
            }
            
            # Log progress for debugging
            if percentage % 10 < 1:  # Log every ~10%
                logger.info(f"Download progress: {percentage:.1f}% ({downloaded_bytes}/{total_bytes} bytes)")
        elif d['status'] == 'finished':
            download_progress[session_id] = {
                'status': 'finished',
                'percentage': 100,
                'filename': d.get('filename', 'Unknown')
            }
        elif d['status'] == 'error':
            download_progress[session_id] = {
                'status': 'error',
                'error': str(d.get('error', 'Unknown error'))
            }
    return progress_hook

def cleanup_progress(session_id, delay=60):
    """Clean up progress data after a delay"""
    import threading
    def cleanup():
        import time
        time.sleep(delay)
        if session_id in download_progress:
            del download_progress[session_id]
    threading.Thread(target=cleanup, daemon=True).start()


class VideoDownloaderService:
    """Service for extracting video information and handling downloads"""
    
    @staticmethod
    def extract_video_info(url):
        """
        Extract complete video information including formats, audio, and subtitles
        Uses enhanced yt-dlp configuration to bypass YouTube restrictions
        """
        try:
            logger.info("Extracting video info with enhanced yt-dlp configuration")
            
            # Enhanced yt-dlp options to bypass YouTube restrictions
            ydl_opts = {
                'quiet': False,
                'no_warnings': False,
                'skip_download': True,
                'socket_timeout': 30,
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                # Explicitly specify ffmpeg location
                'ffmpeg_location': r'C:\Users\LEGENDARY\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin',
                # Use multiple player clients to get maximum format availability
                'extractor_args': {
                    'youtube': {
                        'player_client': ['android', 'ios', 'web', 'tv_embedded'],
                        'player_skip': ['webpage', 'configs'],
                        'skip': ['hls', 'dash'],  # Skip adaptive formats that need merging
                    }
                },
                'http_headers': {
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-us,en;q=0.5',
                    'Sec-Fetch-Mode': 'navigate',
                },
                # Prefer formats with both video and audio
                'format_sort': ['res', 'ext:mp4:m4a', 'vcodec:h264', 'acodec:m4a'],
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
            
            # Extract and structure the data
            from utils import detect_platform
            
            video_data = {
                'title': info.get('title', 'Unknown'),
                'description': info.get('description', ''),
                'thumbnail': info.get('thumbnail', ''),
                'uploader': info.get('uploader', ''),
                'upload_date': info.get('upload_date', ''),
                'view_count': info.get('view_count', 0),
                'duration': info.get('duration', 0),
                'webpage_url': info.get('webpage_url', url),
                'ext': info.get('ext', 'mp4'),
                'filesize': info.get('filesize', 0),
                'resolution': info.get('resolution', ''),
                'platform': detect_platform(url),  # Add platform detection
                'formats': VideoDownloaderService._extract_formats(info.get('formats', [])),
                'subtitles': info.get('subtitles', {}),
                'automatic_captions': info.get('automatic_captions', {}),
            }
            
            logger.info("Successfully extracted video info via yt-dlp")
            return video_data
        
        except Exception as e:
            logger.error(f"Error extracting video info: {str(e)}")
            raise Exception(f"Failed to extract video information: {str(e)}")
    
    @staticmethod
    def _extract_formats(formats):
        """Extract and structure format information"""
        structured_formats = []
        
        for fmt in formats:
            try:
                format_info = {
                    'format_id': fmt.get('format_id', ''),
                    'ext': fmt.get('ext', 'unknown'),
                    'format': fmt.get('format', ''),
                    'resolution': fmt.get('resolution', ''),
                    'height': fmt.get('height') or 0,
                    'width': fmt.get('width') or 0,
                    'fps': fmt.get('fps') or 0,
                    'vcodec': fmt.get('vcodec', 'none'),
                    'acodec': fmt.get('acodec', 'none'),
                    'abr': fmt.get('abr') or 0,
                    'tbr': fmt.get('tbr') or 0,
                    'filesize': fmt.get('filesize') or 0,
                    'url': fmt.get('url', ''),
                }
                structured_formats.append(format_info)
            except Exception as e:
                logger.warning(f"Error processing format: {str(e)}")
                continue
        
        logger.info(f"Extracted {len(structured_formats)} formats")
        if structured_formats:
            logger.info(f"Sample format: {structured_formats[0]}")
        return structured_formats
    
    @staticmethod
    def download_video(url, format_id, session_id=None):
        """Download video file with enhanced yt-dlp configuration and optional progress tracking"""
        try:
            logger.info(f"Downloading video via yt-dlp (format: {format_id})")
            
            # Initialize progress if session_id provided
            if session_id:
                download_progress[session_id] = {
                    'status': 'initializing',
                    'percentage': 0
                }
            
            # Enhanced probe options
            probe_opts = {
                'skip_download': True,
                'quiet': True,
                'socket_timeout': 30,
                'extractor_args': {
                    'youtube': {
                        'player_client': ['android', 'web'],
                        'player_skip': ['webpage'],
                    }
                },
            }

            with yt_dlp.YoutubeDL(probe_opts) as ydl_probe:
                info = ydl_probe.extract_info(url, download=False)

            selected_fmt = None
            all_formats = info.get('formats', [])
            for f in all_formats:
                if str(f.get('format_id')) == str(format_id):
                    selected_fmt = f
                    break

            fmt_string = str(format_id)
            if selected_fmt:
                vcodec = selected_fmt.get('vcodec') or 'none'
                acodec = selected_fmt.get('acodec') or 'none'
                height = selected_fmt.get('height') or 0
                if vcodec != 'none' and acodec == 'none':
                    progressive = [
                        f for f in all_formats
                        if (f.get('vcodec') or 'none') != 'none'
                        and (f.get('acodec') or 'none') != 'none'
                        and (f.get('height') or 0) > 0
                        and (height == 0 or (f.get('height') or 0) <= height)
                    ]
                    progressive.sort(key=lambda f: (f.get('height') or 0, f.get('tbr') or 0), reverse=True)
                    if progressive:
                        fmt_string = str(progressive[0].get('format_id'))
                    else:
                        fmt_string = f"{format_id}+bestaudio/best"

            # Enhanced download options
            ydl_opts = {
                'format': fmt_string,
                'outtmpl': os.path.join(TEMP_DIR, '%(title)s.%(ext)s'),
                'socket_timeout': 30,
                'merge_output_format': 'mp4',
                # Explicitly specify ffmpeg location
                'ffmpeg_location': r'C:\Users\LEGENDARY\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin',
                'extractor_args': {
                    'youtube': {
                        'player_client': ['android', 'ios', 'web', 'tv_embedded'],
                        'player_skip': ['webpage', 'configs'],
                    }
                },
                'http_headers': {
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-us,en;q=0.5',
                    'Sec-Fetch-Mode': 'navigate',
                },
            }
            
            # Add progress hook if session_id provided
            if session_id:
                ydl_opts['progress_hooks'] = [create_progress_hook(session_id)]

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                file_path = ydl.prepare_filename(info)

            logger.info(f"Successfully downloaded via yt-dlp: {file_path}")
            return file_path

        except Exception as e:
            if session_id:
                download_progress[session_id] = {
                    'status': 'error',
                    'error': str(e)
                }
            logger.error(f"Error downloading video: {str(e)}")
            raise Exception(f"Failed to download video: {str(e)}")
    
    @staticmethod
    def download_audio(url, format_id):
        """Download audio file"""
        try:
            ydl_opts = {
                'format': format_id,
                'quiet': False,
                'no_warnings': False,
                'outtmpl': os.path.join(TEMP_DIR, '%(title)s.%(ext)s'),
                'socket_timeout': 30,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                file_path = ydl.prepare_filename(info)
            
            return file_path
        
        except Exception as e:
            logger.error(f"Error downloading audio: {str(e)}")
            raise Exception(f"Failed to download audio: {str(e)}")
    
    @staticmethod
    def download_subtitle(url, lang, sub_format):
        """
        Download subtitle file with format conversion
        
        Args:
            url: Video URL
            lang: Language code (e.g., 'en', 'fr')
            sub_format: Subtitle format ('srt' or 'vtt')
        
        Returns:
            Tuple of (file_path, file_content, filename)
        """
        try:
            # Create temp directory for this download
            temp_sub_dir = os.path.join(TEMP_DIR, 'subtitles')
            os.makedirs(temp_sub_dir, exist_ok=True)
            
            # Determine format and write options
            if sub_format.lower() == 'srt':
                sub_format_opt = 'srt'
                write_sub = '--write-sub'
            else:
                sub_format_opt = 'vtt'
                write_sub = '--write-auto-sub'
            
            # yt-dlp options for subtitle download
            ydl_opts = {
                'skip_download': True,
                'quiet': False,
                'no_warnings': False,
                'writesubtitles': True,
                'writeautomaticsub': True,
                'subtitlesformat': sub_format_opt,
                'subtitleslangs': [lang],
                'outtmpl': os.path.join(temp_sub_dir, '%(title)s.%(ext)s'),
                'socket_timeout': 30,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                # Extract subtitle URL from info
                subtitles = info.get('subtitles', {})
                auto_captions = info.get('automatic_captions', {})
                
                # Look for the requested language
                subtitle_data = None
                subtitle_type = 'manual'
                
                if lang in subtitles:
                    subtitle_data = subtitles[lang]
                elif lang in auto_captions:
                    subtitle_data = auto_captions[lang]
                    subtitle_type = 'auto'
                else:
                    raise Exception(f"Subtitle not found for language: {lang}")
                
                # Find the requested format
                subtitle_url = None
                for sub in subtitle_data:
                    if sub.get('ext') == sub_format:
                        subtitle_url = sub.get('url')
                        break
                
                if not subtitle_url and subtitle_data:
                    # Fall back to first available format and convert if needed
                    subtitle_url = subtitle_data[0].get('url')
                
                if not subtitle_url:
                    raise Exception(f"Subtitle URL not found for language: {lang}")
                
                # Download subtitle content
                import urllib.request
                subtitle_content = urllib.request.urlopen(subtitle_url).read()
                
                # Convert VTT to SRT if needed
                if sub_format.lower() == 'srt' and subtitle_url.endswith('.vtt'):
                    subtitle_content = VideoDownloaderService._convert_vtt_to_srt(subtitle_content.decode('utf-8'))
                    subtitle_content = subtitle_content.encode('utf-8')
                
                # Create filename
                video_title = info.get('title', 'subtitle')
                filename = f"{video_title}_{lang}.{sub_format}"
                
                return subtitle_content, filename
        
        except Exception as e:
            logger.error(f"Error downloading subtitle: {str(e)}")
            raise Exception(f"Failed to download subtitle: {str(e)}")
    
    @staticmethod
    def _convert_vtt_to_srt(vtt_content):
        """
        Convert VTT subtitle format to SRT format
        
        VTT format:
            WEBVTT
            
            00:00:00.000 --> 00:00:05.000
            This is a subtitle
            
        SRT format:
            1
            00:00:00,000 --> 00:00:05,000
            This is a subtitle
        """
        import re
        cues = []
        current = None
        for raw in vtt_content.split('\n'):
            line = raw.strip()
            if not line:
                if current and current.get('text'):
                    cues.append(current)
                    current = None
                continue
            if line.upper().startswith('WEBVTT') or line.upper().startswith('NOTE') or line.upper().startswith('STYLE'):
                continue
            m = re.match(r'(\d{2}:\d{2}:\d{2}\.\d{3}|\d{2}:\d{2}\.\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2}\.\d{3}|\d{2}:\d{2}\.\d{3})', line)
            if m:
                if current and current.get('text'):
                    cues.append(current)
                start = m.group(1).replace('.', ',')
                end = m.group(2).replace('.', ',')
                if len(start.split(':')) == 2:
                    start = '00:' + start
                if len(end.split(':')) == 2:
                    end = '00:' + end
                current = {'start': start, 'end': end, 'text': []}
            else:
                if current:
                    if not line.startswith('<'):
                        current['text'].append(line)
        if current and current.get('text'):
            cues.append(current)
        srt = []
        idx = 1
        for c in cues:
            srt.append(str(idx))
            srt.append(f"{c['start']} --> {c['end']}")
            srt.extend(c['text'])
            srt.append('')
            idx += 1
        return '\n'.join(srt)


# API Routes

@app.route('/extract', methods=['POST'])
def extract():
    """
    Extract video information from URL
    
    Request body:
    {
        "url": "https://youtube.com/watch?v=..."
    }
    
    Response:
    {
        "title": "...",
        "description": "...",
        "thumbnail": "...",
        "formats": [...],
        "subtitles": {...},
        "automatic_captions": {...},
        ...
    }
    """
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        if not validate_url(url):
            return jsonify({'error': 'Invalid URL'}), 400
        
        video_data = VideoDownloaderService.extract_video_info(url)
        return jsonify(video_data), 200
    
    except Exception as e:
        logger.error(f"Extract error: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/download', methods=['GET'])
def download():
    """
    Download video, audio, or subtitle file
    
    Query parameters:
    - type: 'video', 'audio', or 'subtitle'
    - url: Video URL
    - format_id: Format ID (for video/audio)
    - lang: Language code (for subtitle)
    - format: Subtitle format 'srt' or 'vtt' (for subtitle)
    """
    try:
        download_type = request.args.get('type')
        url = request.args.get('url')
        
        if not download_type or not url:
            return jsonify({'error': 'type and url parameters are required'}), 400
        if not validate_url(url):
            return jsonify({'error': 'Invalid URL'}), 400
        
        if download_type == 'video':
            format_id = request.args.get('format_id')
            if not format_id:
                return jsonify({'error': 'format_id is required for video download'}), 400
            
            file_path = VideoDownloaderService.download_video(url, format_id)
            return send_file(file_path, as_attachment=True)
        
        elif download_type == 'audio':
            format_id = request.args.get('format_id')
            if not format_id:
                return jsonify({'error': 'format_id is required for audio download'}), 400
            
            file_path = VideoDownloaderService.download_audio(url, format_id)
            return send_file(file_path, as_attachment=True)
        
        elif download_type == 'subtitle':
            lang = request.args.get('lang')
            sub_format = request.args.get('format', 'srt')
            
            if not lang:
                return jsonify({'error': 'lang parameter is required for subtitle download'}), 400
            if not validate_language_code(lang):
                return jsonify({'error': 'Invalid language code'}), 400
            if not validate_subtitle_format(sub_format):
                return jsonify({'error': 'Invalid subtitle format'}), 400
            
            subtitle_content, filename = VideoDownloaderService.download_subtitle(url, lang, sub_format)
            
            mimetype = 'application/x-subrip' if sub_format.lower() == 'srt' else 'text/vtt'
            return send_file(BytesIO(subtitle_content), mimetype=mimetype, as_attachment=True, download_name=filename)
        
        else:
            return jsonify({'error': 'Invalid type. Must be video, audio, or subtitle'}), 400
    
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/download/progress/<session_id>', methods=['GET'])
def get_download_progress(session_id):
    """Get download progress for a specific session"""
    if session_id in download_progress:
        progress_data = download_progress[session_id].copy()
        
        # Format speed and ETA for display
        if 'speed' in progress_data and progress_data['speed']:
            speed_mbps = progress_data['speed'] / (1024 * 1024)  # Convert to MB/s
            progress_data['speed_formatted'] = f"{speed_mbps:.2f} MB/s"
        
        if 'eta' in progress_data and progress_data['eta']:
            eta_mins = progress_data['eta'] // 60
            eta_secs = progress_data['eta'] % 60
            progress_data['eta_formatted'] = f"{int(eta_mins)}m {int(eta_secs)}s"
        
        return jsonify(progress_data), 200
    else:
        return jsonify({'status': 'not_found', 'error': 'Session not found'}), 404


@app.route('/download/start', methods=['POST'])
def start_download():
    """Start a download and return session ID for progress tracking"""
    import uuid
    import threading
    
    try:
        data = request.get_json()
        download_type = data.get('type')
        url = data.get('url')
        format_id = data.get('format_id')
        
        if not download_type or not url:
            return jsonify({'error': 'type and url are required'}), 400
        if not validate_url(url):
            return jsonify({'error': 'Invalid URL'}), 400
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Initialize progress
        download_progress[session_id] = {
            'status': 'queued',
            'percentage': 0
        }
        
        def download_task():
            try:
                if download_type == 'video':
                    if not format_id:
                        download_progress[session_id] = {
                            'status': 'error',
                            'error': 'format_id is required for video download'
                        }
                        return
                    
                    file_path = VideoDownloaderService.download_video(url, format_id, session_id)
                    download_progress[session_id]['file_path'] = file_path
                    download_progress[session_id]['status'] = 'completed'
                    
                elif download_type == 'audio':
                    if not format_id:
                        download_progress[session_id] = {
                            'status': 'error',
                            'error': 'format_id is required for audio download'
                        }
                        return
                    
                    file_path = VideoDownloaderService.download_audio(url, format_id)
                    download_progress[session_id]['file_path'] = file_path
                    download_progress[session_id]['status'] = 'completed'
                
                # Schedule cleanup
                cleanup_progress(session_id, delay=300)  # 5 minutes
                
            except Exception as e:
                download_progress[session_id] = {
                    'status': 'error',
                    'error': str(e)
                }
        
        # Start download in background thread
        thread = threading.Thread(target=download_task, daemon=True)
        thread.start()
        
        return jsonify({
            'session_id': session_id,
            'status': 'started',
            'message': 'Download started. Use session_id to track progress.'
        }), 200
        
    except Exception as e:
        logger.error(f"Start download error: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/download/file/<session_id>', methods=['GET'])
def download_file(session_id):
    """Download the completed file for a session"""
    if session_id not in download_progress:
        return jsonify({'error': 'Session not found'}), 404
    
    progress = download_progress[session_id]
    
    if progress.get('status') != 'completed':
        return jsonify({'error': 'Download not completed yet'}), 400
    
    file_path = progress.get('file_path')
    if not file_path or not os.path.exists(file_path):
        return jsonify({'error': 'File not found'}), 404
    
    return send_file(file_path, as_attachment=True)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Video Downloader API is running'}), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(TEMP_DIR, exist_ok=True)
    
    logger.info(f"Starting Flask server on {FLASK_HOST}:{FLASK_PORT}")
    logger.info(f"Temp directory: {TEMP_DIR}")
    
    # Run Flask app
    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=True,
        threaded=True
    )
