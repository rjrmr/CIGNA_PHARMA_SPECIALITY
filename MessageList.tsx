import { useEffect, useRef } from 'react';
import { Bot, User } from 'lucide-react';
import type { ChatMessage } from '../types';
import RichCard from './RichCard';
import VoiceOutput from './VoiceOutput';
import useTextToSpeech from '../hooks/useTextToSpeech';

/** Lightweight markdown → HTML for chat messages (bold, bullets, line breaks) */
function formatMarkdown(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\*\*(.+?)\*\*/g, '<strong class="text-gray-100">$1</strong>')
    .replace(/^• /gm, '<span class="text-blue-400 mr-1">•</span>')
    .replace(/^- /gm, '<span class="text-blue-400 mr-1">•</span>')
    .replace(/\n/g, '<br/>');
}

interface MessageListProps {
  messages: ChatMessage[];
  isStreaming: boolean;
}

export default function MessageList({ messages, isStreaming }: MessageListProps) {
  const endRef = useRef<HTMLDivElement>(null);
  const { isSpeaking, speak, stop } = useTextToSpeech();
  const speakingIdRef = useRef<string | null>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isStreaming]);

  const handleSpeak = (msgId: string, text: string) => {
    speakingIdRef.current = msgId;
    speak(text);
  };

  const handleStop = () => {
    speakingIdRef.current = null;
    stop();
  };

  if (messages.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center text-gray-600 text-sm">
        Start a conversation to see AgentCore in action
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
      {messages.map((msg) => (
        <div
          key={msg.id}
          className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
        >
          {msg.role === 'assistant' && (
            <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-500/20 to-purple-500/20 border border-blue-500/30 flex items-center justify-center shrink-0 mt-1">
              <Bot className="w-4 h-4 text-blue-400" />
            </div>
          )}

          <div className={`max-w-[75%] space-y-2 ${msg.role === 'user' ? 'items-end' : ''}`}>
            <div
              className={`rounded-xl px-4 py-3 text-sm leading-relaxed ${
                msg.role === 'user'
                  ? 'bg-gradient-to-r from-blue-600/80 to-purple-600/80 text-white'
                  : 'glass-card text-gray-200'
              }`}
            >
              <div className="whitespace-pre-wrap" dangerouslySetInnerHTML={{ __html: formatMarkdown(msg.content) }} />

              {/* TTS button on assistant messages */}
              {msg.role === 'assistant' && msg.content && (
                <div className="mt-1.5 flex justify-end">
                  <VoiceOutput
                    text={msg.content}
                    isSpeaking={isSpeaking && speakingIdRef.current === msg.id}
                    onSpeak={(text) => handleSpeak(msg.id, text)}
                    onStop={handleStop}
                  />
                </div>
              )}
            </div>

            {/* Rich cards */}
            {msg.cards && msg.cards.length > 0 && (
              <div className="space-y-2">
                {msg.cards.map((card, i) => (
                  <RichCard key={i} type={card.type} payload={card.payload} />
                ))}
              </div>
            )}
          </div>

          {msg.role === 'user' && (
            <div className="w-7 h-7 rounded-lg bg-white/10 border border-white/20 flex items-center justify-center shrink-0 mt-1">
              <User className="w-4 h-4 text-gray-300" />
            </div>
          )}
        </div>
      ))}

      {isStreaming && (
        <div className="flex gap-3">
          <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-500/20 to-purple-500/20 border border-blue-500/30 flex items-center justify-center shrink-0">
            <Bot className="w-4 h-4 text-blue-400 animate-pulse" />
          </div>
          <div className="glass-card px-4 py-3 rounded-xl">
            <div className="flex gap-1">
              <span className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '0ms' }} />
              <span className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '150ms' }} />
              <span className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '300ms' }} />
            </div>
          </div>
        </div>
      )}

      <div ref={endRef} />
    </div>
  );
}
