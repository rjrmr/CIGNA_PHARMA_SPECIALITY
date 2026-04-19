import { DollarSign, Truck, Store } from 'lucide-react';

interface CostBreakdownCardProps {
  data: Record<string, unknown>;
}

export default function CostBreakdownCard({ data }: CostBreakdownCardProps) {
  const medication = (data.medication_name ?? 'Medication') as string;
  const planName = (data.plan_name ?? '') as string;
  const copay = (data.copay ?? 0) as number;
  const coinsurance = (data.coinsurance ?? 0) as number;
  const deductible = (data.deductible_applied ?? 0) as number;
  const retailTotal = (data.total_retail_30day ?? 0) as number;
  const mailTotal = (data.total_mail_90day ?? 0) as number;
  const savings = (data.savings_vs_retail ?? 0) as number;
  const maxVal = Math.max(retailTotal, mailTotal, 1);

  return (
    <div className="glass-card p-4 space-y-3">
      <div className="flex items-center gap-2">
        <DollarSign className="w-4 h-4 text-green-400" />
        <h3 className="text-sm font-semibold text-gray-200">
          Cost Breakdown — {medication}
        </h3>
        {planName && <span className="text-[10px] text-gray-500">({planName})</span>}
      </div>

      {/* Cost items */}
      <div className="grid grid-cols-3 gap-2">
        <CostItem label="Copay" value={copay} />
        <CostItem label="Coinsurance" value={coinsurance} />
        <CostItem label="Deductible" value={deductible} />
      </div>

      {/* Retail vs Mail-Order */}
      <div className="space-y-2 pt-2 border-t border-white/5">
        <div className="space-y-1.5">
          <div className="flex items-center justify-between text-xs">
            <span className="flex items-center gap-1.5 text-gray-400">
              <Store className="w-3 h-3" /> Retail (30-day)
            </span>
            <span className="text-gray-200 font-medium">${retailTotal.toFixed(2)}</span>
          </div>
          <div className="h-2 rounded-full bg-gray-800 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-orange-500 to-orange-400 transition-all duration-700"
              style={{ width: `${(retailTotal / maxVal) * 100}%` }}
            />
          </div>
        </div>

        <div className="space-y-1.5">
          <div className="flex items-center justify-between text-xs">
            <span className="flex items-center gap-1.5 text-gray-400">
              <Truck className="w-3 h-3" /> Mail-Order (90-day)
            </span>
            <span className="text-gray-200 font-medium">${mailTotal.toFixed(2)}</span>
          </div>
          <div className="h-2 rounded-full bg-gray-800 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-green-500 to-emerald-400 transition-all duration-700"
              style={{ width: `${(mailTotal / maxVal) * 100}%` }}
            />
          </div>
        </div>

        {savings > 0 && (
          <div className="text-xs text-green-400 text-right font-medium">
            Save ${savings.toFixed(2)} with mail-order
          </div>
        )}
      </div>
    </div>
  );
}

function CostItem({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg bg-white/[0.03] border border-white/5 p-2 text-center">
      <p className="text-[10px] text-gray-500">{label}</p>
      <p className="text-sm font-semibold text-gray-200">${value.toFixed(2)}</p>
    </div>
  );
}
