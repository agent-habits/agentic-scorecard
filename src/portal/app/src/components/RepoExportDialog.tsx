import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { platformClient, type RepoReportExportResponse } from '../api/platform-client';
import { Select, Toggle } from './Controls';
import { CopyCommand, Dialog, pushToast } from './Overlays';
import { ErrorPanel, Skeleton } from './Widgets';
import { downloadTextFile } from '../lib/findings-helpers';

const REPO_FORMATS = [
  { value: 'agent-md', label: 'Coding Agent Brief (.md)' },
  { value: 'agent-json', label: 'Agent Brief JSON (.json)' },
  { value: 'agent-yaml', label: 'Agent Brief YAML (.yaml)' },
  { value: 'scores-csv', label: 'Pure Scoring Data (.csv)' },
  { value: 'csv', label: 'Full Criterion Scorecard (.csv)' },
  { value: 'json', label: 'Full Dossier JSON (.json)' },
  { value: 'yaml', label: 'Full Dossier YAML (.yaml)' },
  { value: 'feedback-md', label: 'Feedback Report (.md)' },
  { value: 'backlog-md', label: 'Backlog (.md)' },
  { value: 'backlog-json', label: 'Backlog JSON (.json)' },
  { value: 'backlog-yaml', label: 'Backlog YAML (.yaml)' },
];

const RUN_FORMATS = [
  { value: 'agent-md', label: 'Coding Agent Brief (.md)' },
  { value: 'agent-json', label: 'Agent Brief JSON (.json)' },
  { value: 'agent-yaml', label: 'Agent Brief YAML (.yaml)' },
  { value: 'scores-csv', label: 'Pure Scoring Data (.csv)' },
  { value: 'csv', label: 'Full Criterion Scorecard (.csv)' },
];

const RUN_FMT_SET = new Set(RUN_FORMATS.map((f) => f.value));

function cliHintForFormat(fmt: string): string {
  if (fmt === 'agent-json') return 'python scorecard.py --target . --export-agent-report AGENT_BRIEF.json --agent-report-format json';
  if (fmt === 'agent-yaml') return 'python scorecard.py --target . --export-agent-report AGENT_BRIEF.yaml --agent-report-format yaml';
  if (fmt === 'scores-csv') return 'python scorecard.py --target . --format scores-csv -o scores.csv';
  if (fmt === 'csv') return 'python scorecard.py --target . --format csv -o scorecard.csv';
  if (fmt === 'json') return 'python scorecard.py --target . --format json -o report.json';
  if (fmt === 'yaml') return 'python scorecard.py --target . --format yaml -o report.yaml';
  if (fmt === 'backlog-md') return 'python scorecard.py --target . --export-backlog BACKLOG.md';
  if (fmt === 'backlog-json') return 'python scorecard.py --target . --export-backlog BACKLOG.json';
  if (fmt === 'backlog-yaml') return 'python scorecard.py --target . --export-backlog BACKLOG.yaml';
  if (fmt === 'feedback-md') return 'python scorecard.py --target . --feedback-report --out-dir - --format md';
  return 'python scorecard.py --target . --export-agent-report AGENT_BRIEF.md';
}

export function RepoExportDialog({
  open,
  repo,
  runId,
  onClose,
}: {
  open: boolean;
  repo: string;
  runId?: string;
  onClose: () => void;
}): JSX.Element {
  const [fmt, setFmt] = useState('agent-md');
  const [hideTrivial, setHideTrivial] = useState(true);
  const [maxActions, setMaxActions] = useState('15');
  const [data, setData] = useState<RepoReportExportResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const effFmt = runId && !RUN_FMT_SET.has(fmt) ? 'agent-md' : fmt;
  const isAgent = effFmt === 'agent-md' || effFmt === 'agent-json' || effFmt === 'agent-yaml';

  useEffect(() => {
    if (!open || !repo) return;
    setData(null);
    setError(null);
    const req = runId
      ? platformClient.exportScanRunReport(repo, runId, { format: effFmt, hideTrivial, maxActions: Number(maxActions) })
      : platformClient.exportRepoReport(repo, { format: effFmt, hideTrivial, maxActions: Number(maxActions) });
    req.then(setData).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [open, repo, runId, effFmt, hideTrivial, maxActions]);

  const copyContent = () => {
    if (!data) return;
    navigator.clipboard?.writeText(data.content);
    pushToast(`Copied ${data.filename} for coding agent.`);
  };

  const downloadContent = () => {
    if (!data) return;
    downloadTextFile(data.filename, data.content, data.mimeType);
    pushToast(`Downloaded ${data.filename}.`);
  };

  const urls = data?.meta?.contextUrls ?? {
    agentHabits: 'https://agent-habits.github.io',
    sevenHabits: 'https://agent-habits.github.io/habits/',
    agenticScorecardSite: 'https://agent-habits.github.io/agentic-scorecard/',
  };

  return (
    <Dialog open={open} title={runId ? `Export agent brief · ${repo} (${runId})` : `Export report · ${repo}`} onClose={onClose}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', width: '100%', minWidth: 0 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
          <Select id="exp-fmt" ariaLabel="Export format" value={effFmt} onChange={setFmt} options={runId ? RUN_FORMATS : REPO_FORMATS} />
          {isAgent && (
            <>
              <Select
                id="exp-max"
                ariaLabel="Max actions"
                value={maxActions}
                onChange={setMaxActions}
                options={[
                  { value: '10', label: 'Top 10 actions' },
                  { value: '15', label: 'Top 15 actions' },
                  { value: '25', label: 'Top 25 actions' },
                  { value: '50', label: 'Top 50 actions' },
                ]}
              />
              <Toggle id="exp-hide-triv" label="Hide low-value & trivial" checked={hideTrivial} onChange={setHideTrivial} />
            </>
          )}
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center', fontSize: '12px' }}>
          {data && (
            <>
              <span class="badge tone-neutral num">Score {data.meta.score.toFixed(2)} ({data.meta.tier})</span>
              <span class="badge tone-advisory num">{data.meta.actionCount} prioritized actions</span>
              <span class="badge tone-neutral num">{data.meta.findingCount} open findings</span>
            </>
          )}
          <span class="muted" style={{ fontSize: '11.5px' }}>
            Context:{' '}
            <a class="u-link" href={urls.agentHabits} target="_blank" rel="noopener">Agent Habits</a> ·{' '}
            <a class="u-link" href={urls.sevenHabits} target="_blank" rel="noopener">7 Habits</a> ·{' '}
            <a class="u-link" href={urls.agenticScorecardSite} target="_blank" rel="noopener">Agentic Scorecard</a>
          </span>
        </div>

        {error && <ErrorPanel message={error} />}
        {!data && !error && <Skeleton rows={6} />}
        {data && (
          <>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', alignItems: 'center' }}>
              <button type="button" class="btn sm primary" onClick={copyContent}>Copy for coding agent</button>
              <button type="button" class="btn sm" onClick={downloadContent}>Download {data.filename}</button>
            </div>
            <pre class="diff-view" style={{ maxHeight: '42vh', overflowY: 'auto', margin: 0, whiteSpace: 'pre-wrap', wordBreak: 'break-word', fontSize: '11.5px' }}>{data.content}</pre>
          </>
        )}

        <div style={{ borderTop: '1px solid var(--border)', paddingTop: '8px' }}>
          <div class="muted" style={{ fontSize: '11.5px', marginBottom: '4px' }}>Standalone CLI equivalent</div>
          <CopyCommand command={cliHintForFormat(effFmt)} />
        </div>
      </div>
    </Dialog>
  );
}
