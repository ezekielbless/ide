import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertCircle, CheckCircle } from 'lucide-react';

import UrlInput from '../components/UrlInput';
import VideoDownloadCard from '../components/VideoDownloadCard';
import DownloadProgress from '../components/DownloadProgress';


interface VideoData {
  title: string;
  description?: string;
  thumbnail?: string;
  uploader?: string;
  view_count?: number;
  upload_date?: string;
  duration?: number;
  webpage_url?: string;
  formats?: any[];
  subtitles?: Record<string, any[]>;
  automatic_captions?: Record<string, any[]>;
  [key: string]: any;
}

interface DownloadData {
  format_id?: string;
  lang?: string;
  format?: string;
  [key: string]: any;
}

export default function Home() {
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [videoData, setVideoData] = useState<VideoData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [downloadSessionId, setDownloadSessionId] = useState<string | null>(null);
  const [isDownloading, setIsDownloading] = useState<boolean>(false);

  // API endpoint - user will configure this to their Flask backend
  const API_BASE = 'http://localhost:5000'; // Change this to your backend URL

  const handleExtract = async (url: string): Promise<void> => {
    setIsLoading(true);
    setError(null);
    setSuccess(null);
    setVideoData(null);

    try {
      const response = await fetch(`${API_BASE}/extract`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ url })
      });

      if (!response.ok) {
        throw new Error('Failed to extract video information');
      }

      const data: VideoData = await response.json();

      if (data.error) {
        throw new Error(data.error);
      }

      console.log('Video data received:', data);
      console.log('Formats:', data.formats);

      setVideoData(data);
      setSuccess('Video information extracted successfully!');

      // Clear success message after 3 seconds
      setTimeout(() => setSuccess(null), 3000);
    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : 'An error occurred while extracting video information';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownload = async (type: string, data: DownloadData): Promise<void> => {
    setError(null);
    setSuccess(null);

    try {
      if (!videoData?.webpage_url) {
        setError('Video URL not available');
        return;
      }

      if (type === 'video') {
        if (!data.format_id) {
          setError('Format ID is required');
          return;
        }
      } else if (type === 'audio') {
        if (!data.format_id) {
          setError('Format ID is required');
          return;
        }
      } else if (type === 'subtitle') {
        if (!data.lang || !data.format) {
          setError('Language and format are required');
          return;
        }
        // Subtitles use old endpoint (no progress tracking needed for small files)
        const downloadUrl = `${API_BASE}/download?type=subtitle&lang=${data.lang}&format=${data.format}&url=${encodeURIComponent(videoData.webpage_url)}`;
        const link = document.createElement('a');
        link.href = downloadUrl;
        link.style.display = 'none';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        setSuccess('Subtitle download started!');
        setTimeout(() => setSuccess(null), 3000);
        return;
      }

      // Use new download/start endpoint for video and audio
      setIsDownloading(true);

      const response = await fetch(`${API_BASE}/download/start`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          type,
          url: videoData.webpage_url,
          format_id: data.format_id
        })
      });

      if (!response.ok) {
        throw new Error('Failed to start download');
      }

      const result = await response.json();

      if (result.error) {
        throw new Error(result.error);
      }

      // Set session ID to show progress
      setDownloadSessionId(result.session_id);

    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to initiate download';
      setError(errorMessage);
      setIsDownloading(false);
    }
  };

  const handleDownloadComplete = () => {
    // Download the completed file
    const downloadUrl = `${API_BASE}/download/file/${downloadSessionId}`;
    const link = document.createElement('a');
    link.href = downloadUrl;
    link.style.display = 'none';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    setSuccess('Download completed successfully!');
    setIsDownloading(false);
    setDownloadSessionId(null);

    setTimeout(() => setSuccess(null), 3000);
  };

  const handleDownloadError = (errorMsg: string) => {
    setError(errorMsg);
    setIsDownloading(false);
    setDownloadSessionId(null);
  };

  // Parse formats from videoData
  const getFormats = () => {
    if (!videoData?.formats || !Array.isArray(videoData.formats)) {
      console.log('No formats available');
      return { video: [], audio: [] };
    }

    // Log all formats for debugging
    console.log('All formats from backend:', videoData.formats);

    // Video formats: must have vcodec (not 'none')
    const videoFormats = videoData.formats.filter((f: any) => {
      const vcodec = String(f.vcodec || '');
      const hasVideo = vcodec && vcodec !== 'none' && vcodec.length > 0;
      console.log(`Format ${f.format_id}: vcodec="${vcodec}" -> hasVideo=${hasVideo}`);
      return hasVideo;
    });

    // Audio formats: must have acodec and no video codec
    const audioFormats = videoData.formats.filter((f: any) => {
      const acodec = String(f.acodec || '');
      const vcodec = String(f.vcodec || '');
      const hasAudio = acodec && acodec !== 'none' && acodec.length > 0;
      const isAudioOnly = !vcodec || vcodec === 'none';
      return hasAudio && isAudioOnly;
    });

    console.log(`Video formats: ${videoFormats.length}`, videoFormats);
    console.log(`Audio formats: ${audioFormats.length}`, audioFormats);

    return { video: videoFormats, audio: audioFormats };
  };

  const formats = getFormats();

  return (
    <div className="min-h-screen bg-white">
      <div className="container mx-auto px-4 py-12">
        <motion.h1
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-2xl md:text-3xl font-bold text-gray-800 text-center mb-2"
        >
          Universal Video Downloader
        </motion.h1>
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.1 }}
          className="text-center text-gray-600 mb-6"
        >
          Download videos from YouTube, Facebook, Instagram, TikTok, and 1000+ sites
        </motion.p>
        <div className="max-w-3xl mx-auto">
          <UrlInput onExtract={handleExtract} isLoading={isLoading} />
          <div className="text-xs text-gray-500 mt-2">
            By using our service you accept our <a className="text-blue-600" href="#">Terms of Service</a> and <a className="text-blue-600" href="#">Privacy Policy</a>
          </div>
        </div>

        {/* Supported Platforms Showcase */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="container mx-auto px-4 py-8"
        >
          <h3 className="text-center text-sm font-semibold text-gray-700 mb-4">
            SUPPORTED PLATFORMS
          </h3>
          <div className="grid grid-cols-3 md:grid-cols-6 lg:grid-cols-9 gap-4 max-w-5xl mx-auto">
            {[
              { name: 'YouTube', icon: '🎬', color: '#FF0000' },
              { name: 'Facebook', icon: '📘', color: '#1877F2' },
              { name: 'Instagram', icon: '📷', color: '#E4405F' },
              { name: 'TikTok', icon: '🎵', color: '#000000' },
              { name: 'Twitter', icon: '🐦', color: '#1DA1F2' },
              { name: 'Vimeo', icon: '🎥', color: '#1AB7EA' },
              { name: 'Reddit', icon: '🤖', color: '#FF4500' },
              { name: 'Twitch', icon: '🎮', color: '#9146FF' },
              { name: '+1000 more', icon: '🌐', color: '#666666' },
            ].map((platform) => (
              <motion.div
                key={platform.name}
                whileHover={{ scale: 1.05, y: -2 }}
                className="flex flex-col items-center justify-center p-3 bg-white rounded-lg border border-gray-200 hover:border-gray-300 hover:shadow-md transition-all cursor-pointer"
              >
                <span className="text-2xl mb-1">{platform.icon}</span>
                <span className="text-xs font-medium text-gray-700 text-center">
                  {platform.name}
                </span>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Toast Notifications - Fixed position at top right */}
      <div className="fixed top-4 right-4 z-50 space-y-2">
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, x: 100, scale: 0.95 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              exit={{ opacity: 0, x: 100, scale: 0.95 }}
              transition={{ duration: 0.2 }}
              className="bg-white border-l-4 border-red-500 rounded-lg shadow-lg p-4 min-w-[320px] max-w-md"
            >
              <div className="flex items-start gap-3">
                <div className="flex-shrink-0">
                  <div className="w-8 h-8 bg-red-100 rounded-full flex items-center justify-center">
                    <AlertCircle className="w-5 h-5 text-red-600" />
                  </div>
                </div>
                <div className="flex-1">
                  <h4 className="text-sm font-semibold text-gray-900 mb-1">Error</h4>
                  <p className="text-sm text-gray-600">{error}</p>
                </div>
                <button
                  onClick={() => setError(null)}
                  className="flex-shrink-0 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            </motion.div>
          )}

          {success && (
            <motion.div
              initial={{ opacity: 0, x: 100, scale: 0.95 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              exit={{ opacity: 0, x: 100, scale: 0.95 }}
              transition={{ duration: 0.2 }}
              className="bg-white border-l-4 border-green-500 rounded-lg shadow-lg p-4 min-w-[320px] max-w-md"
            >
              <div className="flex items-start gap-3">
                <div className="flex-shrink-0">
                  <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
                    <CheckCircle className="w-5 h-5 text-green-600" />
                  </div>
                </div>
                <div className="flex-1">
                  <h4 className="text-sm font-semibold text-gray-900 mb-1">Success</h4>
                  <p className="text-sm text-gray-600">{success}</p>
                </div>
                <button
                  onClick={() => setSuccess(null)}
                  className="flex-shrink-0 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Results Section */}
      <AnimatePresence>
        {videoData && formats.video.length > 0 && (
          <div className="container mx-auto px-4 py-8">
            <VideoDownloadCard
              videoData={videoData}
              formats={formats.video}
              onDownload={handleDownload}
            />
          </div>
        )}
      </AnimatePresence>

      {/* Download Progress */}
      <AnimatePresence>
        {isDownloading && downloadSessionId && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="container mx-auto px-4 py-8"
          >
            <DownloadProgress
              sessionId={downloadSessionId}
              onComplete={handleDownloadComplete}
              onError={handleDownloadError}
            />
          </motion.div>
        )}
      </AnimatePresence>
      <footer className="container mx-auto px-4 py-8 mt-12 border-t border-gray-200">
        <div className="text-center text-gray-500 text-sm">
          <p>ZeekNation @ 2025</p>
        </div>
      </footer>
    </div>
  );
}
