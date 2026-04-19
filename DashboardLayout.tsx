import type { ReactNode } from 'react';

interface DashboardLayoutProps {
  header: ReactNode;
  sidebar: ReactNode;
  center: ReactNode;
  devPanel: ReactNode;
}

export default function DashboardLayout({
  header,
  sidebar,
  center,
  devPanel,
}: DashboardLayoutProps) {
  return (
    <div className="h-screen flex flex-col bg-surface-900 text-gray-100 overflow-hidden">
      {header}
      <div className="flex-1 grid grid-cols-[260px_1fr_320px] gap-0 overflow-hidden">
        <aside className="border-r border-white/10 overflow-y-auto p-4">
          {sidebar}
        </aside>
        <main className="overflow-y-auto flex flex-col">{center}</main>
        <aside className="border-l border-white/10 overflow-y-auto p-4">
          {devPanel}
        </aside>
      </div>
    </div>
  );
}
