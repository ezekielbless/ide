"""
Test script for Cobalt API integration
Tests the new CobaltService with the problematic YouTube video
"""
import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(__file__))

from cobalt_service import CobaltService
import logging

logging.basicConfig(level=logging.INFO)

# Test URL from the error log
TEST_URL = "https://youtube.com/watch?v=tIaME5tIZxs"

def test_extract_info():
    """Test video info extraction"""
    print("\n" + "="*60)
    print("Testing Cobalt API - Video Info Extraction")
    print("="*60)
    
    try:
        video_data = CobaltService.extract_video_info(TEST_URL)
        
        print(f"\n✓ Successfully extracted video info!")
        print(f"  Title: {video_data.get('title', 'N/A')}")
        print(f"  Thumbnail: {video_data.get('thumbnail', 'N/A')[:50]}...")
        print(f"  Formats available: {len(video_data.get('formats', []))}")
        
        print("\n  Available quality options:")
        for fmt in video_data.get('formats', []):
            print(f"    - {fmt['format_id']}: {fmt['format']} ({fmt['resolution']})")
        
        return True
    except Exception as e:
        print(f"\n✗ Failed to extract video info: {str(e)}")
        return False

def test_download():
    """Test video download"""
    print("\n" + "="*60)
    print("Testing Cobalt API - Video Download (720p)")
    print("="*60)
    
    try:
        video_bytes, filename = CobaltService.download_video(TEST_URL, '720')
        
        print(f"\n✓ Successfully downloaded video!")
        print(f"  Filename: {filename}")
        print(f"  Size: {len(video_bytes) / 1024 / 1024:.2f} MB")
        
        return True
    except Exception as e:
        print(f"\n✗ Failed to download video: {str(e)}")
        return False

def test_api_availability():
    """Test if Cobalt API is available"""
    print("\n" + "="*60)
    print("Testing Cobalt API - Availability Check")
    print("="*60)
    
    is_available = CobaltService.is_available()
    
    if is_available:
        print("\n✓ Cobalt API is available and reachable")
    else:
        print("\n✗ Cobalt API is not available")
    
    return is_available

if __name__ == "__main__":
    print("\n" + "="*60)
    print("COBALT API INTEGRATION TEST")
    print("="*60)
    print(f"Test URL: {TEST_URL}")
    
    # Run tests
    results = []
    
    results.append(("API Availability", test_api_availability()))
    results.append(("Video Info Extraction", test_extract_info()))
    results.append(("Video Download", test_download()))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 All tests passed! Cobalt API integration is working.")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
    
    sys.exit(0 if all_passed else 1)
