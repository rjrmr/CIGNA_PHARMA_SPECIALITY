import { SendHorizonal } from 'lucide-react';
import { useCallback, useState, type FormEvent } from 'react';
import VoiceInput from './VoiceInput';
import ImageUpload from './ImageUpload';

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [text, setText] = useState('');

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setText('');
  };

  const handleTranscript = useCallback((transcript: string) => {
    setText(transcript);
  }, []);

  const handleMedicationExtracted = useCallback((medication: string) => {
    setText((prev) => {
      if (prev.includes(medication)) return prev;
      const prefix = prev.trim() ? prev.trim() + ' ' : '';
      return `${prefix}Tell me about ${medication}`;
    });
  }, []);

  return (
    <form onSubmit={handleSubmit} className="flex items-center gap-2 px-4 pb-4">
      <VoiceInput onTranscript={handleTranscript} disabled={disabled} />
      <ImageUpload onMedicationExtracted={handleMedicationExtracted} disabled={disabled} />

      <input
        type="text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Ask about your pharmacy benefits…"
        disabled={disabled}
        className="flex-1 glass-card px-4 py-3 text-sm text-gray-100 placeholder-gray-500 bg-white/5 focus:outline-none focus:ring-1 focus:ring-blue-500/50 disabled:opacity-40"
      />
      <button
        type="submit"
        disabled={disabled || !text.trim()}
        className="p-3 rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 text-white hover:opacity-90 transition-opacity disabled:opacity-30 disabled:cursor-not-allowed"
      >
        <SendHorizonal className="w-4 h-4" />
      </button>
    </form>
  );
}
