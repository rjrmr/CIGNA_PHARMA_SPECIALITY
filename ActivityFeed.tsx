import {
  Wrench,
  Brain,
  Network,
  Server,
  MessageSquare,
  LayoutGrid,
  ArrowRightLeft,
  Volume2,
} from 'lucide-react';
import type { ActivityEntry } from '../types';

const TYPE_CONFIG: Record<string, { icon: React.FC<{ className?: string }>; color: string }> = {
  workflow_step: { icon: Server, color: 'text-blue-400' },
  primitive_activation: { icon: LayoutGrid, color: 'text-purple-400' },
  tool_call: { icon: Wrench, color: 'text-yellow-400' },
  memory_operation: { icon: Brain, color: 'text-green-400' },
  gateway_event: { icon: Network, color: 'text-cyan-400' },
  agent_response: { icon: MessageSquare, color: 'text-gray-300' },
  card_data: { icon: LayoutGrid, color: 'text-pink-400' },
  data_flow: { icon: ArrowRightLeft, color: 'text-orange-400' },
  audio_cue: { icon: Volume2, color: 'text-indigo-400' },
};

interface ActivityFeedProps {
  entries: ActivityEntry[];
}

export default function ActivityFeed({ entries }: ActivityFeedProps) {
  if (entries.length === 0) {
    return (
      <div className="text-xs text-gray-600 text-center py-8">
        Events will appear here during agent interactions
      </div>
    );
  }

  return (
    <div className="space-y-1.5">
      {entries.map((entry) => {
        const config = TYPE_CONFIG[entry.type] ?? TYPE_CONFIG.workflow_step;
        const Icon = config.icon;

        return (
          <div
            key={entry.id}
            className="glass-card p-2.5 text-[11px] space-y-1 hover:bg-white/[0.06] transition-colors"
          >
            <div className="flex items-center gap-2">
              <Icon className={`w-3 h-3 shrink-0 ${config.color}`} />
              <span className="text-gray-300 font-medium truncate">{entry.title}</span>
              <span className="text-gray-600 ml-auto shrink-0 tabular-nums text-[9px]">
                {new Date(entry.timestamp * 1000).toLocaleTimeString()}
              </span>
            </div>
            {entry.detail && (
              <p className="text-gray-500 truncate pl-5">{entry.detail}</p>
            )}
          </div>
        );
      })}
    </div>
  );
}
