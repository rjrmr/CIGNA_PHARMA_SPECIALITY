import { Sparkles, TrendingUp, Check } from 'lucide-react';

interface RecommendationCardProps {
  data: Record<string, unknown>;
}

export default function RecommendationCard({ data }: RecommendationCardProps) {
  const planName = (data.plan_name ?? 'Recommended Plan') as string;
  const score = (data.composite_score ?? 0) as number;
  const rationale = (data.rationale ?? '') as string;
  const annualCost = (data.total_annual_cost ?? 0) as number;
  const coverageScore = (data.coverage_score ?? 0) as number;
  const networkScore = (data.network_score ?? 0) as number;
  const mailSavings = (data.mail_order_savings ?? 0) as number;
  const highlights = (data.highlights ?? []) as string[];

  return (
    <div className="glass-card p-4 space-y-3 border-blue-500/30 bg-gradient-to-br from-blue-500/5 to-purple-500/5">
      <div className="flex items-center gap-2">
        <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
          <Sparkles className="w-4 h-4 text-white" />
        </div>
        <div>
          <h3 className="text-sm font-semibold gradient-text">AI Recommendation</h3>
          <p className="text-[10px] text-gray-500">Powered by AgentCore</p>
        </div>
      </div>

      {/* Top plan */}
      <div className="rounded-lg border border-blue-500/30 bg-blue-500/5 p-3 space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-sm font-semibold text-gray-200">{planName}</span>
          <div className="flex items-center gap-1.5">
            <TrendingUp className="w-3.5 h-3.5 text-blue-400" />
            <span className="text-sm font-bold gradient-text">{score.toFixed(1)}</span>
          </div>
        </div>

        {/* Score breakdown */}
        <div className="grid grid-cols-4 gap-2">
          <ScoreCell label="Annual Cost" value={`$${annualCost.toLocaleString()}`} />
          <ScoreCell label="Coverage" value={`${(coverageScore * 100).toFixed(0)}%`} />
          <ScoreCell label="Network" value={`${(networkScore * 100).toFixed(0)}%`} />
          <ScoreCell label="Mail Savings" value={`$${mailSavings.toFixed(0)}`} />
        </div>
      </div>

      {/* Rationale */}
      {rationale && (
        <p className="text-xs text-gray-400 leading-relaxed">{rationale}</p>
      )}

      {/* Highlights */}
      {highlights.length > 0 && (
        <div className="space-y-1">
          {highlights.map((h, i) => (
            <div key={i} className="flex items-start gap-2 text-xs text-gray-400">
              <Check className="w-3 h-3 text-green-400 shrink-0 mt-0.5" />
              <span>{h}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function ScoreCell({ label, value }: { label: string; value: string }) {
  return (
    <div className="text-center">
      <p className="text-[9px] text-gray-500">{label}</p>
      <p className="text-xs font-semibold text-gray-300">{value}</p>
    </div>
  );
}
