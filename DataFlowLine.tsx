interface DataFlowLineProps {
  label: string;
  active: boolean;
}

export default function DataFlowLine({ label, active }: DataFlowLineProps) {
  return (
    <div className="flex items-center gap-1 px-2">
      <svg width="40" height="12" className="shrink-0">
        <line
          x1="0"
          y1="6"
          x2="40"
          y2="6"
          stroke={active ? '#60a5fa' : '#374151'}
          strokeWidth="1.5"
          strokeDasharray="4 3"
          className={active ? 'animate-flow-line' : ''}
        />
        <polygon
          points="34,2 40,6 34,10"
          fill={active ? '#60a5fa' : '#374151'}
        />
      </svg>
      {label && (
        <span className="text-[9px] text-gray-500 whitespace-nowrap">{label}</span>
      )}
    </div>
  );
}
