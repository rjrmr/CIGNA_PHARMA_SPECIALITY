import { Mic, MicOff } from 'lucide-react';
import useVoiceInput from '../hooks/useVoiceInput';
import { useEffect } from 'react';

interface VoiceInputProps {
  onTranscript: (text: string) => void;
  disabled?: boolean;
}

export default function VoiceInput({ onTranscript, disabled }: VoiceInputProps) {
  const { isListening, transcript, supported, startListening, stopListening } = useVoiceInput();

  // Push transcript to parent as it updates
  useEffect(() => {
    if (transcript) {
      onTranscript(transcript);
    }
  }, [transcript, onTranscript]);

  if (!supported) {
    return (
      <button
        type="button"
        disabled
        title="Voice input not supported in this browser — use Chrome for voice features, or type your question"
        className="p-3 rounded-xl text-gray-600 cursor-not-allowed relative group"
      >
        <MicOff className="w-4 h-4" />
        <span className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2 py-1 text-[10px] text-gray-300 bg-gray-800 rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none">
          Voice not supported — use Chrome or type instead
        </span>
      </button>
    );
  }

  return (
    <button
      type="button"
      disabled={disabled}
      onClick={isListening ? stopListening : startListening}
      title={isListening ? 'Stop listening' : 'Start voice input'}
      className={`p-3 rounded-xl transition-all disabled:opacity-30 disabled:cursor-not-allowed ${
        isListening
          ? 'bg-red-500/20 text-red-400 border border-red-500/40 animate-pulse-mic'
          : 'text-gray-400 hover:text-gray-200 hover:bg-white/10'
      }`}
    >
      {isListening ? <Mic className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
    </button>
  );
}
