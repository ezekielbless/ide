"""
Custom error classes and handlers for the video downloader
"""

from flask import jsonify


class VideoDownloaderError(Exception):
    """Base exception for video downloader"""
    
    def __init__(self, message, status_code=400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class InvalidURLError(VideoDownloaderError):
    """Raised when URL is invalid"""
    
    def __init__(self, message="Invalid URL provided"):
        super().__init__(message, 400)


class ExtractionError(VideoDownloaderError):
    """Raised when video information extraction fails"""
    
    def __init__(self, message="Failed to extract video information"):
        super().__init__(message, 400)


class DownloadError(VideoDownloaderError):
    """Raised when download fails"""
    
    def __init__(self, message="Failed to download file"):
        super().__init__(message, 400)


class SubtitleNotFoundError(VideoDownloaderError):
    """Raised when requested subtitle is not found"""
    
    def __init__(self, language="Unknown"):
        message = f"Subtitle not found for language: {language}"
        super().__init__(message, 404)


class FormatNotFoundError(VideoDownloaderError):
    """Raised when requested format is not found"""
    
    def __init__(self, format_id="Unknown"):
        message = f"Format not found: {format_id}"
        super().__init__(message, 404)


class PlatformNotSupportedError(VideoDownloaderError):
    """Raised when platform is not supported"""
    
    def __init__(self, platform="Unknown"):
        message = f"Platform not supported: {platform}"
        super().__init__(message, 400)


def register_error_handlers(app):
    """
    Register error handlers with Flask app
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(VideoDownloaderError)
    def handle_downloader_error(error):
        return jsonify({
            'error': error.message,
            'status': 'error'
        }), error.status_code
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Bad request',
            'status': 'error'
        }), 400
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Endpoint not found',
            'status': 'error'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'error': 'Internal server error',
            'status': 'error'
        }), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        return jsonify({
            'error': str(error),
            'status': 'error'
        }), 500
