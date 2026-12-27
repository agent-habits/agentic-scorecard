import type { JSX } from 'preact';

export interface NavItem {
  href: string;
  label: string;
  icon: string;
  badge?: number;
  running?: boolean;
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
    ],
  },
];

export function NavRail({
  currentPath,
  collapsed,
  openFindingsCount = 0,
  scanRunning = false,
  onToggleCollapse,
  onNavigate,
}: {
  currentPath: string;
  collapsed: boolean;
  openFindingsCount?: number;
  scanRunning?: boolean;
  onToggleCollapse: () => void;
  onNavigate: () => void;
}): JSX.Element {
  const isActive = (href: string) => (href === '/' ? currentPath === '/' : currentPath.startsWith(href.split('/').slice(0, 2).join('/')));
  return (
    <aside class="nav-rail" aria-label="Primary navigation">
      <div class="rail-brand">
        <svg width="24" height="24" viewBox="0 0 64 64" role="img" aria-label="Agentic Scorecard mark">
          <polygon points="32,4 56,18 56,46 32,60 8,46 8,18" fill="none" stroke="var(--seal)" stroke-width="4" />
          <path d="M22 33l7 7 14-16" fill="none" stroke="var(--ink)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
        <div class="rail-brand-text">
          <span class="rail-brand-title">Agentic Scorecard</span>
          <span class="rail-brand-sub">Governance Console</span>
        </div>
      </div>
      <nav class="rail-groups">
        {DEFAULT_NAV_GROUPS.map((grp) => (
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
                {item.href === '/findings' && openFindingsCount > 0 && <span class="rail-count">{openFindingsCount}</span>}
                {item.href === '/scans' && scanRunning && <span class="rail-dot" aria-label="Scan running" />}
              </a>
            ))}
          </div>
        ))}
      </nav>
      <div class="rail-foot">
        <span class="rail-foot-text mono">v0.1.0-alpha.1</span>
        <button type="button" class="btn sm ghost" onClick={onToggleCollapse} aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}>
          {collapsed ? '→' : '←'}
        </button>
      </div>
    </aside>
  );
}
