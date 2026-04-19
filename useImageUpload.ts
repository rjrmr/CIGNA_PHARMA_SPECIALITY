import { useCallback, useState } from 'react';
import type { ImageAnalysisResult } from '../types';

export interface UseImageUploadReturn {
  isProcessing: boolean;
  extractedMedication: string | undefined;
  previewUrl: string | undefined;
  handleFileSelect: (file: File) => void;
  reset: () => void;
}

export default function useImageUpload(): UseImageUploadReturn {
  const [isProcessing, setIsProcessing] = useState(false);
  const [extractedMedication, setExtractedMedication] = useState<string | undefined>();
  const [previewUrl, setPreviewUrl] = useState<string | undefined>();

  const reset = useCallback(() => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setIsProcessing(false);
    setExtractedMedication(undefined);
    setPreviewUrl(undefined);
  }, [previewUrl]);

  const handleFileSelect = useCallback(
    (file: File) => {
      reset();
      const url = URL.createObjectURL(file);
      setPreviewUrl(url);
      setIsProcessing(true);

      const reader = new FileReader();
      reader.onload = async () => {
        const base64 = (reader.result as string).split(',')[1];
        try {
          const res = await fetch('/api/analyze-image', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image: base64, type: 'prescription' }),
          });
          const data: ImageAnalysisResult = await res.json();
          if (data.extracted_medications?.length > 0) {
            setExtractedMedication(data.extracted_medications[0]);
          }
        } catch {
          // Silently fail — demo fallback
        } finally {
          setIsProcessing(false);
        }
      };
      reader.readAsDataURL(file);
    },
    [reset],
  );

  return { isProcessing, extractedMedication, previewUrl, handleFileSelect, reset };
}
