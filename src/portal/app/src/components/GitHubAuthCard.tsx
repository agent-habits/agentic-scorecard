import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient, type GitHubStatusResponse } from '../api/client';
import { Field } from './Controls';
import { pushToast } from './Overlays';
import { ErrorPanel, Skeleton } from './Widgets';

export function GitHubAuthCard(): JSX.Element {
  const [status, setStatus] = useState<GitHubStatusResponse | null>(null);
  const [baseBranch, setBaseBranch] = useState('main');
  const [token, setToken] = useState('');
  const [clientId, setClientId] = useState('');
  const [device, setDevice] = useState<{ deviceCode: string; userCode: string; verificationUri: string } | null>(null);
  const [showDevice, setShowDevice] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    apiClient.githubStatus()
      .then((res) => {
        setStatus(res);
        if (res.oauthClientId) setClientId(res.oauthClientId);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    apiClient.governance()
      .then((g) => { if (g.org?.defaultBaseBranch) setBaseBranch(g.org.defaultBaseBranch); })
      .catch(() => undefined);
  };

  useEffect(() => { load(); }, []);

  const connectToken = (e: Event) => {
    e.preventDefault();
    if (!token.trim()) return;
    setBusy(true);
    setError(null);
    apiClient.githubAuth({ action: 'set_token', token: token.trim() })
      .then((res) => {
        setToken('');
        pushToast(`Connected to GitHub as @${String(res.login ?? 'user')}.`);
        load();
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const clearToken = () => {
    setBusy(true);
    apiClient.githubAuth({ action: 'clear_token' })
      .then(() => { pushToast('Cleared saved GitHub runtime token.'); load(); })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const saveClientId = () => {
    setBusy(true);
    setError(null);
    apiClient.githubAuth({ action: 'set_client_id', clientId: clientId.trim() })
      .then(() => { pushToast('Saved GitHub OAuth App Client ID.'); load(); })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const startDevice = () => {
    setBusy(true);
    setError(null);
    apiClient.githubAuth({ action: 'device_start', clientId: clientId.trim() || undefined })
      .then((res) => setDevice({
        deviceCode: String(res.deviceCode ?? ''),
        userCode: String(res.userCode ?? ''),
        verificationUri: String(res.verificationUri ?? 'https://github.com/login/device'),
      }))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const pollDevice = () => {
    if (!device) return;
    setBusy(true);
    setError(null);
    apiClient.githubAuth({ action: 'device_poll', deviceCode: device.deviceCode, clientId: clientId.trim() || undefined })
      .then((res) => {
        if (res.status === 'authorized') {
          setDevice(null);
          pushToast(`Authorized via Device Flow as @${String(res.login ?? 'user')}.`);
          load();
        } else if (res.status === 'pending') {
          pushToast('Still waiting for approval on github.com/login/device.');
        } else {
          setError(String(res.description ?? res.error ?? 'Device Flow authorization failed.'));
        }
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const saveBaseBranch = () => {
    const val = baseBranch.trim() || 'main';
    setBusy(true);
    apiClient.updateOrgPolicy({ defaultBaseBranch: val })
      .then(() => { setBaseBranch(val); pushToast(`Default org base branch saved: ${val}`); })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginBottom: '16px' }}>
      <div class="panel">
        <div class="panel-hdr">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
            <h2 class="panel-title">GitHub local device connection</h2>
            {status && (
              <>
                <span class={`badge tone-${status.connected ? 'pass' : 'neutral'}`}>
                  {status.connected ? 'Connected' : 'Not connected'}
                </span>
                {status.authMethod !== 'none' && <span class="badge tone-advisory mono">{status.authMethod}</span>}
              </>
            )}
          </div>
          <button type="button" class="btn sm ghost" onClick={load} disabled={busy}>Refresh status</button>
        </div>

        {error && <ErrorPanel message={error} onRetry={load} />}
        {!status ? <Skeleton rows={3} /> : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div class="sec-ink" style={{ fontSize: '13px' }}>
              {status.connected ? (
                <>
                  Signed in as <strong class="mono">@{status.login}</strong>
                  {status.displayName && status.displayName !== status.login ? ` (${status.displayName})` : ''}
                  {status.scopes.length > 0 && <> · Scopes: <code class="mono">{status.scopes.join(', ')}</code></>}
                  {status.rateLimitRemaining != null && <> · Rate limit remaining: <span class="num">{status.rateLimitRemaining}</span></>}
                </>
              ) : (
                <>{status.error || 'Connect via local gh CLI (`gh auth login`), a Personal Access Token, or GitHub OAuth Device Flow.'}</>
              )}
            </div>
            <div class="muted" style={{ fontSize: '12px' }}>
              Three local-device auth modes are supported: <strong>1)</strong> <code>gh</code> CLI keyring ({status.ghCliInstalled ? 'detected' : 'not installed'}) · <strong>2)</strong> Personal Access Token (stored locally in git-ignored <code>.repo-scoring/github-auth.json</code>, never returned by API) · <strong>3)</strong> GitHub OAuth Device Flow (public Client ID only, zero secret).
            </div>

            <form onSubmit={connectToken} style={{ display: 'flex', gap: '8px', alignItems: 'flex-end', flexWrap: 'wrap', paddingTop: '6px', borderTop: '1px solid var(--rule)' }}>
              <div style={{ flex: '1 1 280px' }}>
                <Field id="gh-pat" label="Personal Access Token (optional override)">
                  <input id="gh-pat" type="password" class="input mono" placeholder="ghp_... or github_pat_..." value={token} onInput={(e) => setToken((e.target as HTMLInputElement).value)} />
                </Field>
              </div>
              <button type="submit" class="btn primary" disabled={busy || !token.trim()}>Connect token</button>
              {status.tokenConfigured && <button type="button" class="btn ghost" disabled={busy} onClick={clearToken}>Disconnect</button>}
              <button type="button" class="btn ghost" onClick={() => setShowDevice((v) => !v)}>{showDevice ? 'Hide Device Flow' : 'OAuth Device Flow'}</button>
            </form>

            {showDevice && (
              <div style={{ paddingTop: '10px', borderTop: '1px solid var(--rule)', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-end', flexWrap: 'wrap' }}>
                  <div style={{ flex: '1 1 260px' }}>
                    <Field id="gh-cid" label="GitHub OAuth App Client ID (public, no secret needed)">
                      <input id="gh-cid" class="input mono" placeholder="Ov23li..." value={clientId} onInput={(e) => setClientId((e.target as HTMLInputElement).value)} />
                    </Field>
                  </div>
                  <button type="button" class="btn" disabled={busy} onClick={saveClientId}>Save Client ID</button>
                  <button type="button" class="btn primary" disabled={busy || !clientId.trim()} onClick={startDevice}>Start device sign-in</button>
                </div>
                {device && (
                  <div class="sec-ink" style={{ fontSize: '13px', display: 'flex', gap: '12px', alignItems: 'center', flexWrap: 'wrap' }}>
                    <span>Code: <strong class="mono">{device.userCode}</strong></span>
                    <a class="u-link" href={device.verificationUri} target="_blank" rel="noreferrer">{device.verificationUri}</a>
                    <button type="button" class="btn sm primary" disabled={busy} onClick={pollDevice}>Complete sign-in</button>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>

      <div class="panel">
        <div class="panel-hdr">
          <h2 class="panel-title">Organization branch defaults</h2>
        </div>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-end', flexWrap: 'wrap' }}>
          <div style={{ flex: '0 1 240px' }}>
            <Field id="org-base-branch" label="Default base branch for delta scans">
              <input id="org-base-branch" class="input mono" value={baseBranch} onInput={(e) => setBaseBranch((e.target as HTMLInputElement).value)} />
            </Field>
          </div>
          <button type="button" class="btn primary" disabled={busy} onClick={saveBaseBranch}>Save base branch</button>
          <span class="muted" style={{ fontSize: '12px' }}>Applied to local branch delta scans and PR gates across all repositories unless overridden per repo.</span>
        </div>
      </div>
    </div>
  );
}
