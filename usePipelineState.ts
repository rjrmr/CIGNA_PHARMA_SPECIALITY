import { useCallback, useState } from 'react';
import type {
  PipelineStepState,
  PipelineStepConfig,
  PrimitiveState,
  ActivityEntry,
  DataFlowState,
  SSEEvent,
  WorkflowStepEvent,
  PrimitiveEvent,
  ToolCallEvent,
  MemoryEvent,
  DataFlowEvent,
  CardDataEvent,
  CardData,
} from '../types';

// ── Pipeline step definitions ──────────────────────────────────────────────
export const PIPELINE_STEPS: PipelineStepConfig[] = [
  { id: 'member_id', name: 'Member ID', icon: 'user', primitive: 'memory' },
  { id: 'medication_search', name: 'Medication Search', icon: 'pill', primitive: 'tools' },
  { id: 'formulary_check', name: 'Formulary Check', icon: 'clipboard', primitive: 'tools' },
  { id: 'step_therapy', name: 'Step Therapy', icon: 'stairs', primitive: 'tools' },
  { id: 'prior_auth', name: 'Prior Auth', icon: 'shield', primitive: 'tools' },
  { id: 'interaction_check', name: 'Interactions', icon: 'alert', primitive: 'tools' },
  { id: 'cost_calc', name: 'Cost Calc', icon: 'dollar', primitive: 'tools' },
  { id: 'pharmacy_network', name: 'Pharmacy Network', icon: 'map-pin', primitive: 'tools' },
  { id: 'mail_order', name: 'Mail-Order', icon: 'truck', primitive: 'tools' },
  { id: 'recommendation', name: 'AI Recommendation', icon: 'brain', primitive: 'strands_sdk' },
];

// ── Initial primitives ─────────────────────────────────────────────────────
const INITIAL_PRIMITIVES: PrimitiveState[] = [
  { id: 'runtime', name: 'AgentCore Runtime', state: 'idle', activationCount: 0 },
  { id: 'memory', name: 'AgentCore Memory', state: 'idle', activationCount: 0 },
  { id: 'gateway', name: 'AgentCore Gateway', state: 'idle', activationCount: 0 },
  { id: 'tools', name: 'AgentCore Tools', state: 'idle', activationCount: 0 },
  { id: 'strands_sdk', name: 'Strands Agent SDK', state: 'idle', activationCount: 0 },
  { id: 'app', name: 'BedrockAgentCoreApp', state: 'idle', activationCount: 0 },
];

function initSteps(): PipelineStepState[] {
  return PIPELINE_STEPS.map((s) => ({ ...s, state: 'idle' as const }));
}

let activityCounter = 0;

export default function usePipelineState() {
  const [steps, setSteps] = useState<PipelineStepState[]>(initSteps);
  const [primitives, setPrimitives] = useState<PrimitiveState[]>(INITIAL_PRIMITIVES);
  const [activityFeed, setActivityFeed] = useState<ActivityEntry[]>([]);
  const [dataFlows, setDataFlows] = useState<DataFlowState[]>([]);
  const [pendingCards, setPendingCards] = useState<CardData[]>([]);

  const addActivity = useCallback(
    (type: string, title: string, detail: string, timestamp: number, primitive?: string) => {
      setActivityFeed((prev) => [
        {
          id: `act-${++activityCounter}`,
          timestamp,
          type: type as ActivityEntry['type'],
          title,
          detail,
          primitive,
        },
        ...prev,
      ].slice(0, 200));
    },
    [],
  );

  const handleEvent = useCallback(
    (event: SSEEvent) => {
      const { type, timestamp, payload } = event;

      switch (type) {
        case 'workflow_step': {
          const e = payload as unknown as WorkflowStepEvent;
          setSteps((prev) =>
            prev.map((s) =>
              s.id === e.step_id
                ? {
                    ...s,
                    state: e.state,
                    durationMs: e.duration_ms,
                    executionDetail:
                      e.tool_name
                        ? {
                            primitive: e.primitive,
                            toolName: e.tool_name,
                            input: e.input ?? {},
                            output: e.output ?? {},
                          }
                        : s.executionDetail,
                  }
                : s,
            ),
          );
          addActivity(type, `${e.step_name} → ${e.state}`, e.tool_name ?? '', timestamp, e.primitive);
          break;
        }

        case 'primitive_activation': {
          const e = payload as unknown as PrimitiveEvent;
          setPrimitives((prev) =>
            prev.map((p) =>
              p.id === e.primitive
                ? {
                    ...p,
                    state: e.state,
                    detail: e.detail ?? p.detail,
                    activationCount: e.state === 'active' ? p.activationCount + 1 : p.activationCount,
                    lastActivated: e.state === 'active' ? new Date(timestamp * 1000).toISOString() : p.lastActivated,
                  }
                : p,
            ),
          );
          addActivity(type, `${e.primitive} → ${e.state}`, e.detail ?? '', timestamp, e.primitive);
          break;
        }

        case 'tool_call': {
          const e = payload as unknown as ToolCallEvent;
          addActivity(type, `Tool: ${e.tool_name}`, `${e.duration_ms}ms via ${e.gateway_route}`, timestamp, 'tools');
          break;
        }

        case 'memory_operation': {
          const e = payload as unknown as MemoryEvent;
          addActivity(type, `Memory ${e.operation} (${e.memory_type})`, e.data_summary, timestamp, 'memory');
          break;
        }

        case 'gateway_event': {
          const e = payload as unknown as { tool_name: string; route: string };
          addActivity(type, `Gateway → ${e.tool_name}`, e.route, timestamp, 'gateway');
          break;
        }

        case 'data_flow': {
          const e = payload as unknown as DataFlowEvent;
          setDataFlows((prev) => [
            ...prev,
            { sourceStep: e.source_step, targetStep: e.target_step, dataLabel: e.data_label, dataPreview: e.data_preview },
          ]);
          addActivity(type, `${e.source_step} → ${e.target_step}`, e.data_label, timestamp);
          break;
        }

        case 'card_data': {
          const e = payload as unknown as CardDataEvent;
          setPendingCards((prev) => [...prev, { type: e.card_type, payload: e.payload }]);
          addActivity(type, `Card: ${e.card_type}`, '', timestamp);
          break;
        }

        case 'audio_cue':
          addActivity(type, `Audio: ${(payload as { cue_type: string }).cue_type}`, '', timestamp);
          break;

        default:
          break;
      }
    },
    [addActivity],
  );

  const resetPipeline = useCallback(() => {
    setSteps(initSteps());
    setPrimitives(INITIAL_PRIMITIVES);
    setDataFlows([]);
    setPendingCards([]);
  }, []);

  const consumeCards = useCallback((): CardData[] => {
    const cards = [...pendingCards];
    setPendingCards([]);
    return cards;
  }, [pendingCards]);

  const clearActivity = useCallback(() => setActivityFeed([]), []);

  return {
    steps,
    primitives,
    activityFeed,
    dataFlows,
    handleEvent,
    resetPipeline,
    consumeCards,
    clearActivity,
    pendingCards,
  };
}
