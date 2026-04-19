import { useCallback, useEffect, useState } from 'react';
import type { ChatMessage, MemberSummary, SSEEvent } from './types';
import DashboardLayout from './components/DashboardLayout';
import DemoHeader from './components/DemoHeader';
import ChatPanel from './components/ChatPanel';
import WorkflowPipeline from './components/WorkflowPipeline';
import PrimitivesSidebar from './components/PrimitivesSidebar';
import UnderTheHoodPanel from './components/UnderTheHoodPanel';
import AmazonQPanel from './components/AmazonQPanel';
import useSSEStream from './hooks/useSSEStream';
import usePipelineState from './hooks/usePipelineState';

function generateSessionId() {
  return `sess-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
}

export default function App() {
  // ── State ──────────────────────────────────────────────────────────────
  const [members, setMembers] = useState<MemberSummary[]>([]);
  const [memberId, setMemberId] = useState<string | null>(null);
  const [sessionId] = useState(generateSessionId);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [audioEnabled, setAudioEnabled] = useState(false);
  const [, setPartialText] = useState('');

  const {
    steps,
    primitives,
    activityFeed,
    handleEvent: handlePipelineEvent,
    resetPipeline,
    consumeCards,
    clearActivity,
  } = usePipelineState();

  // ── SSE event handler ──────────────────────────────────────────────────
  const onSSEEvent = useCallback(
    (event: SSEEvent) => {
      // Forward to pipeline/primitives/activity
      handlePipelineEvent(event);

      // Handle agent_response for chat
      if (event.type === 'agent_response') {
        const text = (event.payload as { text: string; is_partial: boolean }).text;
        const isPartial = (event.payload as { is_partial: boolean }).is_partial;
        if (isPartial) {
          setPartialText((prev) => prev + text);
        } else {
          setPartialText((prev) => {
            const full = prev + text;
            if (full.trim()) {
              setMessages((msgs) => [
                ...msgs,
                {
                  id: `msg-${Date.now()}`,
                  role: 'assistant',
                  content: full.trim(),
                  timestamp: new Date().toISOString(),
                },
              ]);
            }
            return '';
          });
        }
      }
    },
    [handlePipelineEvent],
  );

  const onStreamDone = useCallback(() => {
    // Flush any remaining partial text
    setPartialText((prev) => {
      if (prev.trim()) {
        // Attach pending cards to the last assistant message
        const cards = consumeCards();
        setMessages((msgs) => [
          ...msgs,
          {
            id: `msg-${Date.now()}`,
            role: 'assistant',
            content: prev.trim(),
            cards: cards.length > 0 ? cards : undefined,
            timestamp: new Date().toISOString(),
          },
        ]);
      } else {
        // Still attach cards to the last assistant message
        const cards = consumeCards();
        if (cards.length > 0) {
          setMessages((msgs) => {
            const last = msgs[msgs.length - 1];
            if (last?.role === 'assistant') {
              return [
                ...msgs.slice(0, -1),
                { ...last, cards: [...(last.cards ?? []), ...cards] },
              ];
            }
            // Create a card-only message
            return [
              ...msgs,
              {
                id: `msg-${Date.now()}`,
                role: 'assistant',
                content: '',
                cards,
                timestamp: new Date().toISOString(),
              },
            ];
          });
        }
      }
      return '';
    });
  }, [consumeCards]);

  const { isStreaming, sendMessage } = useSSEStream(onSSEEvent, onStreamDone);

  // ── Fetch members on mount ─────────────────────────────────────────────
  useEffect(() => {
    fetch('/api/members')
      .then((r) => r.json())
      .then((data) => {
        setMembers(data);
        if (data.length > 0) setMemberId(data[0].member_id);
      })
      .catch(() => {
        // Provide demo fallback data when backend is unavailable
        const fallback: MemberSummary[] = [
          { member_id: 'MEM-001', name: 'Jane Doe', plan_id: 'PLAN-A', medications: ['Atorvastatin', 'Metformin'] },
          { member_id: 'MEM-002', name: 'John Smith', plan_id: 'PLAN-B', medications: ['Lisinopril', 'Amlodipine'] },
          { member_id: 'MEM-003', name: 'Maria Garcia', plan_id: 'PLAN-C', medications: ['Humira', 'Methotrexate'] },
        ];
        setMembers(fallback);
        setMemberId(fallback[0].member_id);
      });
  }, []);

  // ── Send handler ───────────────────────────────────────────────────────
  const handleSend = useCallback(
    (message: string) => {
      if (!memberId) return;

      // Add user message
      setMessages((prev) => [
        ...prev,
        {
          id: `msg-${Date.now()}`,
          role: 'user',
          content: message,
          timestamp: new Date().toISOString(),
        },
      ]);

      // Reset pipeline for new interaction
      resetPipeline();
      setPartialText('');

      // Fire SSE stream
      sendMessage(memberId, message, sessionId);
    },
    [memberId, sessionId, sendMessage, resetPipeline],
  );

  // ── Render ─────────────────────────────────────────────────────────────
  return (
    <DashboardLayout
      header={
        <DemoHeader
          members={members}
          selectedMemberId={memberId}
          onSelectMember={setMemberId}
          sessionId={sessionId}
          audioEnabled={audioEnabled}
          onToggleAudio={() => setAudioEnabled((v) => !v)}
        />
      }
      sidebar={<PrimitivesSidebar primitives={primitives} />}
      center={
        <div className="flex flex-col h-full">
          <WorkflowPipeline steps={steps} />
          <div className="flex-1 min-h-0">
            <ChatPanel
              messages={messages}
              isStreaming={isStreaming}
              onSend={handleSend}
              disabled={!memberId}
            />
          </div>
          <AmazonQPanel />
        </div>
      }
      devPanel={
        <UnderTheHoodPanel entries={activityFeed} onClear={clearActivity} />
      }
    />
  );
}
