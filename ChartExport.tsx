import { Download, Loader2 } from 'lucide-react';
import { useRef } from 'react';
import useExport from '../hooks/useExport';

interface ChartExportProps {
  /** Ref to the DOM element to capture */
  targetRef: React.RefObject<HTMLElement>;
  filename?: string;
}

export default function ChartExport({ targetRef, filename }: ChartExportProps) {
  const { isExporting, exportAsImage } = useExport();
  const btnRef = useRef<HTMLButtonElement>(null);

  const handleClick = () => {
    if (targetRef.current) {
      exportAsImage(targetRef.current, filename);
    }
  };

  return (
    <button
      ref={btnRef}
      type="button"
      onClick={handleClick}
      disabled={isExporting}
      title="Export as image"
      className="p-1.5 rounded-md text-gray-500 hover:text-gray-300 hover:bg-white/10 transition-all opacity-0 group-hover:opacity-100 disabled:opacity-50"
    >
      {isExporting ? (
        <Loader2 className="w-3.5 h-3.5 animate-spin" />
      ) : (
        <Download className="w-3.5 h-3.5" />
      )}
    </button>
  );
}
