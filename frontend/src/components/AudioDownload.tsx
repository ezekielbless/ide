 
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Music, Download, Headphones } from 'lucide-react';
import { motion } from 'framer-motion';

type AudioFormat = { format_id?: string | number; ext?: string; abr?: number; filesize?: number; acodec?: string; asr?: number };
type Props = { audioFormats: AudioFormat[]; onDownload: (type: string, data: any) => void };

export default function AudioDownload({ audioFormats, onDownload }: Props) {
  // Group audio by quality/bitrate
  const sortedAudio = [...audioFormats].sort((a, b) => (a.abr || 0) - (b.abr || 0)).reverse();

  const getAudioQuality = (abr?: number) => {
    const v = abr ?? 0;
    if (v >= 256) return { label: 'High', color: 'text-green-400' };
    if (v >= 128) return { label: 'Medium', color: 'text-yellow-400' };
    return { label: 'Standard', color: 'text-orange-400' };
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.3 }}
    >
      <Card className="bg-gray-800/50 border-gray-700 p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-gradient-to-br from-green-600 to-teal-600 rounded-lg">
            <Music className="w-5 h-5 text-white" />
          </div>
          <h3 className="text-xl font-bold text-white">Audio Only</h3>
        </div>

        <div className="grid md:grid-cols-2 gap-4">
          {sortedAudio.map((format, index) => {
            const quality = getAudioQuality(format.abr);
            const fileSize = format.filesize 
              ? `${(format.filesize / (1024 * 1024)).toFixed(1)} MB`
              : 'Unknown';

            return (
              <motion.div
                key={format.format_id || index}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                <Card className="bg-gray-900/50 border-gray-700 p-5 hover:border-green-500 transition-all group">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-green-900/30 rounded-lg group-hover:bg-green-900/50 transition-colors">
                        <Headphones className="w-5 h-5 text-green-400" />
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <h4 className="text-lg font-bold text-white">
                            {format.ext?.toUpperCase() || 'AUDIO'}
                          </h4>
                          <Badge className={`${quality.color} bg-transparent border`}>
                            {quality.label}
                          </Badge>
                        </div>
                        <p className="text-sm text-gray-400 mt-1">
                          {format.abr ? `${format.abr} kbps` : 'Variable bitrate'}
                        </p>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-2 mb-4">
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">Format:</span>
                      <span className="text-gray-300 font-medium">{format.acodec || format.ext}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">Size:</span>
                      <span className="text-gray-300 font-medium">{fileSize}</span>
                    </div>
                    {format.asr && (
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-400">Sample Rate:</span>
                        <span className="text-gray-300 font-medium">{format.asr} Hz</span>
                      </div>
                    )}
                  </div>

                  <Button
                    onClick={() => onDownload('audio', format)}
                    className="w-full bg-gradient-to-r from-green-600 to-teal-600 hover:from-green-700 hover:to-teal-700 text-white"
                  >
                    <Download className="w-4 h-4 mr-2" />
                    Download Audio
                  </Button>
                </Card>
              </motion.div>
            );
          })}
        </div>

        {audioFormats.length === 0 && (
          <div className="text-center py-8 text-gray-400">
            No audio formats available
          </div>
        )}
      </Card>
    </motion.div>
  );
}
