import { useState } from 'react';
import type { PipelineStepState } from '../types';
import PipelineStep from './PipelineStep';
import ExecutionDetailCard from './ExecutionDetailCard';

interface WorkflowPipelineProps {
  steps: PipelineStepState[];
}

export default function WorkflowPipeline({ steps }: WorkflowPipelineProps) {
  const [selectedStepId, setSelectedStepId] = useState<string | null>(null);
  const selectedStep = steps.find((s) => s.id === selectedStepId);

  const completedCount = steps.filter((s) => s.state === 'completed').length;
  const activeStep = steps.find((s) => s.state === 'active');

  return (
    <div className="border-b border-white/10 bg-surface-800/40 px-4 py-3 space-y-3 shadow-sm">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
          Workflow Pipeline
        </h3>
        <div className="flex items-center gap-2 text-[10px] text-gray-500">
          <span>{completedCount}/{steps.length} steps</span>
          {activeStep && (
            <span className="px-1.5 py-0.5 rounded bg-blue-500/20 text-blue-300 border border-blue-500/30 animate-pulse">
              {activeStep.name}
            </span>
          )}
        </div>
      </div>

      {/* Pipeline steps — horizontal scroll */}
      <div className="flex items-center overflow-x-auto pb-1 scrollbar-thin">
        {steps.map((step, i) => (
          <PipelineStep
            key={step.id}
            step={step}
            isLast={i === steps.length - 1}
            onClick={() => setSelectedStepId(step.id === selectedStepId ? null : step.id)}
            isSelected={step.id === selectedStepId}
          />
        ))}
      </div>

      {/* Execution detail */}
      {selectedStep?.executionDetail && (
        <ExecutionDetailCard
          detail={selectedStep.executionDetail}
          stepName={selectedStep.name}
        />
      )}
    </div>
  );
}
