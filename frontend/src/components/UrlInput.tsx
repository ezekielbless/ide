import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Link2, X, Loader2 } from 'lucide-react';
import { motion } from 'framer-motion';

type Props = { onExtract: (url: string) => void; isLoading: boolean };

export default function UrlInput({ onExtract, isLoading }: Props) {
  const [url, setUrl] = useState('');
  const [error, setError] = useState('');

  // Auto-detect clipboard on mount
  useEffect(() => {
    const checkClipboard = async () => {
      try {
        const text = await navigator.clipboard.readText();
        // Check if it's a valid URL from any supported platform
        if (text && (text.startsWith('http://') || text.startsWith('https://'))) {
          setUrl(text);
        }
      } catch (err) {
        // Clipboard permission not granted
      }
    };
    checkClipboard();
  }, []);

  const validateUrl = (urlString: string) => {
    try {
      new URL(urlString);
      return true;
    } catch {
      return false;
    }
  };

  const handleExtract = () => {
    setError('');

    if (!url.trim()) {
      setError('Please enter a video URL');
      return;
    }

    if (!validateUrl(url)) {
      setError('Please enter a valid URL');
      return;
    }

    onExtract(url);
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      handleExtract();
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="w-full max-w-4xl mx-auto"
    >
      <div className="relative">
        <div className="flex gap-3">
          <div className="relative flex-1">
            <Link2 className="absolute left-4 top-1/2 -translate-y-1/2 text-green-600 w-5 h-5" />
            <Input
              type="text"
              placeholder="Paste video URL from YouTube, Facebook, Instagram, TikTok, or any supported site..."
              value={url}
              onChange={(e) => {
                setUrl(e.target.value);
                setError('');
              }}
              onKeyPress={handleKeyPress}
              disabled={isLoading}
              className="pl-12 pr-12 h-12 text-base bg-white border-2 border-green-400 text-gray-800 placeholder:text-gray-400 focus:border-green-500 focus:ring-green-500/20"
            />
            {url && (
              <button
                onClick={() => {
                  setUrl('');
                  setError('');
                }}
                className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700"
              >
                <X className="w-5 h-5" />
              </button>
            )}
          </div>
          <Button
            onClick={handleExtract}
            disabled={isLoading || !url}
            className="h-12 px-8 bg-green-500 hover:bg-green-600 text-white font-semibold"
          >
            {isLoading ? (
              <>
                <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                Download
              </>
            ) : (
              'Download'
            )}
          </Button>
        </div>

        {error && (
          <motion.p
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-red-400 text-sm mt-2 ml-1"
          >
            {error}
          </motion.p>
        )}
      </div>

      {/* Supported platforms */}
      <div className="mt-2 text-center">
        <p className="text-gray-500 text-xs">
          Supports YouTube, Facebook, Instagram, TikTok, Twitter, Vimeo, and 1000+ platforms
        </p>
      </div>
    </motion.div>
  );
}
