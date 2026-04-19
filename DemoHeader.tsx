import { ChevronDown, Cpu, Volume2, VolumeX, Sparkles } from 'lucide-react';
import { useEffect, useState } from 'react';
import type { MemberSummary } from '../types';

interface ModelInfo {
  id: string;
  name: string;
  provider: string;
  description: string;
}

interface DemoHeaderProps {
  members: MemberSummary[];
  selectedMemberId: string | null;
  onSelectMember: (id: string) => void;
  sessionId: string;
  audioEnabled: boolean;
  onToggleAudio: () => void;
}

export default function DemoHeader({
  members,
  selectedMemberId,
  onSelectMember,
  sessionId,
  audioEnabled,
  onToggleAudio,
}: DemoHeaderProps) {
  const selected = members.find((m) => m.member_id === selectedMemberId);
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [currentModel, setCurrentModel] = useState('mock:demo');

  useEffect(() => {
    fetch('/api/models')
      .then((r) => r.json())
      .then((data) => {
        setModels(data.models || []);
        setCurrentModel(data.current || 'mock:demo');
      })
      .catch(() => {
        setModels([{ id: 'mock:demo', name: 'Demo Mode', provider: 'Local', description: 'No LLM' }]);
      });
  }, []);

  const handleModelChange = async (modelId: string) => {
    try {
      const res = await fetch('/api/models/select', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model_id: modelId }),
      });
      const data = await res.json();
      if (data.success) setCurrentModel(data.current);
    } catch {
      // keep current
    }
  };

  const currentModelInfo = models.find((m) => m.id === currentModel);

  return (
    <header className="flex items-center justify-between px-6 py-3 border-b border-white/10 bg-surface-900/80 backdrop-blur-md">
      {/* Left — branding */}
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
          <Cpu className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-lg font-semibold gradient-text leading-tight">
            Intelligent Benefit Selection
          </h1>
          <p className="text-[11px] text-gray-500 leading-tight">
            Powered by AWS Bedrock AgentCore
          </p>
        </div>
      </div>

      {/* Center — member selector + model selector */}
      <div className="flex items-center gap-4">
        <div className="relative">
          <select
            value={selectedMemberId ?? ''}
            onChange={(e) => onSelectMember(e.target.value)}
            className="appearance-none glass-card px-4 py-2 pr-9 text-sm text-gray-200 bg-white/5 focus:outline-none focus:ring-1 focus:ring-blue-500/50 cursor-pointer min-w-[220px]"
          >
            <option value="" disabled className="bg-surface-900 text-gray-400">
              Select a member…
            </option>
            {members.map((m) => (
              <option
                key={m.member_id}
                value={m.member_id}
                className="bg-surface-900 text-gray-200"
              >
                {m.name} — {m.member_id}
              </option>
            ))}
          </select>
          <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
        </div>

        {selected && (
          <span className="text-xs text-gray-500">
            Plan: <span className="text-gray-300">{selected.plan_id}</span> ·{' '}
            {selected.medications.length} meds
          </span>
        )}

        {/* Model selector */}
        <div className="flex items-center gap-2">
          <div className="relative">
            <select
              value={currentModel}
              onChange={(e) => handleModelChange(e.target.value)}
              className="appearance-none glass-card px-3 py-1.5 pr-8 text-xs text-gray-200 bg-white/5 focus:outline-none focus:ring-1 focus:ring-purple-500/50 cursor-pointer min-w-[160px]"
            >
              {models.map((m) => (
                <option key={m.id} value={m.id} className="bg-surface-900 text-gray-200">
                  {m.name}
                </option>
              ))}
            </select>
            <ChevronDown className="absolute right-2 top-1/2 -translate-y-1/2 w-3 h-3 text-gray-400 pointer-events-none" />
          </div>
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-medium bg-purple-500/20 text-purple-300 border border-purple-500/30">
            <Sparkles className="w-3 h-3" />
            {currentModelInfo?.provider || 'Local'}
          </span>
        </div>
      </div>

      {/* Right — session + audio toggle */}
      <div className="flex items-center gap-4">
        <span className="text-[11px] text-gray-600 font-mono">
          {sessionId.slice(0, 12)}…
        </span>
        <button
          onClick={onToggleAudio}
          className="p-2 rounded-lg hover:bg-white/10 transition-colors text-gray-400 hover:text-gray-200"
          title={audioEnabled ? 'Mute audio feedback' : 'Enable audio feedback'}
        >
          {audioEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
        </button>
      </div>
    </header>
  );
}
