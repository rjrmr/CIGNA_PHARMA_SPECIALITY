import { Camera, X, Loader2 } from 'lucide-react';
import { useRef } from 'react';
import useImageUpload from '../hooks/useImageUpload';

interface ImageUploadProps {
  onMedicationExtracted: (medication: string) => void;
  disabled?: boolean;
}

export default function ImageUpload({ onMedicationExtracted, disabled }: ImageUploadProps) {
  const fileRef = useRef<HTMLInputElement>(null);
  const { isProcessing, extractedMedication, previewUrl, handleFileSelect, reset } = useImageUpload();

  const onChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFileSelect(file);
    // Reset input so same file can be re-selected
    if (fileRef.current) fileRef.current.value = '';
  };

  // Notify parent when medication is extracted
  if (extractedMedication) {
    // Use a microtask to avoid setState-during-render
    queueMicrotask(() => onMedicationExtracted(extractedMedication));
  }

  return (
    <div className="flex items-center gap-1">
      <input
        ref={fileRef}
        type="file"
        accept="image/*"
        onChange={onChange}
        className="hidden"
      />

      <button
        type="button"
        disabled={disabled || isProcessing}
        onClick={() => fileRef.current?.click()}
        title="Upload prescription image"
        className="p-3 rounded-xl text-gray-400 hover:text-gray-200 hover:bg-white/10 transition-all disabled:opacity-30 disabled:cursor-not-allowed"
      >
        {isProcessing ? (
          <Loader2 className="w-4 h-4 animate-spin" />
        ) : (
          <Camera className="w-4 h-4" />
        )}
      </button>

      {/* Preview thumbnail + extracted chip */}
      {previewUrl && (
        <div className="flex items-center gap-1.5">
          <img src={previewUrl} alt="Preview" className="w-7 h-7 rounded object-cover border border-white/20" />
          {extractedMedication && (
            <span className="text-xs px-2 py-0.5 rounded-full bg-green-500/20 text-green-300 border border-green-500/30">
              {extractedMedication}
            </span>
          )}
          <button type="button" onClick={reset} className="p-0.5 text-gray-500 hover:text-gray-300">
            <X className="w-3 h-3" />
          </button>
        </div>
      )}
    </div>
  );
}
