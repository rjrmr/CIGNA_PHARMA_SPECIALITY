import { useCallback, useState } from 'react';
import html2canvas from 'html2canvas';

export interface UseExportReturn {
  isExporting: boolean;
  exportAsImage: (element: HTMLElement, filename?: string) => Promise<void>;
}

export default function useExport(): UseExportReturn {
  const [isExporting, setIsExporting] = useState(false);

  const exportAsImage = useCallback(async (element: HTMLElement, filename = 'chart-export.png') => {
    setIsExporting(true);
    try {
      const canvas = await html2canvas(element, {
        backgroundColor: '#0f172a',
        scale: 2,
      });
      const url = canvas.toDataURL('image/png');
      const link = document.createElement('a');
      link.download = filename;
      link.href = url;
      link.click();
    } finally {
      setIsExporting(false);
    }
  }, []);

  return { isExporting, exportAsImage };
}
