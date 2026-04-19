import { useCallback, useRef, useState } from 'react';
import type { SSEEvent } from '../types';

interface UseSSEStreamReturn {
  isStreaming: boolean;
  error: string | null;
  sendMessage: (memberId: string, message: string, sessionId: string) => void;
  cancel: () => void;
}

export default function useSSEStream(
  onEvent: (event: SSEEvent) => void,
  onDone: () => void,
): UseSSEStreamReturn {
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const sendMessage = useCallback(
    async (memberId: string, message: string, sessionId: string) => {
      // Cancel any in-flight request
      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      setIsStreaming(true);
      setError(null);

      try {
        const res = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            member_id: memberId,
            message,
            session_id: sessionId,
          }),
          signal: controller.signal,
        });

        if (!res.ok) {
          throw new Error(`HTTP ${res.status}`);
        }

        const reader = res.body?.getReader();
        if (!reader) throw new Error('No response body');

        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() ?? '';

          for (const line of lines) {
            const trimmed = line.trim();
            if (!trimmed.startsWith('data: ')) continue;
            const data = trimmed.slice(6);
            if (data === '[DONE]') continue;

            try {
              const event: SSEEvent = JSON.parse(data);
              onEvent(event);
            } catch {
              // skip malformed events
            }
          }
        }
      } catch (err: unknown) {
        if ((err as Error).name !== 'AbortError') {
          setError((err as Error).message ?? 'Stream failed');
        }
      } finally {
        setIsStreaming(false);
        onDone();
      }
    },
    [onEvent, onDone],
  );

  const cancel = useCallback(() => {
    abortRef.current?.abort();
  }, []);

  return { isStreaming, error, sendMessage, cancel };
}
