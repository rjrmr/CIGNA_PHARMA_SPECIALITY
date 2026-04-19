import { ListOrdered, Check, Circle, ArrowRight } from 'lucide-react';

interface StepTherapyCardProps {
  data: Record<string, unknown>;
}

export default function StepTherapyCard({ data }: StepTherapyCardProps) {
  const medication = (data.medication_name ?? 'Medication') as string;
  const required = data.step_therapy_required !== false;
  const satisfied = data.satisfied === true;
  const alternatives = (data.alternatives ?? data.step_therapy_alternatives ?? []) as string[];
  const nextAction = (data.next_action ?? '') as string;

  if (!required) {
    return (
      <div className="glass-card p-4 space-y-2">
        <div className="flex items-center gap-2">
          <ListOrdered className="w-4 h-4 text-green-400" />
          <h3 className="text-sm font-semibold text-gray-200">Step Therapy — {medication}</h3>
        </div>
        <p className="text-xs text-green-400">No step therapy required</p>
      </div>
    );
  }

  return (
    <div className="glass-card p-4 space-y-3">
      <div className="flex items-center gap-2">
        <ListOrdered className="w-4 h-4 text-orange-400" />
        <h3 className="text-sm font-semibold text-gray-200">Step Therapy — {medication}</h3>
        {satisfied ? (
          <span className="text-[9px] px-1.5 py-0.5 rounded bg-green-500/20 text-green-300 border border-green-500/30">
            Satisfied
          </span>
        ) : (
          <span className="text-[9px] px-1.5 py-0.5 rounded bg-orange-500/20 text-orange-300 border border-orange-500/30">
            Required
          </span>
        )}
      </div>

      {/* Step indicators */}
      {alternatives.length > 0 && (
        <div className="space-y-2">
          <p className="text-[10px] text-gray-500">Try these first:</p>
          <div className="flex items-center gap-2 flex-wrap">
            {alternatives.map((alt, i) => (
              <div key={i} className="flex items-center gap-1.5">
                <div
                  className={`w-6 h-6 rounded-full flex items-center justify-center border text-[10px] ${
                    satisfied
                      ? 'bg-green-500/20 border-green-500/40 text-green-300'
                      : 'bg-gray-800/50 border-gray-600/40 text-gray-500'
                  }`}
                >
                  {satisfied ? <Check className="w-3 h-3" /> : <Circle className="w-3 h-3" />}
                </div>
                <span className="text-xs text-gray-400">{alt}</span>
                {i < alternatives.length - 1 && (
                  <ArrowRight className="w-3 h-3 text-gray-600" />
                )}
              </div>
            ))}
            {/* Target medication */}
            <div className="flex items-center gap-1.5">
              <ArrowRight className="w-3 h-3 text-gray-600" />
              <div className="w-6 h-6 rounded-full flex items-center justify-center border bg-blue-500/20 border-blue-500/40">
                <ListOrdered className="w-3 h-3 text-blue-300" />
              </div>
              <span className="text-xs text-blue-300 font-medium">{medication}</span>
            </div>
          </div>
        </div>
      )}

      {nextAction && (
        <p className="text-xs text-gray-400 pt-1 border-t border-white/5">
          Next: {nextAction}
        </p>
      )}
    </div>
  );
}
