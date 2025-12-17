# 🎥 Universal Video Downloader

A full-stack video downloader application that supports downloading videos, audio, and subtitles from 1000+ platforms including YouTube, Vimeo, and more.

## 📋 Features

### Core Features
- ✅ **Video Download**: Download in multiple resolutions (360p, 720p, 1080p, 4K, etc.)
- ✅ **Audio Extraction**: Download audio as MP3, M4A, or other formats
- ✅ **Subtitle Download**: Extract subtitles in SRT or VTT format
- ✅ **Multi-Language Support**: Download subtitles in multiple languages
- ✅ **Auto-Generated Captions**: Support for YouTube auto-generated captions
- ✅ **Format Detection**: Automatically detects available formats and subtitles
- ✅ **No Database**: Stateless operation, no user data storage

### Supported Platforms
- YouTube
- Vimeo
- DailyMotion
- And 1000+ other platforms supported by yt-dlp

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                     │
│  - UrlInput Component                                   │
│  - VideoPreview Component                               │
│  - QualitySelector Component                            │
│  - AudioDownload Component                              │
│  - SubtitleDownload Component                           │
└─────────────────────────────────────────────────────────┘
                          ↕
                      HTTP/CORS
                          ↕
┌─────────────────────────────────────────────────────────┐
│                   Backend (Flask)                       │
│  - /extract: Extract video metadata                     │
│  - /download: Stream file downloads                     │
│  - Video/Audio/Subtitle Handlers                        │
│  - yt-dlp Integration                                   │
└─────────────────────────────────────────────────────────┘
                          ↕
                    yt-dlp Library
                          ↕
┌─────────────────────────────────────────────────────────┐
│                  Video Platforms                        │
│  (YouTube, Vimeo, etc.)                                 │
└─────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
ide/
├── frontend/
│   ├── pages/
│   │   └── home.tsx          # Main page
│   └── [other config files]
│
├── components/
│   ├── UrlInput.tsx          # URL input component
│   ├── VideoPreview.tsx       # Video metadata display
│   ├── QualitySelector.tsx    # Video quality selector
│   ├── AudioDownload.tsx      # Audio format selector
│   └── SutitleDownload.tsx    # Subtitle selector
│
└── backend/
    ├── app.py                # Flask application
    ├── requirements.txt       # Python dependencies
    └── README.md             # This file
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.8+**
- **Node.js 16+** (for frontend)
- **FFmpeg** (optional, for subtitle conversion)

### Backend Setup

#### 1. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

#### 2. Run the Flask Server

```bash
python app.py
```

The backend will start on `http://localhost:5000`

**Output:**
```
 * Running on http://0.0.0.0:5000
 * Press CTRL+C to quit
```

#### 3. Test the Backend

```bash
# Health check
curl http://localhost:5000/health

# Response
{"status": "ok", "message": "Video Downloader API is running"}
```

### Frontend Setup

#### 1. Install Node Dependencies

```bash
npm install
```

#### 2. Configure Backend URL

In `frontend/pages/home.tsx`, update the `API_BASE` variable:

```typescript
const API_BASE = 'http://localhost:5000'; // Your Flask backend URL
```

#### 3. Run Frontend Development Server

```bash
npm run dev
```

The frontend will start on `http://localhost:3000` (or similar)

---

## 📡 API Documentation

### Base URL
```
http://localhost:5000
```

### 1. Extract Video Information
**Endpoint:** `POST /extract`

**Request:**
```json
{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

**Response:**
```json
{
  "title": "Video Title",
  "description": "Video description...",
  "thumbnail": "https://...",
  "uploader": "Channel Name",
  "upload_date": "20231215",
  "view_count": 1000000,
  "duration": 212,
  "webpage_url": "https://www.youtube.com/watch?v=...",
  "ext": "mp4",
  "filesize": 0,
  "resolution": "1920x1080",
  "formats": [
    {
      "format_id": "22",
      "ext": "mp4",
      "height": 720,
      "width": 1280,
      "vcodec": "h264",
      "acodec": "aac",
      "filesize": 52428800,
      "fps": 30
    }
  ],
  "subtitles": {
    "en": [
      {
        "ext": "vtt",
        "url": "https://..."
      },
      {
        "ext": "srt",
        "url": "https://..."
      }
    ],
    "fr": [...]
  },
  "automatic_captions": {
    "en": [...]
  }
}
```

### 2. Download Video
**Endpoint:** `GET /download`

**Query Parameters:**
- `type`: `"video"`
- `url`: Video URL (URL encoded)
- `format_id`: Format ID from `/extract` response

**Example:**
```
GET /download?type=video&format_id=22&url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3D...
```

**Response:** Binary video file (streamed)

### 3. Download Audio
**Endpoint:** `GET /download`

**Query Parameters:**
- `type`: `"audio"`
- `url`: Video URL (URL encoded)
- `format_id`: Format ID from `/extract` response

**Example:**
```
GET /download?type=audio&format_id=251&url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3D...
```

**Response:** Binary audio file (streamed)

### 4. Download Subtitle
**Endpoint:** `GET /download`

**Query Parameters:**
- `type`: `"subtitle"`
- `url`: Video URL (URL encoded)
- `lang`: Language code (e.g., `"en"`, `"fr"`)
- `format`: Subtitle format (`"srt"` or `"vtt"`)

**Example:**
```
GET /download?type=subtitle&lang=en&format=srt&url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3D...
```

**Response:** Subtitle file (.srt or .vtt)

### 5. Health Check
**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "ok",
  "message": "Video Downloader API is running"
}
```

---

## 🎨 Frontend Components

### UrlInput Component
Handles user URL input with:
- Clipboard auto-detection
- URL validation
- Loading states

### VideoPreview Component
Displays:
- Video thumbnail
- Title and description
- Uploader name
- View count
- Upload date
- Duration
- Resolution

### QualitySelector Component
Shows available video qualities with:
- Grouping by resolution (4K, 1440p, 1080p, etc.)
- File size estimation
- FPS information
- Download buttons

### AudioDownload Component
Lists audio formats with:
- Bitrate quality indicators
- Format information
- File sizes
- Download buttons

### SubtitleDownload Component
Displays subtitles with:
- Language name and code
- Auto-generated vs. manual badge
- Format selector (SRT/VTT)
- Download buttons

---

## 🔧 Backend Implementation Details

### VideoDownloaderService Class

#### Key Methods:

**`extract_video_info(url)`**
- Extracts complete video metadata using yt-dlp
- Returns structured format information
- Includes subtitle detection

**`download_video(url, format_id)`**
- Downloads video with specified format
- Streams to temporary directory
- Returns file path

**`download_audio(url, format_id)`**
- Extracts audio track
- Supports various audio codecs
- Returns file path

**`download_subtitle(url, lang, sub_format)`**
- Downloads subtitle file
- Supports SRT and VTT formats
- Auto-converts VTT to SRT if needed
- Returns subtitle content and filename

**`_convert_vtt_to_srt(vtt_content)`**
- Converts VTT subtitle format to SRT
- Handles timestamp conversion
- Removes VTT-specific tags

---

## ⚙️ Configuration

### Backend Configuration

Edit `backend/app.py`:

```python
# Change port (default: 5000)
app.run(host='0.0.0.0', port=5000, debug=True)

# Change temporary directory for downloads
TEMP_DIR = tempfile.gettempdir()
```

### Frontend Configuration

Edit `frontend/pages/home.tsx`:

```typescript
// Change API endpoint
const API_BASE = 'http://localhost:5000';
```

---

## 🛡️ Security Considerations

### Input Validation
- URLs are validated before processing
- Format IDs are validated against extracted formats
- Language codes are sanitized

### No Data Storage
- No user data is persisted
- No cookies or sessions
- Temporary files are cleaned up

### CORS Protection
- Flask-CORS enabled with safe defaults
- Only allows requests from configured origins

---

## 🐛 Troubleshooting

### Issue: "Failed to extract video information"
**Solution:**
- Check if the URL is valid
- Ensure the video platform is supported by yt-dlp
- Update yt-dlp: `pip install --upgrade yt-dlp`

### Issue: "CORS error in frontend"
**Solution:**
- Ensure backend is running
- Check if `API_BASE` in frontend matches backend URL
- Clear browser cache

### Issue: "Subtitle not found"
**Solution:**
- Not all videos have subtitles
- Some platforms only provide auto-generated subtitles
- Check if the selected language is available

### Issue: "Connection refused (backend)"
**Solution:**
- Ensure Flask server is running: `python app.py`
- Check if port 5000 is available
- Try different port: Modify `app.run(port=5001)`

---

## 📦 Dependencies

### Backend
- **Flask**: Web framework
- **Flask-CORS**: CORS support
- **yt-dlp**: Video downloading
- **Werkzeug**: WSGI utilities

### Frontend
- **React**: UI framework
- **Tailwind CSS**: Styling
- **Framer Motion**: Animations
- **Lucide React**: Icons

---

## 🚦 Development Tips

### Enable Debug Mode
```python
app.run(debug=True)
```

### Monitor API Requests
```bash
# Terminal 1: Run backend with logs
python app.py

# Terminal 2: View detailed logs
tail -f /tmp/downloader.log
```

### Test API with cURL
```bash
# Extract info
curl -X POST http://localhost:5000/extract \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=..."}'

# Download subtitle
curl "http://localhost:5000/download?type=subtitle&lang=en&format=srt&url=..." \
  -o subtitle.srt
```

---

## 📝 Future Enhancements

- [ ] Batch downloads
- [ ] Download history (optional database)
- [ ] User accounts and playlists
- [ ] Advanced filtering options
- [ ] Subtitle editor
- [ ] Queue management
- [ ] Scheduled downloads

---

## 📄 License

This project is provided as-is for educational purposes.

---

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Check yt-dlp documentation for platform-specific issues

---

**Happy downloading! 🎬**
