import type { JSX } from 'preact';

export interface NavItem {
  href: string;
  label: string;
  icon: string;
}

export interface NavGroup {
  title: string;
  items: NavItem[];
}

export const DEFAULT_NAV_GROUPS: NavGroup[] = [
  {
    title: 'Posture',
    items: [
      { href: '/', label: 'Overview', icon: 'M2 2h5v5H2zM9 2h5v5H9zM2 9h5v5H2zM9 9h5v5H9z' },
      { href: '/findings', label: 'Findings', icon: 'M8 2L2 14h12L8 2zM8 6.5v3.5M8 12h.01' },
      { href: '/repos', label: 'Repositories', icon: 'M2 3h12v10H2zM2 6h12' },
    ],
  },
  {
    title: 'Operations',
    items: [
      { href: '/copilot', label: 'AI Copilot', icon: 'M3 4h10v7H7l-3 3v-3H3z' },
      { href: '/scans', label: 'Scans', icon: 'M8 2a6 6 0 1 0 6 6M8 4.5V8l2.5 1.5' },
      { href: '/gates', label: 'Gates', icon: 'M3 8l3 3 7-7' },
    ],
  },
  {
    title: 'Governance',
    items: [
      { href: '/policy', label: 'Policy', icon: 'M4 2h8v12H4zM6 5h4M6 8h4M6 11h2' },
      { href: '/habits', label: 'Agent Habits', icon: 'M8 2l5 3v6l-5 3-5-3V5l5-3z' },
    ],
  },
  {
    title: 'System',
    items: [
      { href: '/settings/providers', label: 'Settings', icon: 'M8 5a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM8 1v2M8 13v2M1 8h2M13 8h2' },
      { href: '/help/onboarding', label: 'Help & Docs', icon: 'M8 14A6 6 0 1 0 8 2a6 6 0 0 0 0 12zM6.5 6.2a1.7 1.7 0 1 1 2.4 1.5c-.6.3-.9.7-.9 1.4M8 11.5h.01' },
    ],
  },
];

export function buildRepoNavGroups(repo: string): NavGroup[] {
  const b = `/repos/${encodeURIComponent(repo)}`;
  return [
    {
      title: 'Posture',
      items: [
        { href: b, label: 'Overview', icon: 'M2 2h5v5H2zM9 2h5v5H9zM2 9h5v5H2zM9 9h5v5H9z' },
        { href: `${b}/scorecard`, label: 'Scorecard', icon: 'M2 12l4-4 3 3 5-6' },
        { href: `${b}/findings`, label: 'Findings', icon: 'M8 2L2 14h12L8 2zM8 6.5v3.5M8 12h.01' },
        { href: `${b}/components`, label: 'Components', icon: 'M2 3h5v5H2zM9 3h5v5H9zM2 10h12v3H2z' },
      ],
    },
    {
      title: 'Operations',
      items: [
        { href: `${b}/copilot`, label: 'AI Copilot', icon: 'M3 4h10v7H7l-3 3v-3H3z' },
        { href: `${b}/scans`, label: 'Scans', icon: 'M8 2a6 6 0 1 0 6 6M8 4.5V8l2.5 1.5' },
        { href: `${b}/gates`, label: 'Gates', icon: 'M3 8l3 3 7-7' },
        { href: `${b}/telemetry`, label: 'Telemetry', icon: 'M2 12h2V7H2zM7 12h2V4H7zM12 12h2V9h-2z' },
        { href: `${b}/history`, label: 'History', icon: 'M2 8a6 6 0 1 1 2 4.5M2 4v4h4' },
      ],
    },
    {
      title: 'Governance',
      items: [
        { href: `${b}/policy`, label: 'Policy', icon: 'M4 2h8v12H4zM6 5h4M6 8h4M6 11h2' },
        { href: `${b}/habits`, label: 'Agent Habits', icon: 'M8 2l5 3v6l-5 3-5-3V5l5-3z' },
        { href: `${b}/config`, label: 'Config', icon: 'M3 4h10M3 8h10M3 12h6' },
      ],
    },
    {
      title: 'System',
      items: [
        { href: '/settings/providers', label: 'Org Settings', icon: 'M8 5a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM8 1v2M8 13v2M1 8h2M13 8h2' },
        { href: '/help/onboarding', label: 'Help & Docs', icon: 'M8 14A6 6 0 1 0 8 2a6 6 0 0 0 0 12zM6.5 6.2a1.7 1.7 0 1 1 2.4 1.5c-.6.3-.9.7-.9 1.4M8 11.5h.01' },
      ],
    },
  ];
}

export function NavRail({
  currentPath,
  collapsed,
  scanRunning = false,
  repoNames = [],
  activeRepo,
  onSelectRepo,
  onToggleCollapse,
  onNavigate,
}: {
  currentPath: string;
  collapsed: boolean;
  openFindingsCount?: number;
  scanRunning?: boolean;
  repoNames?: string[];
  activeRepo?: string;
  onSelectRepo?: (repo: string) => void;
  onToggleCollapse: () => void;
  onNavigate: () => void;
}): JSX.Element {
  const groups = activeRepo ? buildRepoNavGroups(activeRepo) : DEFAULT_NAV_GROUPS;
  const baseRepo = activeRepo ? `/repos/${encodeURIComponent(activeRepo)}` : '';
  const isActive = (href: string) => {
    if (activeRepo && href === baseRepo) return currentPath === baseRepo || currentPath === `${baseRepo}/`;
    if (href === '/') return currentPath === '/';
    if (activeRepo) return currentPath.startsWith(href);
    return currentPath.startsWith(href.split('/').slice(0, 2).join('/'));
  };

  return (
    <aside class="nav-rail" aria-label="Primary navigation">
      <div class="rail-brand">
        <svg width="24" height="24" viewBox="0 0 64 64" role="img" aria-label="Agentic Scorecard mark">
          <polygon points="32,4 56,18 56,46 32,60 8,46 8,18" fill="none" stroke="var(--seal)" stroke-width="4" />
          <path d="M22 33l7 7 14-16" fill="none" stroke="var(--ink)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
        <div class="rail-brand-text">
          <span class="rail-brand-title">Agentic Scorecard</span>
          <span class="rail-brand-sub">{activeRepo ? 'Repository Portal' : 'Governance Console'}</span>
        </div>
      </div>

      {!collapsed && repoNames.length > 0 && onSelectRepo && (
        <div style={{ padding: '10px 12px', borderBottom: '1px solid var(--rule)' }}>
          <label for="scope-switcher" style={{ display: 'block', fontSize: '10px', letterSpacing: '0.06em', textTransform: 'uppercase', color: 'var(--ink-3)', marginBottom: '4px' }}>
            Workspace scope
          </label>
          <select
            id="scope-switcher"
            class="select"
            style={{ width: '100%', fontSize: '12px', padding: '4px 6px' }}
            value={activeRepo || ''}
            onChange={(e) => { onSelectRepo((e.target as HTMLSelectElement).value); onNavigate(); }}
          >
            <option value="">All repositories (Org)</option>
            {repoNames.map((n) => <option key={n} value={n}>{n}</option>)}
          </select>
          {activeRepo && (
            <a href="/" class="u-link" style={{ display: 'inline-block', fontSize: '11px', marginTop: '6px' }} onClick={onNavigate}>
              ← Back to Org view
            </a>
          )}
        </div>
      )}

      <nav class="rail-groups">
        {groups.map((grp) => (
          <div key={grp.title} class="rail-group">
            <div class="rail-group-label">{grp.title}</div>
            {grp.items.map((item) => (
              <a
                key={item.href}
                href={item.href}
                class={`rail-link${isActive(item.href) ? ' active' : ''}`}
                title={item.label}
                onClick={onNavigate}
              >
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d={item.icon} />
                </svg>
                <span class="rail-label">{item.label}</span>
                {item.label === 'Scans' && scanRunning && <span class="rail-dot" aria-label="Scan running" />}
              </a>
            ))}
          </div>
        ))}
      </nav>
      <div class="rail-foot">
        <span class="rail-foot-text mono">v0.4.0-alpha.1</span>
        <button type="button" class="btn sm ghost" onClick={onToggleCollapse} aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}>
          {collapsed ? '→' : '←'}
        </button>
      </div>
    </aside>
  );
}
