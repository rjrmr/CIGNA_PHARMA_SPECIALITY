import type { PrimitiveState } from '../types';
import PrimitiveCard from './PrimitiveCard';
import { Layers } from 'lucide-react';

interface PrimitivesSidebarProps {
  primitives: PrimitiveState[];
}

export default function PrimitivesSidebar({ primitives }: PrimitivesSidebarProps) {
  const activeCount = primitives.filter((p) => p.state !== 'idle').length;

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <Layers className="w-4 h-4 text-purple-400" />
        <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
          AgentCore Primitives
        </h2>
      </div>

      {activeCount > 0 && (
        <div className="text-[10px] text-gray-500">
          {activeCount} active
        </div>
      )}

      <div className="space-y-2">
        {primitives.map((p) => (
          <PrimitiveCard key={p.id} primitive={p} />
        ))}
      </div>

      {/* Legend */}
      <div className="pt-3 border-t border-white/5 space-y-1.5">
        <p className="text-[10px] text-gray-600 uppercase tracking-wider mb-2">Status</p>
        <div className="flex items-center gap-2 text-[10px] text-gray-500">
          <span className="w-1.5 h-1.5 rounded-full bg-gray-600" />
          Idle
        </div>
        <div className="flex items-center gap-2 text-[10px] text-gray-500">
          <span className="w-1.5 h-1.5 rounded-full bg-blue-400" />
          Active
        </div>
        <div className="flex items-center gap-2 text-[10px] text-gray-500">
          <span className="w-1.5 h-1.5 rounded-full bg-purple-400" />
          Processing
        </div>
      </div>
    </div>
  );
}
