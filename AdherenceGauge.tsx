import { Heart, TrendingUp, Lightbulb } from 'lucide-react';

interface AdherenceGaugeProps {
  data: Record<string, unknown>;
}

export default function AdherenceGauge({ data }: AdherenceGaugeProps) {
  const score = (data.score ?? 0) as number;
  const color = (data.color ?? getColor(score)) as string;
  const factors = (data.factors ?? {}) as Record<string, number>;
  const suggestions = (data.improvement_suggestions ?? []) as string[];

  const colorMap: Record<string, { ring: string; text: string; bg: string }> = {
    green: { ring: '#22c55e', text: 'text-green-400', bg: 'bg-green-500/10' },
    yellow: { ring: '#eab308', text: 'text-yellow-400', bg: 'bg-yellow-500/10' },
    red: { ring: '#ef4444', text: 'text-red-400', bg: 'bg-red-500/10' },
  };

  const c = colorMap[color] ?? colorMap.yellow;

  // SVG circular gauge
  const radius = 40;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="glass-card p-4 space-y-3">
      <div className="flex items-center gap-2">
        <Heart className="w-4 h-4 text-pink-400" />
        <h3 className="text-sm font-semibold text-gray-200">Adherence Score</h3>
      </div>

      <div className="flex items-center gap-6">
        {/* Circular gauge */}
        <div className="relative w-24 h-24 shrink-0">
          <svg className="w-24 h-24 -rotate-90" viewBox="0 0 100 100">
            <circle
              cx="50"
              cy="50"
              r={radius}
              fill="none"
              stroke="rgba(255,255,255,0.05)"
              strokeWidth="8"
            />
            <circle
              cx="50"
              cy="50"
              r={radius}
              fill="none"
              stroke={c.ring}
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              className="transition-all duration-1000"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className={`text-xl font-bold ${c.text}`}>{score}</span>
            <span className="text-[9px] text-gray-500">/ 100</span>
          </div>
        </div>

        {/* Factor breakdown */}
        {Object.keys(factors).length > 0 && (
          <div className="flex-1 space-y-1.5">
            <p className="text-[10px] text-gray-500 flex items-center gap-1">
              <TrendingUp className="w-3 h-3" /> Factors
            </p>
            {Object.entries(factors).map(([key, val]) => (
              <div key={key} className="space-y-0.5">
                <div className="flex items-center justify-between text-[10px]">
                  <span className="text-gray-400 capitalize">{key.replace(/_/g, ' ')}</span>
                  <span className="text-gray-300">{typeof val === 'number' ? val.toFixed(1) : val}</span>
                </div>
                <div className="h-1 rounded-full bg-gray-800 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-blue-500 to-purple-500 transition-all duration-700"
                    style={{ width: `${Math.min(typeof val === 'number' ? val : 0, 100)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Improvement suggestions */}
      {suggestions.length > 0 && (
        <div className="pt-2 border-t border-white/5 space-y-1">
          <p className="text-[10px] text-gray-500 flex items-center gap-1">
            <Lightbulb className="w-3 h-3 text-yellow-400" /> Suggestions
          </p>
          {suggestions.map((s, i) => (
            <p key={i} className="text-xs text-gray-400 pl-4">• {s}</p>
          ))}
        </div>
      )}
    </div>
  );
}

function getColor(score: number): string {
  if (score > 80) return 'green';
  if (score >= 60) return 'yellow';
  return 'red';
}
