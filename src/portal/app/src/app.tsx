import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { LocationProvider, Route, Router, useLocation } from 'preact-iso';
import { apiClient } from './api/client';
import type { RepoListItem } from './api/types';
import { AppShell } from './components/AppShell';
import { CriterionDetailPage } from './pages/CriterionDetailPage';
import { FindingsPage } from './pages/FindingsPage';
import { GatesPage } from './pages/GatesPage';
import { HabitsPage } from './pages/HabitsPage';
import { OverviewPage } from './pages/OverviewPage';
import { PolicyPage } from './pages/PolicyPage';
import { RepoDetailPage } from './pages/RepoDetailPage';
import { AddRepoPage, ReposPage } from './pages/ReposPage';
import { ScansPage } from './pages/ScansPage';
import { SettingsPage } from './pages/SettingsPage';

function ShellRouter(): JSX.Element {
  const loc = useLocation();
  const path = loc.path || '/';
  const [openHigh, setOpenHigh] = useState(0);
  const [scanRunning, setScanRunning] = useState(false);

  useEffect(() => {
    apiClient.portfolio()
      .then((pf) => {
        const repos = (pf.repos ?? []) as unknown as RepoListItem[];
        setOpenHigh(repos.reduce((acc, r) => acc + (r.highOrCriticalFindings || 0), 0));
      })
      .catch(() => undefined);
    apiClient.scans()
      .then((sc) => setScanRunning((sc.jobs ?? []).some((j) => j.status === 'running' || j.status === 'queued')))
      .catch(() => undefined);
  }, [path]);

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
    <AppShell currentPath={path} crumbLabel={crumb} openFindingsCount={openHigh} scanRunning={scanRunning} onNavigate={(href) => loc.route(href)}>
      <Router>
        <Route path="/" component={OverviewPage} />
        <Route path="/findings/:findingId" component={({ findingId }: { findingId?: string }) => <FindingsPage findingId={findingId} />} />
        <Route path="/findings" component={() => <FindingsPage />} />
        <Route path="/repos/new" component={AddRepoPage} />
        <Route path="/repos/:repo/scorecard/:criterionId" component={({ repo, criterionId }: { repo?: string; criterionId?: string }) => <CriterionDetailPage repo={decodeURIComponent(repo ?? '')} criterionId={decodeURIComponent(criterionId ?? '')} />} />
        <Route path="/repos/:repo/scorecard" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="scorecard" />} />
        <Route path="/repos/:repo/findings" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="findings" />} />
        <Route path="/repos/:repo/components" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="components" />} />
        <Route path="/repos/:repo/history" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="history" />} />
        <Route path="/repos/:repo/config" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="config" />} />
        <Route path="/repos/:repo" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="summary" />} />
        <Route path="/repos" component={ReposPage} />
        <Route path="/scans/:scanId" component={({ scanId }: { scanId?: string }) => <ScansPage scanId={decodeURIComponent(scanId ?? '')} />} />
        <Route path="/scans" component={() => <ScansPage />} />
        <Route path="/gates/:gateId" component={({ gateId }: { gateId?: string }) => <GatesPage gateId={decodeURIComponent(gateId ?? '')} />} />
        <Route path="/gates" component={() => <GatesPage />} />
        <Route path="/policy/criteria/:criterionId" component={({ criterionId }: { criterionId?: string }) => <PolicyPage criterionId={decodeURIComponent(criterionId ?? '')} />} />
        <Route path="/policy" component={() => <PolicyPage />} />
        <Route path="/habits/:habitId" component={({ habitId }: { habitId?: string }) => <HabitsPage habitId={decodeURIComponent(habitId ?? '')} />} />
        <Route path="/habits" component={() => <HabitsPage />} />
        <Route path="/settings/:section" component={({ section }: { section?: string }) => <SettingsPage section={section} />} />
        <Route path="/settings" component={() => <SettingsPage section="providers" />} />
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
