 
import { useMemo, useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from '@/components/ui/select';
import { motion } from 'framer-motion';

type Format = { format_id?: string | number; ext?: string; height?: number; tbr?: number };
type Props = { formats: Format[]; onDownload: (type: string, data: any) => void };

export default function QualitySelector({ formats, onDownload }: Props) {
  const options = useMemo(() => {
    return formats
      .filter(f => (f.height || 0) > 0)
      .sort((a, b) => (b.height || 0) - (a.height || 0))
      .map(f => ({
        id: String(f.format_id || ''),
        label: `${String(f.ext || '').toUpperCase()} ${f.height}p`,
        fmt: f
      }));
  }, [formats]);

  const [selected, setSelected] = useState(options[0]?.id || '');
  const selectedFmt = useMemo(() => options.find(o => o.id === selected)?.fmt || options[0]?.fmt, [options, selected]);
  const [open, setOpen] = useState(false);

  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
      <Card className="bg-white border-gray-200 p-4">
        <div className="flex items-center gap-3">
          <Button onClick={() => onDownload('video', selectedFmt)} className="bg-green-500 hover:bg-green-600 text-white px-6">
            Download
          </Button>
          <div className="w-40 relative">
            <Select className="relative" value={selected}>
              <SelectTrigger className="border-2 border-green-500 bg-white text-gray-800" onClick={() => setOpen(v => !v)}>
                <SelectValue>{options.find(o => o.id === selected)?.label || 'Select'}</SelectValue>
              </SelectTrigger>
              {open && (
                <SelectContent className="mt-2">
                  {options.map((o) => (
                    <SelectItem key={o.id} value={o.id} onClick={() => { setSelected(o.id); setOpen(false); }}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              )}
            </Select>
          </div>
        </div>
      </Card>
    </motion.div>
  );
}
