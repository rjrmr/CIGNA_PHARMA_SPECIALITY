import { Terminal, Trash2 } from 'lucide-react';
import type { ActivityEntry } from '../types';
import ActivityFeed from './ActivityFeed';

interface UnderTheHoodPanelProps {
  entries: ActivityEntry[];
  onClear: () => void;
}

export default function UnderTheHoodPanel({ entries, onClear }: UnderTheHoodPanelProps) {
  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Terminal className="w-4 h-4 text-green-400" />
          <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
            Under the Hood
          </h2>
        </div>
        {entries.length > 0 && (
          <button
            onClick={onClear}
            className="text-gray-600 hover:text-gray-400 transition-colors"
            title="Clear feed"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
        )}
      </div>

      <div className="text-[10px] text-gray-600">
        {entries.length} event{entries.length !== 1 ? 's' : ''}
      </div>

      <ActivityFeed entries={entries} />
    </div>
  );
}
