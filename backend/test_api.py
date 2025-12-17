"""
Testing utilities and example usage for the video downloader API
"""

import requests
import json
from typing import Dict, Any

# Configure these for your environment
BACKEND_URL = "http://localhost:5000"
TEST_URLS = [
    "https://www.youtube.com/watch?v=9bZkp7q19f0",  # YouTube example
]


class APITester:
    """Test the video downloader API"""
    
    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self) -> Dict[str, Any]:
        """Check if API is healthy"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e), "status": "unhealthy"}
    
    def extract_video(self, url: str) -> Dict[str, Any]:
        """Extract video information"""
        try:
            response = self.session.post(
                f"{self.base_url}/extract",
                json={"url": url},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_download_url(
        self,
        url: str,
        download_type: str,
        format_id: str = None,
        lang: str = None,
        subtitle_format: str = None
    ) -> str:
        """Generate download URL"""
        from urllib.parse import urlencode
        
        params = {
            "type": download_type,
            "url": url
        }
        
        if format_id:
            params["format_id"] = format_id
        if lang:
            params["lang"] = lang
        if subtitle_format:
            params["format"] = subtitle_format
        
        query_string = urlencode(params)
        return f"{self.base_url}/download?{query_string}"
    
    def print_video_info(self, video_data: Dict[str, Any]):
        """Pretty print video information"""
        print("\n" + "="*60)
        print("📹 VIDEO INFORMATION")
        print("="*60)
        
        print(f"\n📌 Title: {video_data.get('title', 'N/A')}")
        print(f"👤 Uploader: {video_data.get('uploader', 'N/A')}")
        print(f"📅 Upload Date: {video_data.get('upload_date', 'N/A')}")
        print(f"⏱️  Duration: {video_data.get('duration', 'N/A')} seconds")
        print(f"👁️  Views: {video_data.get('view_count', 'N/A')}")
        print(f"📐 Resolution: {video_data.get('resolution', 'N/A')}")
        
        # Formats
        formats = video_data.get('formats', [])
        if formats:
            print(f"\n📦 Available Formats: {len(formats)}")
            
            # Video formats
            video_formats = [f for f in formats if f.get('vcodec') != 'none' and f.get('height')]
            if video_formats:
                print(f"  🎬 Video: {len(video_formats)} formats")
                resolutions = sorted(set(f.get('height') for f in video_formats if f.get('height')))
                print(f"     Resolutions: {', '.join(str(r) + 'p' for r in resolutions)}")
            
            # Audio formats
            audio_formats = [f for f in formats if f.get('acodec') != 'none' and f.get('vcodec') == 'none']
            if audio_formats:
                print(f"  🎵 Audio: {len(audio_formats)} formats")
        
        # Subtitles
        subtitles = video_data.get('subtitles', {})
        auto_captions = video_data.get('automatic_captions', {})
        
        if subtitles or auto_captions:
            print(f"\n📝 Subtitles Available:")
            
            if subtitles:
                print(f"  📚 Manual:")
                for lang, formats in subtitles.items():
                    print(f"     {lang}: {', '.join(f.get('ext', '?') for f in formats)}")
            
            if auto_captions:
                print(f"  🤖 Auto-Generated:")
                for lang, formats in auto_captions.items():
                    print(f"     {lang}: {', '.join(f.get('ext', '?') for f in formats)}")
        else:
            print(f"\n📝 No subtitles available")
    
    def run_full_test(self, url: str):
        """Run complete test suite"""
        print("\n" + "="*60)
        print("🧪 RUNNING API TESTS")
        print("="*60)
        
        # 1. Health check
        print("\n1️⃣  Checking API health...")
        health = self.health_check()
        if health.get('status') == 'ok':
            print("   ✅ API is healthy")
        else:
            print(f"   ❌ API health check failed: {health}")
            return
        
        # 2. Extract video
        print("\n2️⃣  Extracting video information...")
        print(f"   URL: {url}")
        video_data = self.extract_video(url)
        
        if 'error' in video_data:
            print(f"   ❌ Extraction failed: {video_data['error']}")
            return
        
        print("   ✅ Video information extracted")
        self.print_video_info(video_data)
        
        # 3. Generate download URLs
        print("\n3️⃣  Generating download URLs...")
        
        formats = video_data.get('formats', [])
        video_formats = [f for f in formats if f.get('vcodec') != 'none' and f.get('height')]
        audio_formats = [f for f in formats if f.get('acodec') != 'none' and f.get('vcodec') == 'none']
        
        if video_formats:
            video_fmt = video_formats[0]
            url_download = self.get_download_url(url, 'video', video_fmt.get('format_id'))
            print(f"   🎬 Video download URL: {url_download[:80]}...")
        
        if audio_formats:
            audio_fmt = audio_formats[0]
            url_download = self.get_download_url(url, 'audio', audio_fmt.get('format_id'))
            print(f"   🎵 Audio download URL: {url_download[:80]}...")
        
        subtitles = video_data.get('subtitles', {})
        if subtitles:
            lang = list(subtitles.keys())[0]
            url_download = self.get_download_url(url, 'subtitle', lang=lang, subtitle_format='srt')
            print(f"   📝 Subtitle download URL: {url_download[:80]}...")
        
        print("\n" + "="*60)
        print("✅ All tests completed successfully!")
        print("="*60 + "\n")


def main():
    """Run tests"""
    tester = APITester()
    
    for test_url in TEST_URLS:
        tester.run_full_test(test_url)


if __name__ == "__main__":
    print("""
    ╔═════════════════════════════════════════╗
    ║  Video Downloader API Test Suite        ║
    ║                                         ║
    ║  Make sure your Flask server is running ║
    ║  at http://localhost:5000               ║
    ╚═════════════════════════════════════════╝
    """)
    
    main()
