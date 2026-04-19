import {
  GitCompareArrows,
  MapPin,
  AlertTriangle,
  Brain,
} from 'lucide-react';
import type { QuickAction } from '../types';

const ICON_MAP: Record<string, React.FC<{ className?: string }>> = {
  compare: GitCompareArrows,
  'map-pin': MapPin,
  'alert-triangle': AlertTriangle,
  brain: Brain,
};

export const QUICK_ACTIONS: QuickAction[] = [
  {
    id: 'compare',
    label: 'Compare My Plans',
    icon: 'compare',
    prompt: 'Compare all my benefit plans for my current medications',
  },
  {
    id: 'pharmacy',
    label: 'Find a Pharmacy',
    icon: 'map-pin',
    prompt: 'Find the nearest in-network pharmacies for my plan',
  },
  {
    id: 'interactions',
    label: 'Check Drug Interactions',
    icon: 'alert-triangle',
    prompt: 'Check for any drug interactions with my current medications',
  },
  {
    id: 'recommend',
    label: 'Get Recommendation',
    icon: 'brain',
    prompt: 'Recommend the best benefit plan for me based on my medications and preferences',
  },
];

interface QuickActionsProps {
  onAction: (prompt: string) => void;
  disabled?: boolean;
}

export default function QuickActions({ onAction, disabled }: QuickActionsProps) {
  return (
    <div className="flex gap-2 px-4 pb-3 overflow-x-auto">
      {QUICK_ACTIONS.map((action) => {
        const Icon = ICON_MAP[action.icon] ?? Brain;
        return (
          <button
            key={action.id}
            onClick={() => onAction(action.prompt)}
            disabled={disabled}
            className="flex items-center gap-2 glass-card-hover px-3 py-2 text-xs text-gray-300 whitespace-nowrap disabled:opacity-40 disabled:cursor-not-allowed shrink-0"
          >
            <Icon className="w-3.5 h-3.5 text-blue-400" />
            {action.label}
          </button>
        );
      })}
    </div>
  );
}
