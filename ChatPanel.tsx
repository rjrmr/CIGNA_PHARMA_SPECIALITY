import type { ChatMessage } from '../types';
import MessageList from './MessageList';
import ChatInput from './ChatInput';
import QuickActions from './QuickActions';

interface ChatPanelProps {
  messages: ChatMessage[];
  isStreaming: boolean;
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function ChatPanel({
  messages,
  isStreaming,
  onSend,
  disabled,
}: ChatPanelProps) {
  return (
    <div className="flex flex-col h-full">
      <MessageList messages={messages} isStreaming={isStreaming} />
      <QuickActions onAction={onSend} disabled={disabled || isStreaming} />
      <ChatInput onSend={onSend} disabled={disabled || isStreaming} />
    </div>
  );
}
