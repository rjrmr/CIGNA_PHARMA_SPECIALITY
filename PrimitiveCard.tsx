import {
  Server,
  Brain,
  Network,
  Wrench,
  Code2,
  Box,
} from 'lucide-react';
import type { PrimitiveState } from '../types';

const ICON_MAP: Record<string, React.FC<{ className?: string }>> = {
  runtime: Server,
  memory: Brain,
  gateway: Network,
  tools: Wrench,
  strands_sdk: Code2,
  app: Box,
};

const LABEL_MAP: Record<string, string> = {
  runtime: 'AgentCore Runtime',
  memory: 'AgentCore Memory',
  gateway: 'AgentCore Gateway',
  tools: 'AgentCore Tools',
  strands_sdk: 'Strands Agent SDK',
  app: 'BedrockAgentCoreApp',
};

interface PrimitiveCardProps {
  primitive: PrimitiveState;
}

export default function PrimitiveCard({ primitive }: PrimitiveCardProps) {
  const Icon = ICON_MAP[primitive.id] ?? Box;
  const label = LABEL_MAP[primitive.id] ?? primitive.name;

  const stateStyles: Record<string, string> = {
    idle: 'border-gray-700/40 bg-white/[0.02]',
    active: 'border-blue-400/50 bg-blue-500/10 shadow-[0_0_12px_rgba(59,130,246,0.25)]',
    processing: 'border-purple-400/50 bg-purple-500/10 shadow-[0_0_12px_rgba(139,92,246,0.25)]',
  };

  const dotStyles: Record<string, string> = {
    idle: 'bg-gray-600',
    active: 'bg-blue-400 animate-pulse',
    processing: 'bg-purple-400 animate-pulse',
  };

  return (
    <div
      className={`rounded-xl border p-3 transition-all duration-500 ${stateStyles[primitive.state]}`}
    >
      <div className="flex items-center gap-2.5">
        <div
          className={`w-8 h-8 rounded-lg flex items-center justify-center ${
            primitive.state === 'idle'
              ? 'bg-gray-800/60'
              : primitive.state === 'active'
                ? 'bg-blue-500/20'
                : 'bg-purple-500/20'
          }`}
        >
          <Icon
            className={`w-4 h-4 ${
              primitive.state === 'idle'
                ? 'text-gray-500'
                : primitive.state === 'active'
                  ? 'text-blue-400'
                  : 'text-purple-400'
            }`}
          />
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-1.5">
            <span className={`w-1.5 h-1.5 rounded-full ${dotStyles[primitive.state]}`} />
            <span className="text-xs font-medium text-gray-200 truncate">{label}</span>
          </div>
          {primitive.detail && (
            <p className="text-[10px] text-gray-500 truncate mt-0.5">{primitive.detail}</p>
          )}
        </div>

        {primitive.activationCount > 0 && (
          <span className="text-[10px] text-gray-500 tabular-nums">
            ×{primitive.activationCount}
          </span>
        )}
      </div>
    </div>
  );
}
