import { Volume2, VolumeX } from 'lucide-react';

interface VoiceOutputProps {
  text: string;
  isSpeaking: boolean;
  onSpeak: (text: string) => void;
  onStop: () => void;
}

export default function VoiceOutput({ text, isSpeaking, onSpeak, onStop }: VoiceOutputProps) {
  if (!window.speechSynthesis) return null;

  return (
    <button
      type="button"
      onClick={() => (isSpeaking ? onStop() : onSpeak(text))}
      title={isSpeaking ? 'Stop reading' : 'Read aloud'}
      className="p-1 rounded-md text-gray-500 hover:text-gray-300 hover:bg-white/10 transition-colors"
    >
      {isSpeaking ? (
        <VolumeX className="w-3.5 h-3.5" />
      ) : (
        <Volume2 className="w-3.5 h-3.5" />
      )}
    </button>
  );
}
