import type { JSX } from 'preact';
import { CopyCommand } from './Overlays';

export function DiffView({ diff }: { diff: string }): JSX.Element {
  const lines = diff.split('\n');
  return (
    <pre class="diff-view" aria-label="Configuration diff">
      {lines.map((line, i) => {
        const cls = line.startsWith('+') && !line.startsWith('+++') ? 'diff-add' : line.startsWith('-') && !line.startsWith('---') ? 'diff-del' : '';
        return <div key={i} class={cls}>{line || ' '}</div>;
      })}
    </pre>
  );
}

export function EmptyState({
  title,
  reason,
  actionLabel,
  onAction,
  cliCommand,
}: {
  title: string;
  reason: string;
  actionLabel?: string;
  onAction?: () => void;
  cliCommand?: string;
}): JSX.Element {
  return (
    <div class="empty-state">
      <h3 style={{ margin: '0 0 6px', fontFamily: 'var(--font-serif)', fontSize: '18px' }}>{title}</h3>
      <p class="muted" style={{ margin: '0 0 16px' }}>{reason}</p>
      {actionLabel && onAction && (
        <div style={{ marginBottom: cliCommand ? '16px' : '0' }}>
          <button type="button" class="btn primary" onClick={onAction}>{actionLabel}</button>
        </div>
      )}
      {cliCommand && <div style={{ maxWidth: '540px', margin: '0 auto' }}><CopyCommand command={cliCommand} /></div>}
    </div>
  );
}

export function Skeleton({ rows = 4 }: { rows?: number }): JSX.Element {
  return (
    <div role="status" aria-busy="true" aria-label="Loading">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} class="skeleton" style={{ marginBottom: '10px', width: `${100 - (i % 3) * 12}%` }} />
      ))}
    </div>
  );
}

export function ErrorPanel({
  message,
  onRetry,
}: {
  message: string;
  onRetry?: () => void;
}): JSX.Element {
  return (
    <div class="panel error-panel" role="alert">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px' }}>
        <div>
          <strong>Unable to load data</strong>
          <div class="sec-ink" style={{ fontSize: '13px', marginTop: '4px' }}>{message}</div>
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          {onRetry && <button type="button" class="btn sm" onClick={onRetry}>Retry</button>}
          <a class="btn sm ghost" href="/settings/diagnostics">Diagnostics</a>
        </div>
      </div>
    </div>
  );
}
