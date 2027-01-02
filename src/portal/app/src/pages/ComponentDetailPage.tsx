import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import { componentsApi, type ComponentConfigResponse, type ComponentDetailResponse, type ComponentHistoryItem } from '../api/components-client';
import type { Finding } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { Sparkline } from '../components/Charts';
import { pushToast } from '../components/Overlays';
import { ScoreMeter } from '../components/ScoreMeter';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { formatScore, relativeTime } from '../lib/format';

export type ComponentTabKey = 'summary' | 'scorecard' | 'findings' | 'policy' | 'config' | 'history';

const COMP_TABS: Array<{ key: ComponentTabKey; label: string; suffix: string }> = [
  { key: 'summary', label: 'Summary', suffix: '' },
  { key: 'scorecard', label: 'Scorecard', suffix: '/scorecard' },
  { key: 'findings', label: 'Findings', suffix: '/findings' },
  { key: 'policy', label: 'Policy & Override', suffix: '/policy' },
  { key: 'config', label: 'Config & YAML', suffix: '/config' },
  { key: 'history', label: 'History', suffix: '/history' },
];

export function ComponentDetailPage({ repo, compId, tab = 'summary' }: { repo: string; compId: string; tab?: ComponentTabKey }): JSX.Element {
  const loc = useLocation();
  const [detail, setDetail] = useState<ComponentDetailResponse | null>(null);
  const [cfg, setCfg] = useState<ComponentConfigResponse | null>(null);
  const [findings, setFindings] = useState<Finding[] | null>(null);
  const [includeDesc, setIncludeDesc] = useState(true);
  const [history, setHistory] = useState<ComponentHistoryItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // Override form state
  const [preset, setPreset] = useState('');
  const [maturity, setMaturity] = useState('');
  const [weight, setWeight] = useState('1.0');
  const [rollupMode, setRollupMode] = useState('weighted');
  const [allowDip, setAllowDip] = useState(false);
  const [refScore, setRefScore] = useState('6.5');
  const [idealLines, setIdealLines] = useState('500');
  const [hardLines, setHardLines] = useState('1000');

  const loadDetail = () => {
    setError(null);
    componentsApi.detail(repo, compId)
      .then((d) => {
        setDetail(d);
        setPreset(d.policy.preset ?? '');
        setMaturity(d.policy.maturity ?? 'unclassified');
        setWeight(String(d.policy.weight ?? 1));
        setRollupMode(d.policy.rollupMode ?? 'weighted');
        setAllowDip(Boolean(d.policy.allowScoreDip));
        setRefScore(String(d.policy.minimumPassScore ?? 6.5));
        setIdealLines(String(d.policy.standards?.idealFileLines ?? 500));
        setHardLines(String(d.policy.standards?.hardCeilingLines ?? 1000));
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { loadDetail(); }, [repo, compId]);
  useEffect(() => {
    if (tab === 'config') componentsApi.config(repo, compId).then(setCfg).catch(() => setCfg(null));
    if (tab === 'history') componentsApi.history(repo, compId).then((r) => setHistory(r.history)).catch(() => setHistory([]));
    if (tab === 'findings') {
      const qs = new URLSearchParams({ repo, component: compId, includeDescendants: includeDesc ? '1' : '0', pageSize: '100' });
      apiClient.findings(qs.toString()).then((r) => setFindings(r.items ?? [])).catch(() => setFindings([]));
    }
  }, [repo, compId, tab, includeDesc]);

  const scanSubtree = (mode: 'static' | 'live-ollama') => {
    const targetPath = detail?.node?.path || compId;
    setBusy(true);
    apiClient.startScan({ repo, profile: 'comprehensive', mode, scanScope: 'selective', includePaths: [targetPath], maxBatches: 'all', asyncRun: true })
      .then((job) => { pushToast(`Queued ${mode === 'live-ollama' ? 'AI' : 'rules'} scan for ${targetPath}.`); loc.route(`/scans/${encodeURIComponent(job.jobId)}`); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const saveOverride = () => {
    setBusy(true);
    componentsApi.savePolicy(repo, compId, {
      preset: preset || null, maturity, weight: Number(weight), rollupMode, allowScoreDip: allowDip,
      minimumPassScore: Number(refScore), standards: { idealFileLines: Number(idealLines), hardCeilingLines: Number(hardLines) },
    })
      .then(() => { pushToast(`Saved override for ${compId}.`); loadDetail(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const resetToParent = () => {
    setBusy(true);
    componentsApi.resetPolicy(repo, compId)
      .then(() => { pushToast(`Reset ${compId} to inherit from parent.`); loadDetail(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const exportAgentBrief = () => {
    const cid = detail?.policy.componentId || compId;
    setBusy(true);
    componentsApi.exportBrief(repo, cid, 'agent-md')
      .then((exp) => {
        const blob = new Blob([exp.content], { type: exp.mimeType || 'text/markdown' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a'); a.href = url; a.download = exp.filename;
        document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
        pushToast(`Downloaded ${exp.filename}.`);
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  if (error) return (<><PageHeader title={compId} question={`Component in ${repo}`} /><ErrorPanel message={error} onRetry={loadDetail} /></>);
  if (!detail) return (<><PageHeader title={compId} question={`Component in ${repo}`} /><div class="panel"><Skeleton rows={5} /></div></>);

  const baseHref = `/repos/${encodeURIComponent(repo)}/components/${encodeURIComponent(detail.policy.componentId)}`;
  return (
    <>
      <div class="muted" style={{ fontSize: '12px', marginBottom: '6px', display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
        <a class="u-link" href="/">Org</a><span>/</span>
        <a class="u-link" href={`/repos/${encodeURIComponent(repo)}`}>{repo}</a><span>/</span>
        <a class="u-link" href={`/repos/${encodeURIComponent(repo)}/components`}>Components</a>
        {detail.ancestors.map((a) => (<span key={a}> / <a class="u-link" href={`/repos/${encodeURIComponent(repo)}/components/${encodeURIComponent(a)}`}>{a}</a></span>))}
        <span>/</span><strong>{detail.policy.componentId}</strong>
      </div>
      <PageHeader
        title={detail.policy.componentId}
        question={detail.policy.componentPath}
        actions={
          <>
            <button type="button" class="btn primary" disabled={busy} onClick={() => scanSubtree('live-ollama')}>Scan subtree (AI)</button>
            <button type="button" class="btn" disabled={busy} onClick={exportAgentBrief}>Export agent brief</button>
            <button type="button" class="btn" disabled={busy} onClick={() => scanSubtree('static')}>Rules scan</button>
          </>
        }
      />

      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', gap: '16px', alignItems: 'center', padding: '12px 16px' }}>
        <span class={`badge ${detail.status === 'DIP_TOLERATED' ? 'tone-advisory' : 'tone-neutral'}`}>{detail.policy.maturity}</span>
        <span class="badge tone-neutral">{detail.policy.rollupMode}</span>
        <ScoreMeter score={detail.effectiveScore ?? detail.score} threshold={detail.policy.minimumPassScore} size="lg" />
        <span class="muted num" style={{ fontSize: '12px' }}>
          Own: {formatScore(detail.ownScore)} · Children: {formatScore(detail.childrenRollupScore)} · Weight: {detail.policy.weight.toFixed(1)}× · Files: {detail.fileCount} ({detail.codeFileCount} code)
        </span>
      </div>

      <nav class="tabs" role="tablist" aria-label="Component detail tabs">
        {COMP_TABS.map((t) => (
          <a key={t.key} href={`${baseHref}${t.suffix}`} role="tab" aria-selected={tab === t.key} class={`tab-link${tab === t.key ? ' active' : ''}`}>{t.label}</a>
        ))}
      </nav>

      {tab === 'summary' && (
        <div class="grid-2">
          <div class="panel">
            <h2 class="panel-title" style={{ marginBottom: '10px' }}>Direct children ({detail.children.length})</h2>
            {detail.children.length === 0 ? <p class="muted">Leaf component (no nested sub-components).</p> : (
              <div>
                {detail.children.map((ch) => (
                  <div key={ch.id} class="disc-bar-row">
                    <a class="u-link mono" href={`/repos/${encodeURIComponent(repo)}/components/${encodeURIComponent(ch.id)}`}>{ch.id}</a>
                    <ScoreMeter score={ch.effectiveScore ?? ch.score ?? null} threshold={detail.policy.minimumPassScore} size="sm" />
                  </div>
                ))}
              </div>
            )}
          </div>
          <div class="panel">
            <h2 class="panel-title" style={{ marginBottom: '10px' }}>Scoped posture &amp; findings</h2>
            <p class="num" style={{ margin: '0 0 8px' }}>Direct findings: <strong>{detail.directFindingsCount}</strong> · Subtree total: <strong>{detail.subtreeFindingsCount}</strong></p>
            <p class="muted num" style={{ margin: '0 0 12px', fontSize: '12px' }}>Lines: {detail.totalLines} · Matched tests: {detail.matchingTestsCount}</p>
            <a class="u-link" href={`${baseHref}/findings`}>Inspect scoped findings →</a>
          </div>
        </div>
      )}

      {tab === 'scorecard' && (
        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '12px' }}>Scoped disciplines ({detail.disciplines.length})</h2>
          {detail.disciplines.length === 0 ? <p class="muted">Run a hierarchical rollup scan (`--rollup-report`) to populate scoped discipline breakdowns.</p> : detail.disciplines.map((d) => (
            <div key={d.id} style={{ padding: '8px 0', borderBottom: '1px solid var(--rule)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <strong>{d.title || d.id}</strong>
                <ScoreMeter score={d.score} threshold={detail.policy.minimumPassScore} size="sm" />
              </div>
              {(d.criteria ?? []).map((cr) => (
                <div key={cr.id} class="muted" style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', paddingLeft: '12px', marginTop: '4px' }}>
                  <span>{cr.title}</span><span class="num">{formatScore(cr.score)}</span>
                </div>
              ))}
            </div>
          ))}
        </div>
      )}

      {tab === 'findings' && (
        <div class="panel">
          <div class="panel-hdr">
            <h2 class="panel-title">Findings ({findings?.length ?? 0})</h2>
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', fontSize: '12px' }}>
              <input type="checkbox" checked={includeDesc} onChange={(e) => setIncludeDesc((e.target as HTMLInputElement).checked)} />
              Include sub-components
            </label>
          </div>
          {!findings ? <Skeleton rows={3} /> : findings.length === 0 ? <p class="muted">No open findings in this scope.</p> : findings.map((f) => (
            <div key={f.id} style={{ display: 'flex', justifyContent: 'space-between', gap: '12px', padding: '8px 0', borderBottom: '1px solid var(--rule)' }}>
              <div>
                <a class="u-link" href={`/findings/${encodeURIComponent(f.id)}`}>{f.title}</a>
                <div class="muted mono" style={{ fontSize: '11px' }}>{f.path || f.ruleId}</div>
              </div>
              <span class="badge tone-neutral">{f.severity}</span>
            </div>
          ))}
        </div>
      )}

      {tab === 'policy' && (
        <div class="panel" style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div class="panel-hdr">
            <h2 class="panel-title">Component override</h2>
            <span class="muted" style={{ fontSize: '12px' }}>Cascade: {detail.policy.layers.join(' → ')}</span>
          </div>
          <div class="grid-2" style={{ gap: '10px' }}>
            <label><span class="muted" style={{ fontSize: '12px' }}>Preset</span><select class="select" value={preset} onChange={(e) => setPreset((e.target as HTMLSelectElement).value)}><option value="">Inherit parent</option><option value="prototype-solo">prototype-solo</option><option value="team-production">team-production</option><option value="enterprise-governed">enterprise-governed</option><option value="observe-only">observe-only</option></select></label>
            <label><span class="muted" style={{ fontSize: '12px' }}>Maturity</span><select class="select" value={maturity} onChange={(e) => setMaturity((e.target as HTMLSelectElement).value)}><option value="production">production</option><option value="beta">beta</option><option value="experimental">experimental</option><option value="deprecated">deprecated</option><option value="unclassified">unclassified</option></select></label>
            <label><span class="muted" style={{ fontSize: '12px' }}>Rollup weight</span><input class="input" type="number" step="0.1" min="0" value={weight} onInput={(e) => setWeight((e.target as HTMLInputElement).value)} /></label>
            <label><span class="muted" style={{ fontSize: '12px' }}>Rollup mode</span><select class="select" value={rollupMode} onChange={(e) => setRollupMode((e.target as HTMLSelectElement).value)}><option value="weighted">weighted</option><option value="isolated">isolated</option><option value="excluded">excluded</option></select></label>
            <label><span class="muted" style={{ fontSize: '12px' }}>Reference score</span><input class="input" type="number" step="0.1" min="1" max="10" value={refScore} onInput={(e) => setRefScore((e.target as HTMLInputElement).value)} /></label>
            <label><span class="muted" style={{ fontSize: '12px' }}>Ideal / Hard lines</span><div style={{ display: 'flex', gap: '6px' }}><input class="input" type="number" value={idealLines} onInput={(e) => setIdealLines((e.target as HTMLInputElement).value)} /><input class="input" type="number" value={hardLines} onInput={(e) => setHardLines((e.target as HTMLInputElement).value)} /></div></label>
          </div>
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', fontSize: '13px' }}>
            <input type="checkbox" checked={allowDip} onChange={(e) => setAllowDip((e.target as HTMLInputElement).checked)} /> Allow score dip (isolate from parent rollup)
          </label>
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="button" class="btn primary" disabled={busy} onClick={saveOverride}>Save component override</button>
            <button type="button" class="btn ghost" disabled={busy || !detail.policy.hasAppOverride} onClick={resetToParent}>Reset to parent</button>
          </div>
        </div>
      )}

      {tab === 'config' && (
        <div class="panel" style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <h2 class="panel-title">Knob provenance &amp; co-located YAML</h2>
          {!cfg ? <Skeleton rows={4} /> : (
            <>
              <div class="table-wrap"><table class="data-table"><thead><tr><th>Setting</th><th>Value</th><th>Source</th></tr></thead><tbody>
                {cfg.knobs.map((k) => (
                  <tr key={k.key}><td>{k.label}</td><td class="mono">{JSON.stringify(k.value)}</td><td><span class={`badge ${k.overriddenAtComponent ? 'tone-advisory' : 'tone-neutral'}`}>{k.source}</span></td></tr>
                ))}
              </tbody></table></div>
              <pre class="diff-view">{cfg.yamlExport.yamlContent}</pre>
            </>
          )}
        </div>
      )}

      {tab === 'history' && (
        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '10px' }}>Component score history ({history?.length ?? 0})</h2>
          {!history ? <Skeleton rows={3} /> : history.length === 0 ? <p class="muted">No saved SQLite v4 runs for this component yet.</p> : (
            <>
              <Sparkline scores={history.map((h) => h.score)} threshold={detail.policy.minimumPassScore} width={280} height={48} />
              <div class="table-wrap" style={{ marginTop: '12px' }}><table class="data-table"><thead><tr><th>Date</th><th>Branch</th><th>Score</th><th>Own / Rollup</th><th>Status</th></tr></thead><tbody>
                {history.map((h) => (
                  <tr key={h.runId}><td class="muted">{relativeTime(h.createdAt)}</td><td class="mono">{h.branch}</td><td class="num">{formatScore(h.score)}</td><td class="num muted">{formatScore(h.ownScore)} / {formatScore(h.childrenRollupScore)}</td><td><span class="badge tone-neutral">{h.status}</span></td></tr>
                ))}
              </tbody></table></div>
            </>
          )}
        </div>
      )}
    </>
  );
}
