import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import { platformClient, type RepoCoverageResponse } from '../api/platform-client';
import type { RepoSummaryResponse } from '../api/types';
import { pushToast } from '../components/Overlays';
import { cleanDisplayTitle, formatScore } from '../lib/format';

function fmtMs(ms: number): string {
  return ms >= 1000 ? `${(ms / 1000).toFixed(2)}s` : `${ms.toFixed(1)} ms`;
}

function fmtSize(kb: number): string {
  return kb >= 1024 ? `${(kb / 1024).toFixed(2)} MB` : `${kb.toFixed(1)} KB`;
}

export function RepoTelemetryTab({ repo, summary }: { repo: string; summary: RepoSummaryResponse }): JSX.Element {
  const loc = useLocation();
  const [cov, setCov] = useState<RepoCoverageResponse | null>(null);
  const [selectedDirs, setSelectedDirs] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setCov(null);
    setSelectedDirs([]);
    platformClient.repoCoverage(repo).then(setCov).catch(() => undefined);
  }, [repo]);

  const launchScoped = (scanScope: 'full' | 'gaps' | 'selective', includePaths?: string[]) => {
    setBusy(true);
    apiClient
      .startScan({ repo, profile: 'comprehensive', mode: 'live-ollama', scanScope, includePaths, maxBatches: 'all', asyncRun: true })
      .then((job) => {
        const scopeLabel = scanScope === 'full' ? 'full-repo' : scanScope === 'gaps' ? 'gap-completion' : `selective (${includePaths?.join(', ')})`;
        pushToast(`Queued ${scopeLabel} AI scan (${job.jobId}).`);
        loc.route(`/scans/${encodeURIComponent(job.jobId)}`);
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const toggleDir = (dir: string) => {
    setSelectedDirs((prev) => (prev.includes(dir) ? prev.filter((d) => d !== dir) : [...prev, dir]));
  };

  const tel = summary.telemetry;
  if (!tel) {
    return (
      <div class="panel">
        <p class="muted" style={{ margin: 0 }}>No telemetry data recorded yet. Run a scan to populate coverage and timing metrics.</p>
      </div>
    );
  }
  const { files, timings, llmCoverage: llm, rubricCoverage: rub } = tel;
  const st = cov?.staticSummary;
  const lm = cov?.llmSummary;
  const binTip = st ? Object.entries(st.binaryBreakdown).map(([k, v]) => `${k}: ${v}`).join(', ') : '';
  const dirs = cov?.directories ?? [];
  const comps = cov?.components ?? [];
  const phases: Array<[string, number, string]> = [
    ['1. File discovery & coverage walk', timings.fileDiscoveryMs, 'os.walk + byte/size inventory'],
    ['2. Deterministic repository probes', timings.probesMs, `${rub.criteriaEvaluated} rubric checks`],
    ['3. Static code analyzer outcomes', timings.staticAnalyzersMs, 'Config & tool adoption detection'],
    ['4. Python AST & line-bound lint', timings.astLintMs, 'Complexity, cycles, SRP bounds'],
    ['5. 4-level hierarchical rollup', timings.rollupMs, 'Calibrated scores & prioritization'],
    ['6. Live Ollama 3-agent debate', timings.liveLlmMs, llm.enabled ? `${lm?.coveredBatches ?? llm.batchesExecuted} batch(es), ${llm.promptTokens}p/${llm.outputTokens}o tok` : 'Not executed in this run'],
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div class="panel">
        <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '10px' }}>
          <h2 class="panel-title">Coverage &amp; timing summary</h2>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <span class="badge tone-neutral">{files.linesDropped} lines dropped</span>
            {lm && lm.uncoveredBatches > 0 && (
              <button type="button" class="btn sm" disabled={busy} onClick={() => launchScoped('gaps')} title="Scan only uncovered LLM batches and merge with existing cached reviews">
                Complete gaps ({lm.uncoveredBatches} batches)
              </button>
            )}
            <button type="button" class="btn sm primary" disabled={busy} onClick={() => launchScoped('full')} title="Scan 100% of scannable files across all LLM batches (reusing SHA-256 cached chunks)">
              Full repo AI scan
            </button>
          </div>
        </div>
        <div class="tel-grid">
          <div class="tel-stat">
            <div class="tel-stat-label">Scannable files</div>
            <div class="tel-stat-val">{st ? `${st.evaluatedFiles} / ${st.scannableFiles}` : `${files.evaluatedFiles} / ${files.totalRepoFiles}`}</div>
            <div class="tel-stat-sub" title={binTip ? `Binary assets (size/hygiene checked): ${binTip}` : ''}>
              {st
                ? `${st.scannableCoveragePct.toFixed(1)}% scannable · ${st.binaryFiles} binary${st.excludedFiles > 0 ? ` · ${st.excludedFiles} excl.` : ''}`
                : `${files.staticCoveragePct.toFixed(1)}% repo · ${fmtSize(files.totalKb)}`}
            </div>
          </div>
          <div class="tel-stat">
            <div class="tel-stat-label">Lines &amp; chunks</div>
            <div class="tel-stat-val">{files.totalLinesScanned.toLocaleString()}</div>
            <div class="tel-stat-sub">{files.totalChunks} chunks ({files.chunksCached} cached, {files.chunksFresh} fresh)</div>
          </div>
          <div class="tel-stat">
            <div class="tel-stat-label">Static duration</div>
            <div class="tel-stat-val">{fmtMs(timings.staticPipelineMs)}</div>
            <div class="tel-stat-sub">{timings.avgMsPerFile.toFixed(2)} ms/file · {timings.filesPerSec.toFixed(0)} files/s · {timings.peakMemoryKb.toFixed(0)} KB RAM</div>
          </div>
          <div class="tel-stat">
            <div class="tel-stat-label">Live LLM coverage</div>
            <div class="tel-stat-val">{lm ? `${lm.coveredBatches} / ${lm.totalBatches}` : (llm.enabled ? `${llm.batchesExecuted} / ${llm.totalBatchesAvailable}` : 'Off')}</div>
            <div class="tel-stat-sub">
              {lm
                ? `${lm.llmBatchCoveragePct.toFixed(0)}% batches · ${lm.coveredFiles}/${lm.totalFilesQueued} files (${lm.llmFileCoveragePct.toFixed(1)}%)`
                : (llm.enabled ? `${llm.filesSentToLlm}/${llm.totalFilesQueued} files · ${fmtMs(timings.liveLlmMs)}` : 'Run Rules + AI review for LLM debate')}
            </div>
          </div>
          <div class="tel-stat">
            <div class="tel-stat-label">Rubric scope</div>
            <div class="tel-stat-val">{rub.disciplinesCount} disc · {rub.criteriaEvaluated} crit</div>
            <div class="tel-stat-sub">{rub.domainsCount} domains · {rub.categoriesCount} categories · {rub.gatekeepersFailed}/{rub.gatekeepersTotal} GK failed</div>
          </div>
          <div class="tel-stat">
            <div class="tel-stat-label">Total end-to-end</div>
            <div class="tel-stat-val">{fmtMs(timings.totalEndToEndMs)}</div>
            <div class="tel-stat-sub">{llm.enabled ? `${llm.primaryModel ?? 'ollama'} vs ${llm.adversarialModel ?? 'challenger'}` : 'Static-only run'}</div>
          </div>
        </div>
        {tel.whyItWasFast && <p class="sec-ink" style={{ margin: 0, fontSize: '13px' }}>{tel.whyItWasFast}</p>}
      </div>

      <div class="panel">
        <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '8px' }}>
          <h2 class="panel-title">Directory coverage &amp; selective scan ({dirs.length || tel.directoryBreakdown.length})</h2>
          {selectedDirs.length > 0 && (
            <button type="button" class="btn sm primary" disabled={busy} onClick={() => launchScoped('selective', selectedDirs)}>
              Scan selected ({selectedDirs.length})
            </button>
          )}
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th style={{ width: '28px' }}><span class="sr-only">Select</span></th>
                <th>Directory</th>
                <th>Scannable</th>
                <th>Assets / Excl.</th>
                <th>LLM cov.</th>
                <th>Size</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {dirs.length > 0 ? dirs.map((d) => (
                <tr key={d.directory}>
                  <td><input type="checkbox" checked={selectedDirs.includes(d.directory)} aria-label={`Select directory ${d.directory}`} onChange={() => toggleDir(d.directory)} /></td>
                  <td class="mono" style={{ fontSize: '12px' }}>{d.directory}</td>
                  <td class="num" style={{ whiteSpace: 'nowrap' }}>
                    {d.evaluatedFiles} / {d.scannableFiles}{' '}
                    <span class="muted" style={{ fontSize: '11px' }}>({d.scannableCoveragePct.toFixed(0)}%)</span>
                  </td>
                  <td class="num muted" style={{ fontSize: '12px', whiteSpace: 'nowrap' }}>
                    {d.binaryFiles > 0 ? `${d.binaryFiles} bin` : ''}{d.binaryFiles > 0 && d.excludedFiles > 0 ? ' · ' : ''}{d.excludedFiles > 0 ? `${d.excludedFiles} excl` : ''}{d.binaryFiles === 0 && d.excludedFiles === 0 ? '—' : ''}
                  </td>
                  <td style={{ whiteSpace: 'nowrap' }}>
                    {d.llmBatchesTotal > 0 ? (
                      <span class={`badge tone-${d.llmUncoveredBatches === 0 ? 'pass' : (d.llmBatchesCovered > 0 ? 'advisory' : 'neutral')}`} style={{ fontSize: '11px' }}>
                        {d.llmBatchesCovered}/{d.llmBatchesTotal} b ({d.llmCoveragePct.toFixed(0)}%)
                      </span>
                    ) : <span class="muted" style={{ fontSize: '11.5px' }}>—</span>}
                  </td>
                  <td class="num muted" style={{ whiteSpace: 'nowrap' }}>{fmtSize(d.totalBytes / 1024)}</td>
                  <td>
                    {d.llmBatchesTotal > 0 && (
                      <button type="button" class="btn sm ghost" disabled={busy} onClick={() => launchScoped('selective', [d.directory])}>
                        Scan dir
                      </button>
                    )}
                  </td>
                </tr>
              )) : tel.directoryBreakdown.map((d) => (
                <tr key={d.directory}>
                  <td />
                  <td class="mono" style={{ fontSize: '12px' }}>{d.directory}</td>
                  <td class="num">{d.evaluatedFiles} / {d.totalFiles}</td>
                  <td class="muted">—</td>
                  <td class="muted">—</td>
                  <td class="num muted">{fmtSize(d.totalBytes / 1024)}</td>
                  <td><button type="button" class="btn sm ghost" disabled={busy} onClick={() => launchScoped('selective', [d.directory])}>Scan dir</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {comps.length > 0 && (
        <div class="panel">
          <div class="panel-hdr"><h2 class="panel-title">Sub-component coverage ({comps.length})</h2></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Component</th><th>Path</th><th>Maturity</th><th>Score</th><th>LLM cov.</th><th>Action</th></tr></thead>
              <tbody>
                {comps.map((c) => (
                  <tr key={c.id}>
                    <td class="mono" style={{ fontSize: '12px' }}>{c.id}</td>
                    <td class="mono muted" style={{ fontSize: '11.5px' }}>{c.path}</td>
                    <td><span class="badge tone-neutral">{c.maturity}</span></td>
                    <td class="num">{formatScore(c.score)}</td>
                    <td>
                      {c.llmBatchesTotal > 0 ? (
                        <span class={`badge tone-${c.llmUncoveredBatches === 0 ? 'pass' : (c.llmBatchesCovered > 0 ? 'advisory' : 'neutral')}`} style={{ fontSize: '11px' }}>
                          {c.llmBatchesCovered}/{c.llmBatchesTotal} b ({c.llmCoveragePct.toFixed(0)}%)
                        </span>
                      ) : <span class="muted">—</span>}
                    </td>
                    <td><button type="button" class="btn sm ghost" disabled={busy} onClick={() => launchScoped('selective', [c.path])}>Scan component</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div class="grid-2">
        <div class="panel">
          <div class="panel-hdr"><h2 class="panel-title">Phase latency breakdown</h2></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Phase</th><th>Duration</th><th>Detail</th></tr></thead>
              <tbody>
                {phases.map(([name, ms, detail]) => (
                  <tr key={name}>
                    <td>{name}</td>
                    <td class="num" style={{ whiteSpace: 'nowrap' }}>{fmtMs(ms)}</td>
                    <td class="muted" style={{ fontSize: '12px' }}>{detail}</td>
                  </tr>
                ))}
                <tr>
                  <td><strong>Total end-to-end</strong></td>
                  <td class="num" style={{ whiteSpace: 'nowrap' }}><strong>{fmtMs(timings.totalEndToEndMs)}</strong></td>
                  <td class="muted" style={{ fontSize: '12px' }}>Static + live LLM wall time</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="panel">
          <div class="panel-hdr"><h2 class="panel-title">Rubric coverage by discipline</h2></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Discipline</th><th>Score</th><th>Dom</th><th>Cat</th><th>Crit</th><th>GK Fail</th></tr></thead>
              <tbody>
                {rub.perDiscipline.map((d) => (
                  <tr key={d.id}>
                    <td style={{ fontSize: '12px' }}>{cleanDisplayTitle(d.title) || d.id}</td>
                    <td class="num">{formatScore(d.score)}</td>
                    <td class="num muted">{d.domainsCount}</td>
                    <td class="num muted">{d.categoriesCount}</td>
                    <td class="num">{d.criteriaCount}</td>
                    <td class="num" style={{ color: d.gatekeepersFailed > 0 ? 'var(--block)' : 'var(--ink-3)' }}>{d.gatekeepersFailed}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div class="panel">
        <div class="panel-hdr"><h2 class="panel-title">Largest scanned files</h2></div>
        {files.largestFiles.length === 0 ? <p class="muted" style={{ margin: 0 }}>File-level size ranking populates on next scan.</p> : (
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Path</th><th>Dir</th><th>Size</th></tr></thead>
              <tbody>
                {files.largestFiles.map((f) => (
                  <tr key={f.path}>
                    <td class="mono" style={{ fontSize: '12px', maxWidth: '380px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={f.path}>{f.path}</td>
                    <td class="muted" style={{ fontSize: '12px' }}>{f.directory}</td>
                    <td class="num">{fmtSize(f.kb)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
