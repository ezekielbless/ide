import { useMemo, useState, useRef, useEffect } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown } from 'lucide-react';

type VideoData = {
  title: string;
  thumbnail?: string;
  duration?: number;
};

type Format = {
  format_id?: string | number;
  ext?: string;
  height?: number;
  tbr?: number;
  vcodec?: string;
  acodec?: string;
};

type Props = {
  videoData: VideoData;
  formats: Format[];
  onDownload: (type: string, data: any) => void;
};

export default function VideoDownloadCard({ videoData, formats, onDownload }: Props) {
  const [isOpen, setIsOpen] = useState(false);
  const [thumbnailError, setThumbnailError] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Format duration helper
  const formatDuration = (seconds: number) => {
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hrs > 0) {
      return `${hrs}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  // Process formats into dropdown options
  const options = useMemo(() => {
    // Filter formats with valid height
    const validFormats = formats.filter(f => (f.height || 0) > 0);

    // Group by resolution (height) and keep the best quality for each
    const uniqueResolutions = new Map<number, Format>();

    validFormats.forEach(f => {
      const height = f.height!;
      const existing = uniqueResolutions.get(height);

      // If no format exists for this resolution, or this one has better bitrate, use it
      if (!existing || (f.tbr || 0) > (existing.tbr || 0)) {
        uniqueResolutions.set(height, f);
      }
    });

    // Convert to array and sort by resolution (highest first)
    return Array.from(uniqueResolutions.values())
      .sort((a, b) => (b.height || 0) - (a.height || 0))
      .map(f => ({
        id: String(f.format_id || ''),
        label: `${String(f.ext || 'MP4').toUpperCase()} ${f.height}`,
        fmt: f
      }));
  }, [formats]);

  const [selectedIndex, setSelectedIndex] = useState(0);
  const selectedOption = options[selectedIndex];

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isOpen]);

  const handleDownload = () => {
    if (selectedOption?.fmt) {
      console.log('Downloading with format:', selectedOption.fmt);
      onDownload('video', { format_id: selectedOption.fmt.format_id });
    }
  };

  const handleSelectOption = (index: number) => {
    setSelectedIndex(index);
    setIsOpen(false);
  };

  const handleImageError = () => {
    setThumbnailError(true);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <Card className="bg-white border border-gray-200 overflow-visible">
        <div className="grid grid-cols-1 md:grid-cols-[280px,1fr,auto] gap-4 p-4 items-center">
          {/* Thumbnail Section */}
          <div className="relative">
            {!thumbnailError ? (
              <img
                src={videoData.thumbnail}
                alt={videoData.title}
                className="w-full aspect-video object-cover rounded"
                onError={handleImageError}
              />
            ) : (
              <div className="w-full aspect-video bg-gradient-to-br from-gray-100 to-gray-200 rounded flex items-center justify-center">
                <div className="text-center px-4">
                  <svg
                    className="w-16 h-16 mx-auto mb-2 text-gray-400"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={1.5}
                      d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"
                    />
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={1.5}
                      d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                    />
                  </svg>
                  <p className="text-xs text-gray-500 font-medium line-clamp-2">{videoData.title}</p>
                </div>
              </div>
            )}
            {videoData.duration && (
              <div className="absolute bottom-2 right-2 bg-black/80 text-white text-xs px-2 py-1 rounded">
                {formatDuration(videoData.duration)}
              </div>
            )}
          </div>

          {/* Video Info Section */}
          <div className="flex flex-col justify-center">
            <h2 className="text-base md:text-lg font-medium text-gray-800 line-clamp-2">
              {videoData.title}
            </h2>
            {videoData.duration && (
              <p className="text-sm text-gray-600 mt-1">
                {formatDuration(videoData.duration)}
              </p>
            )}
          </div>

          {/* Download Controls Section */}
          <div className="flex items-center gap-3">
            <Button
              onClick={handleDownload}
              className="bg-green-500 hover:bg-green-600 text-white px-6 h-10 font-medium"
            >
              Download
            </Button>

            {/* Custom Dropdown */}
            <div className="relative w-32" ref={dropdownRef}>
              <button
                onClick={() => setIsOpen(!isOpen)}
                className="flex h-10 w-full items-center justify-between rounded-md border-2 border-green-500 bg-white px-3 py-2 text-sm text-gray-800 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 transition-all"
              >
                <span className="truncate">{selectedOption?.label || 'Select'}</span>
                <ChevronDown className={`h-4 w-4 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} />
              </button>

              <AnimatePresence>
                {isOpen && (
                  <>
                    {/* Mobile backdrop */}
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                      className="fixed inset-0 z-[90] bg-black/20 md:hidden"
                      onClick={() => setIsOpen(false)}
                    />

                    {/* Dropdown menu */}
                    <motion.div
                      initial={{ opacity: 0, y: -10, scale: 0.95 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      exit={{ opacity: 0, y: -10, scale: 0.95 }}
                      transition={{ duration: 0.2, ease: "easeOut" }}
                      className="absolute top-full left-0 z-[100] mt-1 w-44 md:w-full md:min-w-[140px] rounded-lg border border-gray-300 bg-white shadow-2xl"
                    >
                      <div className="max-h-[280px] overflow-y-auto overflow-x-hidden py-1">
                        {options.map((option, index) => (
                          <button
                            key={option.id}
                            onClick={() => handleSelectOption(index)}
                            className={`w-full px-3 py-2.5 text-left text-sm hover:bg-green-50 transition-colors ${index === selectedIndex ? 'bg-green-100 text-green-900 font-medium' : 'text-gray-800'
                              }`}
                          >
                            {option.label}
                          </button>
                        ))}
                      </div>
                    </motion.div>
                  </>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </Card>
    </motion.div>
  );
}
