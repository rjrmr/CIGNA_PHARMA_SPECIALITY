import { Shield, FileText, History, Heart, ArrowRight, CheckCircle2, AlertTriangle, Building2 } from 'lucide-react';

interface BenefitPathwayCardProps {
  data: Record<string, unknown>;
}

export default function BenefitPathwayCard({ data }: BenefitPathwayCardProps) {
  const medication = (data.medication ?? '') as string;
  const pathway = (data.pathway ?? {}) as Record<string, unknown>;
  const insurance = (data.insurance ?? {}) as Record<string, unknown>;
  const sops = (data.sops ?? {}) as Record<string, unknown>;
  const historical = (data.historical ?? {}) as Record<string, unknown>;
  const assistance = (data.assistance ?? {}) as Record<string, unknown>;

  const recommendedPathway = (pathway.recommended_pathway ?? 'pharmacy') as string;
  const confidence = (pathway.confidence ?? 'unknown') as string;
  const reasoning = (pathway.reasoning ?? '') as string;
  const payers = (insurance.payers ?? []) as Array<Record<string, string>>;
  const sopList = (sops.sops ?? []) as Array<Record<string, unknown>>;
  const cases = (historical.cases ?? []) as Array<Record<string, unknown>>;
  const caseCount = (historical.case_count ?? 0) as number;
  const approvalRate = (historical.approval_rate_pct ?? 0) as number;
  const avgDays = (historical.avg_days_to_approval ?? 0) as number;
  const programs = (assistance.programs ?? []) as Array<Record<string, unknown>>;

  return (
    <div className="glass-card p-5 space-y-4 border-purple-500/30 bg-gradient-to-br from-purple-500/5 to-blue-500/5">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500 to-blue-600 flex items-center justify-center">
          <Building2 className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="text-sm font-semibold text-gray-100">Benefit Pathway Determination</h3>
          <p className="text-[11px] text-gray-500">{medication} — Specialty Workflow</p>
        </div>
      </div>

      {/* Pathway Recommendation — Hero Section */}
      <div className={`rounded-lg p-4 border ${
        recommendedPathway === 'pharmacy' 
          ? 'border-blue-500/40 bg-blue-500/10' 
          : 'border-amber-500/40 bg-amber-500/10'
      }`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Shield className={`w-5 h-5 ${recommendedPathway === 'pharmacy' ? 'text-blue-400' : 'text-amber-400'}`} />
            <span className="text-sm font-semibold text-gray-100">
              {recommendedPathway === 'pharmacy' ? '💊 Pharmacy Benefit' : '🏥 Medical Benefit'}
            </span>
          </div>
          <span className={`text-[10px] px-2 py-0.5 rounded-full font-medium ${
            confidence === 'high' 
              ? 'bg-green-500/20 text-green-300 border border-green-500/30' 
              : 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/30'
          }`}>
            {confidence.toUpperCase()} CONFIDENCE
          </span>
        </div>
        <p className="text-xs text-gray-400 mt-2">{reasoning}</p>
      </div>

      {/* 4-Column Decision Grid */}
      <div className="grid grid-cols-2 gap-3">
        {/* Insurance Discovery */}
        <div className="rounded-lg bg-white/[0.03] border border-white/10 p-3 space-y-2">
          <div className="flex items-center gap-1.5">
            <Shield className="w-3.5 h-3.5 text-blue-400" />
            <span className="text-[11px] font-semibold text-gray-300">Insurance Discovery</span>
          </div>
          {payers.length > 0 ? (
            <div className="space-y-1">
              {payers.map((p, i) => (
                <div key={i} className="flex items-center gap-2 text-[10px]">
                  <span className={`px-1.5 py-0.5 rounded ${
                    p.rank === 'primary' ? 'bg-blue-500/20 text-blue-300' : 'bg-gray-500/20 text-gray-400'
                  }`}>
                    {p.rank}
                  </span>
                  <span className="text-gray-300">{p.payer_name}</span>
                  <span className={`ml-auto px-1.5 py-0.5 rounded text-[9px] ${
                    p.benefit_type === 'pharmacy' ? 'bg-blue-500/15 text-blue-300' : 'bg-amber-500/15 text-amber-300'
                  }`}>
                    {p.benefit_type}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-[10px] text-gray-500">No insurance data</p>
          )}
        </div>

        {/* Historical Cases */}
        <div className="rounded-lg bg-white/[0.03] border border-white/10 p-3 space-y-2">
          <div className="flex items-center gap-1.5">
            <History className="w-3.5 h-3.5 text-purple-400" />
            <span className="text-[11px] font-semibold text-gray-300">Historical Cases</span>
          </div>
          {caseCount > 0 ? (
            <div className="space-y-1.5">
              <div className="flex items-center justify-between text-[10px]">
                <span className="text-gray-400">Cases found:</span>
                <span className="text-gray-200 font-medium">{caseCount}</span>
              </div>
              <div className="flex items-center justify-between text-[10px]">
                <span className="text-gray-400">Approval rate:</span>
                <span className="text-green-300 font-medium">{approvalRate}%</span>
              </div>
              <div className="flex items-center justify-between text-[10px]">
                <span className="text-gray-400">Avg days:</span>
                <span className="text-gray-200 font-medium">{avgDays} days</span>
              </div>
            </div>
          ) : (
            <p className="text-[10px] text-gray-500">No historical data</p>
          )}
        </div>

        {/* SOP Guidance */}
        <div className="rounded-lg bg-white/[0.03] border border-white/10 p-3 space-y-2">
          <div className="flex items-center gap-1.5">
            <FileText className="w-3.5 h-3.5 text-green-400" />
            <span className="text-[11px] font-semibold text-gray-300">SOP Guidance</span>
          </div>
          {sopList.length > 0 ? (
            <div className="space-y-1">
              {sopList.slice(0, 2).map((s, i) => (
                <div key={i} className="text-[10px]">
                  <span className="text-gray-300 font-medium">{s.sop_id as string}</span>
                  <p className="text-gray-500 truncate">{s.title as string}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-[10px] text-gray-500">No SOPs found</p>
          )}
        </div>

        {/* Assistance Programs */}
        <div className="rounded-lg bg-white/[0.03] border border-white/10 p-3 space-y-2">
          <div className="flex items-center gap-1.5">
            <Heart className="w-3.5 h-3.5 text-pink-400" />
            <span className="text-[11px] font-semibold text-gray-300">Assistance Programs</span>
          </div>
          {programs.length > 0 ? (
            <div className="space-y-1">
              {programs.slice(0, 2).map((p, i) => (
                <div key={i} className="text-[10px]">
                  <span className="text-gray-300 font-medium">{p.program_name as string}</span>
                  <p className="text-green-400">{p.copay_reduction as string}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-[10px] text-gray-500">No programs found</p>
          )}
        </div>
      </div>

      {/* Next Steps */}
      <div className="rounded-lg bg-white/[0.03] border border-white/10 p-3">
        <div className="flex items-center gap-1.5 mb-2">
          <ArrowRight className="w-3.5 h-3.5 text-blue-400" />
          <span className="text-[11px] font-semibold text-gray-300">Recommended Next Steps</span>
        </div>
        <div className="space-y-1.5">
          <div className="flex items-start gap-2 text-[10px]">
            <CheckCircle2 className="w-3 h-3 text-green-400 shrink-0 mt-0.5" />
            <span className="text-gray-400">Route to <strong className="text-gray-200">{recommendedPathway}</strong> benefit pathway</span>
          </div>
          {sopList.length > 0 && (
            <div className="flex items-start gap-2 text-[10px]">
              <CheckCircle2 className="w-3 h-3 text-green-400 shrink-0 mt-0.5" />
              <span className="text-gray-400">Follow <strong className="text-gray-200">{(sopList[0].sop_id as string)}</strong> for PA submission</span>
            </div>
          )}
          {programs.length > 0 && (
            <div className="flex items-start gap-2 text-[10px]">
              <CheckCircle2 className="w-3 h-3 text-green-400 shrink-0 mt-0.5" />
              <span className="text-gray-400">Enroll in <strong className="text-gray-200">{programs[0].program_name as string}</strong> for copay reduction</span>
            </div>
          )}
          {caseCount > 0 && (
            <div className="flex items-start gap-2 text-[10px]">
              <AlertTriangle className="w-3 h-3 text-yellow-400 shrink-0 mt-0.5" />
              <span className="text-gray-400">Expected approval: <strong className="text-gray-200">~{avgDays} days</strong> based on {caseCount} similar cases</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
