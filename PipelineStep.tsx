import {
  User,
  Pill,
  ClipboardList,
  ListOrdered,
  Shield,
  AlertTriangle,
  DollarSign,
  MapPin,
  Truck,
  Brain,
  Check,
  X,
} from 'lucide-react';
import type { PipelineStepState } from '../types';

const ICON_MAP: Record<string, React.FC<{ className?: string }>> = {
  user: User,
  pill: Pill,
  clipboard: ClipboardList,
  stairs: ListOrdered,
  shield: Shield,
  alert: AlertTriangle,
  dollar: DollarSign,
  'map-pin': MapPin,
  truck: Truck,
  brain: Brain,
};

interface PipelineStepProps {
  step: PipelineStepState;
  isLast: boolean;
  onClick: () => void;
  isSelected: boolean;
}

export default function PipelineStep({ step, isLast, onClick, isSelected }: PipelineStepProps) {
  const Icon = ICON_MAP[step.icon] ?? ClipboardList;

  const stateClasses: Record<string, string> = {
    idle: 'bg-gray-800/50 border-gray-600/30 text-gray-500',
    active: 'bg-blue-900/40 border-blue-400/60 text-blue-300 shadow-[0_0_15px_rgba(59,130,246,0.4)] animate-pulse-glow',
    completed: 'bg-green-900/30 border-green-400/40 text-green-300',
    error: 'bg-red-900/30 border-red-400/40 text-red-300',
  };

  return (
    <div className="flex items-center shrink-0">
      <button
        onClick={onClick}
        className={`relative flex flex-col items-center gap-1.5 p-2.5 rounded-xl border transition-all duration-500 cursor-pointer hover:scale-105 ${stateClasses[step.state]} ${isSelected ? 'ring-1 ring-blue-400/50' : ''}`}
        style={{ minWidth: 72 }}
      >
        {/* Status badge */}
        {step.state === 'completed' && (
          <div className="absolute -top-1.5 -right-1.5 w-4 h-4 rounded-full bg-green-500 flex items-center justify-center">
            <Check className="w-2.5 h-2.5 text-white" />
          </div>
        )}
        {step.state === 'error' && (
          <div className="absolute -top-1.5 -right-1.5 w-4 h-4 rounded-full bg-red-500 flex items-center justify-center">
            <X className="w-2.5 h-2.5 text-white" />
          </div>
        )}

        <Icon className="w-5 h-5" />
        <span className="text-[10px] leading-tight text-center max-w-[64px]">
          {step.name}
        </span>

        {step.durationMs != null && step.state === 'completed' && (
          <span className="text-[9px] text-gray-500">{step.durationMs}ms</span>
        )}
      </button>

      {/* Connector line */}
      {!isLast && (
        <div className="w-6 h-px mx-0.5 relative">
          <div className={`absolute inset-0 ${step.state === 'completed' ? 'bg-green-500/50' : 'bg-gray-700/50'}`} />
          {step.state === 'active' && (
            <div className="absolute inset-0 bg-gradient-to-r from-blue-400/80 to-transparent animate-flow-line" />
          )}
        </div>
      )}
    </div>
  );
}
