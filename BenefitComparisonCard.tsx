import { Trophy, Shield, ListOrdered, Truck } from 'lucide-react';

interface PlanEntry {
  plan_id: string;
  plan_name: string;
  rank: number;
  composite_score: number;
  total_annual_cost: number;
  tier: number;
  prior_auth_required: boolean;
  step_therapy_required: boolean;
  mail_order_savings: number;
  network_pharmacy_count?: number;
  savings_program_eligible?: boolean;
}

interface BenefitComparisonCardProps {
  data: Record<string, unknown>;
}

export default function BenefitComparisonCard({ data }: BenefitComparisonCardProps) {
  const plans = (data.plans ?? []) as PlanEntry[];
  const medication = (data.medication_name ?? 'Medication') as string;

  if (plans.length === 0) return null;

  const maxCost = Math.max(...plans.map((p) => p.total_annual_cost), 1);

  return (
    <div className="glass-card p-4 space-y-3">
      <div className="flex items-center gap-2">
        <Trophy className="w-4 h-4 text-yellow-400" />
        <h3 className="text-sm font-semibold text-gray-200">
          Benefit Comparison — {medication}
        </h3>
      </div>

      <div className="space-y-2">
        {plans.map((plan) => {
          const costPct = (plan.total_annual_cost / maxCost) * 100;
          const isTop = plan.rank === 1;

          return (
            <div
              key={plan.plan_id}
              className={`rounded-lg border p-3 space-y-2 transition-all ${
                isTop
                  ? 'border-yellow-500/40 bg-yellow-500/5'
                  : 'border-white/5 bg-white/[0.02]'
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  {isTop && (
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-yellow-500/20 text-yellow-300 border border-yellow-500/30 font-medium">
                      #1
                    </span>
                  )}
                  <span className="text-xs font-medium text-gray-200">{plan.plan_name}</span>
                  <TierBadge tier={plan.tier} />
                </div>
                <span className="text-xs font-semibold text-gray-300">
                  ${plan.total_annual_cost.toLocaleString()}/yr
                </span>
              </div>

              {/* Cost bar */}
              <div className="h-1.5 rounded-full bg-gray-800 overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all duration-700 ${
                    isTop
                      ? 'bg-gradient-to-r from-green-500 to-emerald-400'
                      : 'bg-gradient-to-r from-blue-500 to-blue-400'
                  }`}
                  style={{ width: `${costPct}%` }}
                />
              </div>

              {/* Indicators */}
              <div className="flex items-center gap-3 text-[10px] text-gray-500">
                <span className="flex items-center gap-1">
                  Score: <span className="text-gray-300">{plan.composite_score.toFixed(1)}</span>
                </span>
                {plan.prior_auth_required && (
                  <span className="flex items-center gap-0.5 text-amber-400">
                    <Shield className="w-2.5 h-2.5" /> PA
                  </span>
                )}
                {plan.step_therapy_required && (
                  <span className="flex items-center gap-0.5 text-orange-400">
                    <ListOrdered className="w-2.5 h-2.5" /> ST
                  </span>
                )}
                {plan.mail_order_savings > 0 && (
                  <span className="flex items-center gap-0.5 text-green-400">
                    <Truck className="w-2.5 h-2.5" /> Save ${plan.mail_order_savings.toFixed(0)}
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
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
  const labels: Record<number, string> = {
    1: 'T1 Pref Generic',
    2: 'T2 Generic',
    3: 'T3 Pref Brand',
    4: 'T4 Brand',
    5: 'T5 Specialty',
  };

  return (
    <span className={`text-[9px] px-1.5 py-0.5 rounded border ${colors[tier] ?? colors[2]}`}>
      {labels[tier] ?? `Tier ${tier}`}
    </span>
  );
}
