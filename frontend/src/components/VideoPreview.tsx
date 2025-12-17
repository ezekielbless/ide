 
import { Card } from '@/components/ui/card';
import { Clock } from 'lucide-react';
import { motion } from 'framer-motion';

type Props = { videoData: { title: string; thumbnail?: string; duration?: number } };

export default function VideoPreview({ videoData }: Props) {
  const formatDuration = (seconds: number) => {
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hrs > 0) {
      return `${hrs}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  

  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
      <Card className="bg-white border-gray-200 overflow-hidden">
        <div className="grid md:grid-cols-[240px,1fr] gap-4 p-4">
          <div className="relative">
            <img src={videoData.thumbnail} alt={videoData.title} className="w-full aspect-video object-cover" />
            {videoData.duration && (
              <div className="absolute bottom-2 right-2 bg-black/80 text-white text-xs px-2 py-1 rounded">
                {formatDuration(videoData.duration)}
              </div>
            )}
          </div>
          <div className="flex items-center justify-between">
            <div className="pr-4">
              <h2 className="text-lg font-semibold text-gray-800 line-clamp-2">{videoData.title}</h2>
              {videoData.duration && (
                <div className="flex items-center gap-2 text-gray-600 mt-1 text-sm">
                  <Clock className="w-4 h-4 text-gray-500" />
                  <span>{formatDuration(videoData.duration)}</span>
                </div>
              )}
            </div>
          </div>
        </div>
      </Card>
    </motion.div>
  );
}
