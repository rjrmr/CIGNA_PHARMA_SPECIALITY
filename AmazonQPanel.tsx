import { useState, useCallback } from 'react';
import { ChevronDown, ChevronUp, Search, Sparkles, BarChart3, Database } from 'lucide-react';

interface QResult {
  query: string;
  visualization: 'bar_chart' | 'metrics';
  title: string;
  data: { label: string; value: number }[];
  insight: string;
  source: string;
}

const EXAMPLE_QUERIES = [
  "What's the average copay across all plans?",
  "Which members have the highest medication costs?",
  "Show me step therapy compliance rates",
  "What's the formulary tier distribution?",
  "Show pharmacy network by type",
  "Drug interaction severity breakdown",
];

export default function AmazonQPanel() {
  const [isExpanded, setIsExpanded] = useState(false);
  const [query, setQuery] = useState('');
  const [result, setResult] = useState<QResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleQuery = useCallback(async (q: string) => {
    const queryText = q || query;
    if (!queryText.trim()) return;
    setQuery(queryText);
    setIsLoading(true);
    try {
      const res = await fetch('/api/quicksight-q', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: queryText }),
      });
      const data = await res.json();
      setResult(data);
    } catch {
      setResult({
        query: queryText,
        visualization: 'metrics',
        title: 'Connection Error',
        data: [],
        insight: 'Could not connect to the backend. Make sure the server is running.',
        source: 'error',
      });
    } finally {
      setIsLoading(false);
    }
  }, [query]);

  const maxValue = result?.data ? Math.max(...result.data.map((d) => d.value), 1) : 1;

  return (
    <div className="border-t border-white/10 bg-surface-900/60">
      {/* Toggle bar */}
      <button
        onClick={() => setIsExpanded((v) => !v)}
        className="w-full flex items-center justify-between px-6 py-2.5 hover:bg-white/5 transition-colors"
      >
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded bg-gradient-to-br from-orange-400 to-amber-500 flex items-center justify-center">
            <span className="text-white text-xs font-bold">Q</span>
          </div>
          <span className="text-sm font-medium text-gray-300">Amazon Q in QuickSight</span>
          <span className="text-[10px] px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30">
            Simulated
          </span>
        </div>
        {isExpanded ? (
          <ChevronDown className="w-4 h-4 text-gray-500" />
        ) : (
          <ChevronUp className="w-4 h-4 text-gray-500" />
        )}
      </button>

      {/* Expanded panel */}
      {isExpanded && (
        <div className="px-6 pb-4 space-y-3">
          {/* Search input */}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleQuery('')}
              placeholder="Ask a question about your pharmacy benefit data…"
              className="w-full pl-10 pr-4 py-2.5 rounded-lg bg-white/5 border border-white/10 text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-amber-500/50 focus:border-amber-500/30"
            />
          </div>

          {/* Example queries */}
          <div className="flex flex-wrap gap-1.5">
            {EXAMPLE_QUERIES.map((eq) => (
              <button
                key={eq}
                onClick={() => handleQuery(eq)}
                className="text-[11px] px-2.5 py-1 rounded-full bg-white/5 text-gray-400 hover:bg-amber-500/10 hover:text-amber-300 transition-colors border border-white/5 hover:border-amber-500/20"
              >
                {eq}
              </button>
            ))}
          </div>

          {/* Loading */}
          {isLoading && (
            <div className="flex items-center gap-2 py-4 justify-center">
              <Sparkles className="w-4 h-4 text-amber-400 animate-pulse" />
              <span className="text-sm text-gray-400">Querying pharmacy data…</span>
            </div>
          )}

          {/* Results */}
          {result && !isLoading && (
            <div className="rounded-lg bg-white/[0.03] border border-white/10 p-4 space-y-3">
              <div className="flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-amber-400" />
                <h3 className="text-sm font-medium text-gray-200">{result.title}</h3>
              </div>

              {/* Bar chart visualization */}
              {result.visualization === 'bar_chart' && result.data.length > 0 && (
                <div className="space-y-2">
                  {result.data.map((d) => (
                    <div key={d.label} className="flex items-center gap-3">
                      <span className="text-xs text-gray-400 w-32 truncate text-right">{d.label}</span>
                      <div className="flex-1 h-5 bg-white/5 rounded overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-amber-500/60 to-orange-500/60 rounded transition-all duration-500"
                          style={{ width: `${(d.value / maxValue) * 100}%` }}
                        />
                      </div>
                      <span className="text-xs text-gray-300 w-16 text-right font-mono">
                        {typeof d.value === 'number' && d.value % 1 !== 0 ? `$${d.value}` : d.value}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              {/* Metrics visualization */}
              {result.visualization === 'metrics' && result.data.length > 0 && (
                <div className="grid grid-cols-3 gap-2">
                  {result.data.map((d) => (
                    <div key={d.label} className="rounded-lg bg-white/5 p-3 text-center">
                      <div className="text-lg font-semibold text-amber-300">{d.value}</div>
                      <div className="text-[10px] text-gray-500 mt-0.5">{d.label}</div>
                    </div>
                  ))}
                </div>
              )}

              {/* Insight */}
              <p className="text-xs text-gray-400 leading-relaxed">{result.insight}</p>

              {/* Source badge */}
              <div className="flex items-center gap-1.5 pt-1">
                <Database className="w-3 h-3 text-gray-600" />
                <span className="text-[10px] text-gray-600">{result.source}</span>
              </div>
            </div>
          )}

          {/* Footer note */}
          <p className="text-[10px] text-gray-600 leading-relaxed">
            In production, AgentCore Gateway exposes pharmacy tools as MCP endpoints that Amazon Q can query via QuickSight datasets.
          </p>
        </div>
      )}
    </div>
  );
}
