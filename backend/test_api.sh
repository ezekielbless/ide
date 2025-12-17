#!/bin/bash

# Video Downloader API - cURL Command Examples
# Use these to test your API endpoints

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
API_URL="http://localhost:5000"
VIDEO_URL="https://www.youtube.com/watch?v=9bZkp7q19f0"

echo -e "${BLUE}🎬 Video Downloader API - cURL Examples${NC}\n"

# 1. Health Check
echo -e "${GREEN}1. Health Check${NC}"
echo "Command:"
echo "curl $API_URL/health"
echo ""
curl -s "$API_URL/health" | python3 -m json.tool
echo -e "\n---\n"

# 2. Extract Video Information
echo -e "${GREEN}2. Extract Video Information${NC}"
echo "Command:"
echo "curl -X POST $API_URL/extract \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"url\": \"$VIDEO_URL\"}'"
echo ""
curl -s -X POST "$API_URL/extract" \
  -H 'Content-Type: application/json' \
  -d "{\"url\": \"$VIDEO_URL\"}" | python3 -m json.tool | head -100
echo -e "\n[... output truncated ...]\n---\n"

# 3. Download Video (Example with format_id 22)
echo -e "${GREEN}3. Download Video (Example URL)${NC}"
echo "Command:"
echo "curl \"$API_URL/download?type=video&format_id=22&url=$(echo $VIDEO_URL | sed 's/:/%3A/g; s#/#%2F#g; s/?/%3F/g; s/=/%3D/g')\" -o video.mp4"
echo ""
echo -e "${RED}Note: Replace format_id with actual ID from extraction${NC}\n---\n"

# 4. Download Audio (Example with format_id 251)
echo -e "${GREEN}4. Download Audio (Example URL)${NC}"
echo "Command:"
echo "curl \"$API_URL/download?type=audio&format_id=251&url=$(echo $VIDEO_URL | sed 's/:/%3A/g; s#/#%2F#g; s/?/%3F/g; s/=/%3D/g')\" -o audio.webm"
echo ""
echo -e "${RED}Note: Replace format_id with actual ID from extraction${NC}\n---\n"

# 5. Download Subtitle
echo -e "${GREEN}5. Download Subtitle (Example URL)${NC}"
echo "Command:"
echo "curl \"$API_URL/download?type=subtitle&lang=en&format=srt&url=$(echo $VIDEO_URL | sed 's/:/%3A/g; s#/#%2F#g; s/?/%3F/g; s/=/%3D/g')\" -o subtitle.srt"
echo ""
echo -e "${RED}Note: Replace lang with actual language code from extraction${NC}\n---\n"

# PowerShell equivalents
echo -e "${BLUE}🔧 PowerShell Equivalents${NC}\n"

echo -e "${GREEN}Health Check (PowerShell):${NC}"
echo "Invoke-RestMethod -Uri '$API_URL/health' | ConvertTo-Json"
echo ""

echo -e "${GREEN}Extract Video (PowerShell):${NC}"
echo "\$body = @{url = '$VIDEO_URL'} | ConvertTo-Json"
echo "Invoke-RestMethod -Uri '$API_URL/extract' -Method POST -Body \$body -ContentType 'application/json' | ConvertTo-Json"
echo ""

echo -e "${GREEN}Download Video (PowerShell):${NC}"
echo "\$url = '$API_URL/download?type=video&format_id=22&url=' + [System.Uri]::EscapeDataString('$VIDEO_URL')"
echo "Invoke-WebRequest -Uri \$url -OutFile 'video.mp4'"
echo ""

echo -e "\n---\n"
echo -e "${BLUE}💡 Tips:${NC}"
echo "1. Replace VIDEO_URL with your actual video URL"
echo "2. Use actual format_id and lang values from extraction response"
echo "3. Use python3 -m json.tool to pretty-print JSON responses"
echo "4. Use -v flag to see request/response headers: curl -v ..."
echo "5. Use -H 'Accept: application/json' for consistent JSON responses"
echo ""

echo -e "${BLUE}📝 Common format_id Values:${NC}"
echo "  22   : Video MP4 720p"
echo "  251  : Audio WebM (128 kbps)"
echo "  140  : Audio AAC (128 kbps)"
echo "  313  : Video WebM 4K"
echo "  18   : Video MP4 360p"
echo ""

echo -e "${BLUE}📝 Common language codes:${NC}"
echo "  en   : English"
echo "  es   : Spanish"
echo "  fr   : French"
echo "  de   : German"
echo "  ja   : Japanese"
echo "  zh   : Chinese"
echo "  pt   : Portuguese"
echo ""

echo -e "${GREEN}✅ Test successful if you see JSON responses above!${NC}\n"
