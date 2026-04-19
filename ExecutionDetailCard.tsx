import { Zap, ChevronDown, ChevronUp } from 'lucide-react';
import { useState } from 'react';
import type { ExecutionDetail } from '../types';

interface ExecutionDetailCardProps {
  detail: ExecutionDetail;
  stepName: string;
}

export default function ExecutionDetailCard({ detail, stepName }: ExecutionDetailCardProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="glass-card p-3 text-xs space-y-2 animate-in fade-in duration-300">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Zap className="w-3.5 h-3.5 text-yellow-400" />
          <span className="text-gray-300 font-medium">{stepName}</span>
        </div>
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-gray-500 hover:text-gray-300 transition-colors"
        >
          {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
        </button>
      </div>

      <div className="flex gap-3 text-[10px]">
        <span className="px-1.5 py-0.5 rounded bg-purple-500/20 text-purple-300 border border-purple-500/30">
          {detail.primitive}
        </span>
        <span className="px-1.5 py-0.5 rounded bg-blue-500/20 text-blue-300 border border-blue-500/30">
          {detail.toolName}
        </span>
      </div>

      {expanded && (
        <div className="space-y-2 pt-1 border-t border-white/5">
          <div>
            <span className="text-gray-500 block mb-1">Input</span>
            <pre className="text-[10px] text-gray-400 bg-black/30 rounded p-2 overflow-x-auto max-h-24 overflow-y-auto">
              {JSON.stringify(detail.input, null, 2)}
            </pre>
          </div>
          <div>
            <span className="text-gray-500 block mb-1">Output</span>
            <pre className="text-[10px] text-gray-400 bg-black/30 rounded p-2 overflow-x-auto max-h-24 overflow-y-auto">
              {JSON.stringify(detail.output, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
