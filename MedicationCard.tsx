import { Pill, ArrowRight, AlertTriangle, Shield } from 'lucide-react';

interface MedicationCardProps {
  data: Record<string, unknown>;
}

export default function MedicationCard({ data }: MedicationCardProps) {
  const drugName = (data.drug_name ?? data.medication_name ?? 'Medication') as string;
  const genericName = (data.generic_name ?? '') as string;
  const tier = (data.tier ?? 2) as number;
  const covered = data.covered !== false;
  const drugClass = (data.drug_class ?? '') as string;
  const alternatives = (data.alternatives ?? data.lower_cost_alternatives ?? []) as string[];
  const isSpecialty = data.is_specialty === true;
  const isBiosimilar = data.is_biosimilar === true;
  const priorAuth = data.prior_auth_required === true;
  const stepTherapy = data.step_therapy_required === true;

  return (
    <div className="glass-card p-4 space-y-3">
      <div className="flex items-center gap-2">
        <Pill className="w-4 h-4 text-pink-400" />
        <h3 className="text-sm font-semibold text-gray-200">{drugName}</h3>
        {genericName && genericName !== drugName && (
          <span className="text-[10px] text-gray-500">({genericName})</span>
        )}
      </div>

      <div className="flex flex-wrap gap-1.5">
        <TierBadge tier={tier} />
        {covered ? (
          <span className="text-[9px] px-1.5 py-0.5 rounded bg-green-500/20 text-green-300 border border-green-500/30">
            Covered
          </span>
        ) : (
          <span className="text-[9px] px-1.5 py-0.5 rounded bg-red-500/20 text-red-300 border border-red-500/30">
            Not Covered
          </span>
        )}
        {isSpecialty && (
          <span className="text-[9px] px-1.5 py-0.5 rounded bg-purple-500/20 text-purple-300 border border-purple-500/30">
            Specialty
          </span>
        )}
        {isBiosimilar && (
          <span className="text-[9px] px-1.5 py-0.5 rounded bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">
            Biosimilar
          </span>
        )}
        {priorAuth && (
          <span className="flex items-center gap-0.5 text-[9px] px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30">
            <Shield className="w-2.5 h-2.5" /> PA Required
          </span>
        )}
        {stepTherapy && (
          <span className="flex items-center gap-0.5 text-[9px] px-1.5 py-0.5 rounded bg-orange-500/20 text-orange-300 border border-orange-500/30">
            <AlertTriangle className="w-2.5 h-2.5" /> Step Therapy
          </span>
        )}
      </div>

      {drugClass && (
        <p className="text-[10px] text-gray-500">Class: {drugClass}</p>
      )}

      {alternatives.length > 0 && (
        <div className="pt-2 border-t border-white/5">
          <p className="text-[10px] text-gray-500 mb-1.5">Lower-cost alternatives</p>
          <div className="space-y-1">
            {alternatives.map((alt, i) => (
              <div key={i} className="flex items-center gap-1.5 text-xs text-gray-400">
                <ArrowRight className="w-3 h-3 text-green-400" />
                {typeof alt === 'string' ? alt : (alt as Record<string, unknown>).drug_name as string}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function TierBadge({ tier }: { tier: number }) {
  const colors: Record<number, string> = {
    1: 'bg-green-500/20 text-green-300 border-green-500/30',
    2: 'bg-blue-500/20 text-blue-300 border-blue-500/30',
    3: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
    4: 'bg-orange-500/20 text-orange-300 border-orange-500/30',
    5: 'bg-red-500/20 text-red-300 border-red-500/30',
  };

  return (
    <span className={`text-[9px] px-1.5 py-0.5 rounded border ${colors[tier] ?? colors[2]}`}>
      Tier {tier}
    </span>
  );
}
