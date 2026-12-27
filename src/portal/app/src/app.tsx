import type { JSX } from 'preact';
import { LocationProvider, Route, Router, useLocation } from 'preact-iso';
import { AppShell } from './components/AppShell';
import { OverviewPage, SectionPlaceholder } from './pages/OverviewPage';

function ShellRouter(): JSX.Element {
  const loc = useLocation();
  const path = loc.path || '/';
  const crumb =
    path === '/' ? 'Overview'
      : path.startsWith('/findings') ? 'Findings'
        : path.startsWith('/repos') ? 'Repositories'
          : path.startsWith('/scans') ? 'Scans'
            : path.startsWith('/gates') ? 'Gates'
              : path.startsWith('/policy') ? 'Policy'
                : path.startsWith('/habits') ? 'Agent Habits'
                  : path.startsWith('/settings') ? 'Settings'
                    : 'Overview';

  return (
    <AppShell currentPath={path} crumbLabel={crumb} onNavigate={(href) => loc.route(href)}>
      <Router>
        <Route path="/" component={OverviewPage} />
        <Route path="/findings" component={() => <SectionPlaceholder title="Findings" question="What should I fix next?" note="Full faceted findings queue with bulk export and triage actions connects to /api/v1/findings." />} />
        <Route path="/repos" component={() => <SectionPlaceholder title="Repositories" question="Which repos am I tracking, and how healthy is each?" note="Tracked repositories directory connected to /api/v1/repos." />} />
        <Route path="/repos/new" component={() => <SectionPlaceholder title="Add repository" question="Which local directory should be tracked?" note="Register a repository path and preview detected project configuration." />} />
        <Route path="/repos/:repo" component={() => <SectionPlaceholder title="Repository" question="How healthy is this repository?" note="Six-tab repository scorecard, findings, components, history, and config workbench." />} />
        <Route path="/scans" component={() => <SectionPlaceholder title="Scans" question="What ran, what is running, and how did it go?" note="Scan launcher and live Server-Sent Events timeline connected to /api/v1/scans." />} />
        <Route path="/gates" component={() => <SectionPlaceholder title="Gates" question="Did this change regress?" note="PR gate console with live-vs-saved separation connected to /api/v1/gates." />} />
        <Route path="/policy" component={() => <SectionPlaceholder title="Policy" question="What rules apply, and how are they tuned?" note="Hierarchical 21-discipline / 169-criterion catalog connected to /api/v1/policy/catalog." />} />
        <Route path="/habits" component={() => <SectionPlaceholder title="Agent Habits" question="How well do my repos practise the seven habits?" note="Seven Habits matrix connected to /api/v1/habits." />} />
        <Route path="/settings/:section" component={() => <SectionPlaceholder title="Settings" question="How are providers, workspaces, and exports configured?" note="Providers, workspaces, integrations, offline ZIP exports, and diagnostics." />} />
        <Route default component={OverviewPage} />
      </Router>
    </AppShell>
  );
}

export function App(): JSX.Element {
  return (
    <LocationProvider>
      <ShellRouter />
    </LocationProvider>
  );
}
