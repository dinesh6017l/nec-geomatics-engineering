import type { ReactNode } from 'react';

export function Notice({ children, tone = 'neutral' }: { children: ReactNode; tone?: 'neutral' | 'warning' | 'success' }) {
  return <div className={`notice notice-${tone}`} role={tone === 'warning' ? 'status' : undefined}>{children}</div>;
}

export function EmptyState({ title, children }: { title: string; children?: ReactNode }) {
  return <div className="empty-state"><h2>{title}</h2>{children && <p>{children}</p>}</div>;
}
