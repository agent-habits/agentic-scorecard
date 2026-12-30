import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { themeSignal, toggleTheme } from '../lib/theme';
import { AssistantDrawer } from './AssistantDrawer';
import { Dialog, ToastHost } from './Overlays';
import { NavRail, DEFAULT_NAV_GROUPS } from './NavRail';

export function Breadcrumb({ items }: { items: Array<{ label: string; href?: string }> }): JSX.Element {
  return (
    <nav class="breadcrumb" aria-label="Breadcrumb">
      {items.map((it, i) => (
        <span key={it.label} style={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
          {i > 0 && <span aria-hidden="true">/</span>}
          {it.href && i < items.length - 1 ? <a href={it.href}>{it.label}</a> : <strong>{it.label}</strong>}
        </span>
      ))}
    </nav>
  );
}

export function PageHeader({
  title,
  question,
  actions,
}: {
  title: string;
  question: string;
  actions?: preact.ComponentChildren;
}): JSX.Element {
  return (
    <header class="page-hdr">
      <div>
        <h1 class="page-title">{title}</h1>
        <p class="page-question">{question}</p>
      </div>
      {actions && <div class="page-actions">{actions}</div>}
    </header>
  );
}

export function CommandPalette({ open, onClose, onNavigate }: { open: boolean; onClose: () => void; onNavigate: (href: string) => void }): JSX.Element | null {
  const [query, setQuery] = useState('');
  const allItems = DEFAULT_NAV_GROUPS.flatMap((g) => g.items.map((it) => ({ ...it, group: g.title })));
  const q = query.trim().toLowerCase();
  const filtered = allItems.filter((it) => !q || `${it.label} ${it.group} ${it.href}`.toLowerCase().includes(q));

  return (
    <Dialog open={open} title="Search & jump" onClose={onClose}>
      <input
        class="input"
        style={{ width: '100%' }}
        type="search"
        value={query}
        autoFocus
        aria-label="Filter pages and actions"
        placeholder="Jump to Overview, Findings, Scans, Policy, Settings..."
        onInput={(e) => setQuery((e.target as HTMLInputElement).value)}
      />
      <div class="palette-list">
        {filtered.map((it) => (
          <button
            key={it.href}
            type="button"
            class="palette-item"
            onClick={() => { onNavigate(it.href); onClose(); }}
          >
            <span>{it.label}</span>
            <span class="muted" style={{ fontSize: '12px' }}>{it.group}</span>
          </button>
        ))}
        <button type="button" class="palette-item" onClick={() => { toggleTheme(); onClose(); }}>
          <span>Toggle theme ({themeSignal.value === 'console' ? 'Switch to Paper' : 'Switch to Console'})</span>
          <span class="muted" style={{ fontSize: '12px' }}>Appearance</span>
        </button>
      </div>
    </Dialog>
  );
}

export function AppShell({
  currentPath,
  crumbLabel,
  breadcrumbs,
  openFindingsCount = 0,
  scanRunning = false,
  repoNames = [],
  activeRepo,
  onSelectRepo,
  onNavigate,
  children,
}: {
  currentPath: string;
  crumbLabel?: string;
  breadcrumbs?: Array<{ label: string; href?: string }>;
  openFindingsCount?: number;
  scanRunning?: boolean;
  repoNames?: string[];
  activeRepo?: string;
  onSelectRepo?: (repo: string) => void;
  onNavigate: (href: string) => void;
  children: preact.ComponentChildren;
}): JSX.Element {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [assistantOpen, setAssistantOpen] = useState(false);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setPaletteOpen((prev) => !prev);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const shellClass = `app-shell${collapsed ? ' collapsed' : ''}${mobileOpen ? ' mobile-open' : ''}`;
  return (
    <div class={shellClass}>
      <NavRail
        currentPath={currentPath}
        collapsed={collapsed}
        openFindingsCount={openFindingsCount}
        scanRunning={scanRunning}
        repoNames={repoNames}
        activeRepo={activeRepo}
        onSelectRepo={onSelectRepo}
        onToggleCollapse={() => setCollapsed((c) => !c)}
        onNavigate={() => setMobileOpen(false)}
      />
      <div class="rail-scrim" onClick={() => setMobileOpen(false)} />
      <div class="main-col">
        <header class="topbar">
          <button type="button" class="btn sm ghost topbar-menu" onClick={() => setMobileOpen(true)} aria-label="Open navigation">☰</button>
          <Breadcrumb items={breadcrumbs ?? [{ label: 'Agentic Scorecard', href: '/' }, { label: crumbLabel ?? 'Overview' }]} />
          <div class="topbar-right">
            {scanRunning && (
              <a class="badge tone-advisory" href="/scans" aria-label="Scan running — view active scans">
                <span>Scan running</span>
              </a>
            )}
            <button type="button" class="btn sm ghost" onClick={() => setAssistantOpen(true)} title="Open the local AI Governance Assistant (toggleable context & approval-gated actions)">
              Ask AI
            </button>
            <a class="btn sm ghost" href="/help/onboarding" title="Onboarding tutorial, glossary, API docs & MCP server">
              Help
            </a>
            <button type="button" class="btn sm ghost" onClick={() => setPaletteOpen(true)} title="Open command palette (Ctrl+K)">
              <span>Search</span>
              <span class="kbd" aria-hidden="true">Ctrl+K</span>
            </button>
            <button type="button" class="btn sm ghost" onClick={toggleTheme} aria-label="Toggle Console or Paper theme">
              {themeSignal.value === 'console' ? 'Paper' : 'Console'}
            </button>
          </div>
        </header>
        <main class="content-wrap">{children}</main>
      </div>
      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} onNavigate={onNavigate} />
      <AssistantDrawer open={assistantOpen} activeRepo={activeRepo} onClose={() => setAssistantOpen(false)} />
      <ToastHost />
    </div>
  );
}
