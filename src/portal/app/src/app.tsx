import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { LocationProvider, Route, Router, useLocation } from 'preact-iso';
import { apiClient } from './api/client';
import type { RepoListItem } from './api/types';
import { AppShell } from './components/AppShell';
import { ComponentDetailPage, type ComponentTabKey } from './pages/ComponentDetailPage';
import { CopilotPage } from './pages/CopilotPage';
import { CriterionDetailPage } from './pages/CriterionDetailPage';
import { FindingsPage } from './pages/FindingsPage';
import { GatesPage } from './pages/GatesPage';
import { HabitsPage } from './pages/HabitsPage';
import { HelpDocsPage } from './pages/HelpDocsPage';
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
  const [repoNames, setRepoNames] = useState<string[]>([]);

  useEffect(() => {
    apiClient.portfolio()
      .then((pf) => {
        const repos = (pf.repos ?? []) as unknown as RepoListItem[];
        setOpenHigh(repos.reduce((acc, r) => acc + (r.highOrCriticalFindings || 0), 0));
        setRepoNames(repos.map((r) => r.repoName).sort((a, b) => a.localeCompare(b)));
      })
      .catch(() => undefined);
    apiClient.scans()
      .then((sc) => setScanRunning((sc.jobs ?? []).some((j) => j.status === 'running' || j.status === 'queued')))
      .catch(() => undefined);
  }, [path]);

  const segs = path.split('/').filter(Boolean).map((s) => decodeURIComponent(s));
  const breadcrumbs: Array<{ label: string; href?: string }> = [{ label: 'Agentic Scorecard', href: '/' }];
  if (segs.length === 0) {
    breadcrumbs.push({ label: 'Overview' });
  } else if (segs[0] === 'repos') {
    breadcrumbs.push({ label: 'Repositories', href: segs.length > 1 ? '/repos' : undefined });
    if (segs[1] === 'new') breadcrumbs.push({ label: 'Add repository' });
    else if (segs[1]) {
      breadcrumbs.push({ label: segs[1], href: segs.length > 2 ? `/repos/${encodeURIComponent(segs[1])}` : undefined });
      if (segs[2] === 'components' && segs[3]) {
        breadcrumbs.push({ label: 'Components', href: `/repos/${encodeURIComponent(segs[1])}/components` });
        breadcrumbs.push({ label: segs[3], href: segs[4] ? `/repos/${encodeURIComponent(segs[1])}/components/${encodeURIComponent(segs[3])}` : undefined });
        if (segs[4]) breadcrumbs.push({ label: segs[4].replace(/\b\w/g, (c) => c.toUpperCase()) });
      } else if (segs[2]) breadcrumbs.push({ label: segs[3] ? segs[3] : segs[2].replace(/\b\w/g, (c) => c.toUpperCase()) });
    }
  } else if (segs[0] === 'findings') {
    breadcrumbs.push({ label: 'Findings', href: segs.length > 1 ? '/findings' : undefined });
    if (segs[1]) breadcrumbs.push({ label: segs[1] });
  } else if (segs[0] === 'copilot') {
    breadcrumbs.push({ label: 'AI Copilot' });
  } else if (segs[0] === 'scans') {
    breadcrumbs.push({ label: 'Scans', href: segs.length > 1 ? '/scans' : undefined });
    if (segs[1]) breadcrumbs.push({ label: segs[1] });
  } else if (segs[0] === 'gates') {
    breadcrumbs.push({ label: 'Gates', href: segs.length > 1 ? '/gates' : undefined });
    if (segs[1]) breadcrumbs.push({ label: segs[1] });
  } else if (segs[0] === 'policy') {
    breadcrumbs.push({ label: 'Policy', href: segs.length > 1 ? '/policy' : undefined });
    if (segs[1] === 'custom' && segs[2]) breadcrumbs.push({ label: segs[2] });
    else if (segs[2]) breadcrumbs.push({ label: segs[2] });
  } else if (segs[0] === 'habits') {
    breadcrumbs.push({ label: 'Agent Habits', href: segs.length > 1 ? '/habits' : undefined });
    if (segs[1]) breadcrumbs.push({ label: segs[1] });
  } else if (segs[0] === 'settings') {
    breadcrumbs.push({ label: 'Settings', href: segs.length > 1 ? '/settings' : undefined });
    if (segs[1]) breadcrumbs.push({ label: segs[1].replace(/\b\w/g, (c) => c.toUpperCase()) });
  } else if (segs[0] === 'help') {
    breadcrumbs.push({ label: 'Help & Docs', href: segs.length > 1 ? '/help' : undefined });
    if (segs[1]) breadcrumbs.push({ label: segs[1].replace(/\b\w/g, (c) => c.toUpperCase()) });
  } else {
    breadcrumbs.push({ label: 'Overview' });
  }

  const activeRepo = segs[0] === 'repos' && segs[1] && segs[1] !== 'new' ? segs[1] : undefined;
  const onSelectRepo = (targetRepo: string) => {
    if (!targetRepo) {
      if (segs[2] === 'copilot') loc.route('/copilot');
      else if (segs[2] === 'policy') loc.route('/policy');
      else if (segs[2] === 'habits') loc.route('/habits');
      else if (segs[2] === 'findings') loc.route('/findings');
      else if (segs[2] === 'scans') loc.route('/scans');
      else if (segs[2] === 'gates') loc.route('/gates');
      else loc.route('/');
      return;
    }
    const enc = encodeURIComponent(targetRepo);
    if (path.startsWith('/copilot')) loc.route(`/repos/${enc}/copilot`);
    else if (path.startsWith('/policy')) loc.route(`/repos/${enc}/policy`);
    else if (path.startsWith('/habits')) loc.route(`/repos/${enc}/habits`);
    else if (path.startsWith('/findings')) loc.route(`/repos/${enc}/findings`);
    else if (path.startsWith('/scans')) loc.route(`/repos/${enc}/scans`);
    else if (path.startsWith('/gates')) loc.route(`/repos/${enc}/gates`);
    else if (activeRepo && segs[2]) loc.route(`/repos/${enc}/${segs[2]}`);
    else loc.route(`/repos/${enc}`);
  };

  return (
    <AppShell currentPath={path} breadcrumbs={breadcrumbs} openFindingsCount={openHigh} scanRunning={scanRunning} repoNames={repoNames} activeRepo={activeRepo} onSelectRepo={onSelectRepo} onNavigate={(href) => loc.route(href)}>
      <Router>
        <Route path="/" component={OverviewPage} />
        <Route path="/findings/:findingId" component={({ findingId }: { findingId?: string }) => <FindingsPage findingId={findingId} />} />
        <Route path="/findings" component={() => <FindingsPage />} />
        <Route path="/repos/new" component={AddRepoPage} />
        <Route path="/repos/:repo/scorecard/:criterionId" component={({ repo, criterionId }: { repo?: string; criterionId?: string }) => <CriterionDetailPage repo={decodeURIComponent(repo ?? '')} criterionId={decodeURIComponent(criterionId ?? '')} />} />
        <Route path="/repos/:repo/scorecard" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="scorecard" />} />
        <Route path="/repos/:repo/findings" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="findings" />} />
        <Route path="/repos/:repo/components/:compId/:tab" component={({ repo, compId, tab }: { repo?: string; compId?: string; tab?: string }) => <ComponentDetailPage repo={decodeURIComponent(repo ?? '')} compId={decodeURIComponent(compId ?? '')} tab={(tab as ComponentTabKey) || 'summary'} />} />
        <Route path="/repos/:repo/components/:compId" component={({ repo, compId }: { repo?: string; compId?: string }) => <ComponentDetailPage repo={decodeURIComponent(repo ?? '')} compId={decodeURIComponent(compId ?? '')} tab="summary" />} />
        <Route path="/repos/:repo/components" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="components" />} />
        <Route path="/repos/:repo/history" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="history" />} />
        <Route path="/repos/:repo/telemetry" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="telemetry" />} />
        <Route path="/repos/:repo/policy/disciplines/:disciplineId" component={({ repo, disciplineId }: { repo?: string; disciplineId?: string }) => <PolicyPage repoScope={decodeURIComponent(repo ?? '')} disciplineId={decodeURIComponent(disciplineId ?? '')} />} />
        <Route path="/repos/:repo/policy/domains/:domainId" component={({ repo, domainId }: { repo?: string; domainId?: string }) => <PolicyPage repoScope={decodeURIComponent(repo ?? '')} domainId={decodeURIComponent(domainId ?? '')} />} />
        <Route path="/repos/:repo/policy/criteria/:criterionId" component={({ repo, criterionId }: { repo?: string; criterionId?: string }) => <PolicyPage repoScope={decodeURIComponent(repo ?? '')} criterionId={decodeURIComponent(criterionId ?? '')} />} />
        <Route path="/repos/:repo/policy" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="policy" />} />
        <Route path="/repos/:repo/habits" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="habits" />} />
        <Route path="/repos/:repo/copilot" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="copilot" />} />
        <Route path="/repos/:repo/scans" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="scans" />} />
        <Route path="/repos/:repo/gates" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="gates" />} />
        <Route path="/repos/:repo/config" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="config" />} />
        <Route path="/repos/:repo" component={({ repo }: { repo?: string }) => <RepoDetailPage repo={decodeURIComponent(repo ?? '')} tab="summary" />} />
        <Route path="/repos" component={ReposPage} />
        <Route path="/copilot" component={() => <CopilotPage />} />
        <Route path="/scans/:scanId" component={({ scanId }: { scanId?: string }) => <ScansPage scanId={decodeURIComponent(scanId ?? '')} />} />
        <Route path="/scans" component={() => <ScansPage />} />
        <Route path="/gates/:gateId" component={({ gateId }: { gateId?: string }) => <GatesPage gateId={decodeURIComponent(gateId ?? '')} />} />
        <Route path="/gates" component={() => <GatesPage />} />
        <Route path="/policy/disciplines/:disciplineId" component={({ disciplineId }: { disciplineId?: string }) => <PolicyPage disciplineId={decodeURIComponent(disciplineId ?? '')} />} />
        <Route path="/policy/domains/:domainId" component={({ domainId }: { domainId?: string }) => <PolicyPage domainId={decodeURIComponent(domainId ?? '')} />} />
        <Route path="/policy/custom/:policyId" component={({ policyId }: { policyId?: string }) => <PolicyPage customPolicyId={decodeURIComponent(policyId ?? '')} />} />
        <Route path="/policy/criteria/:criterionId" component={({ criterionId }: { criterionId?: string }) => <PolicyPage criterionId={decodeURIComponent(criterionId ?? '')} />} />
        <Route path="/policy" component={() => <PolicyPage />} />
        <Route path="/habits/:habitId" component={({ habitId }: { habitId?: string }) => <HabitsPage habitId={decodeURIComponent(habitId ?? '')} />} />
        <Route path="/habits" component={() => <HabitsPage />} />
        <Route path="/settings/:section" component={({ section }: { section?: string }) => <SettingsPage section={section} />} />
        <Route path="/settings" component={() => <SettingsPage section="providers" />} />
        <Route path="/help/:tab" component={({ tab }: { tab?: string }) => <HelpDocsPage tab={tab} />} />
        <Route path="/help" component={() => <HelpDocsPage tab="onboarding" />} />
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
