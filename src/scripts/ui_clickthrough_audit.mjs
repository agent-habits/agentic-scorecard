#!/usr/bin/env node
/**
 * Zero-Dependency Headless Chrome/Edge CDP Interactive UI Click-Through Runner & UX Experience Scorer.
 * Usage: node src/scripts/ui_clickthrough_audit.mjs <BASE_URL> [OUT_DIR]
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const JARGON = ['enterprise-strict', 'aaa-north-star', 'Next-Step Sprint', 'Horizon:', 'Strictness:', 'next-step'];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function findBrowser() {
  const cands = [
    process.env.CHROME_PATH,
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'
  ].filter(Boolean);
  return cands.find((p) => fs.existsSync(p)) || null;
}

class CdpClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.nextId = 1;
    this.pending = new Map();
    this.events = [];
  }
  async connect() {
    await new Promise((res, rej) => { this.ws.onopen = res; this.ws.onerror = rej; });
    this.ws.onmessage = (ev) => {
      const msg = JSON.parse(String(ev.data));
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        msg.error ? reject(new Error(msg.error.message)): resolve(msg.result);
      } else if (msg.method) {
        this.events.push(msg);
      }
    };
  }
  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  async eval(expr) {
    const res = await this.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (res.exceptionDetails) throw new Error(res.exceptionDetails.text || 'JS eval exception');
    return res.result?.value;
  }
  async shot(filePath) {
    if (!filePath) return;
    const { data } = await this.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(filePath, Buffer.from(data, 'base64'));
  }
  close() { try { this.ws.close(); } catch {} }
}

async function launchBrowser() {
  const exe = findBrowser();
  if (!exe) throw new Error('No Chromium/Chrome/Edge executable found on host.');
  const userDir = fs.mkdtempSync(path.join(os.tmpdir(), 'rs-cdp-'));
  const proc = spawn(exe, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--remote-debugging-port=0', `--user-data-dir=${userDir}`, 'about:blank'
  ], { stdio: ['ignore', 'pipe', 'pipe'] });
  const wsUrl = await new Promise((resolve, reject) => {
    let buf = '';
    const timer = setTimeout(() => reject(new Error('Timed out waiting for DevTools WebSocket URL')), 15000);
    const onData = (chunk) => {
      buf += chunk.toString('utf8');
      const m = buf.match(/DevTools listening on (ws:\/\/[^\s]+)/);
      if (m) { clearTimeout(timer); resolve(m[1]); }
    };
    proc.stderr.on('data', onData);
    proc.stdout.on('data', onData);
    proc.on('exit', (code) => { clearTimeout(timer); reject(new Error(`Browser exited early (${code})`)); });
  });
  return { exe, proc, userDir, wsUrl };
}

async function waitFor(cdp, expr, timeoutMs = 6000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    if (await cdp.eval(expr)) return true;
    await sleep(100);
  }
  return false;
}

async function runAudit(baseUrl, outDir) {
  const browser = await launchBrowser();
  const checks = [];
  const rec = (id, label, passed, detail = '') => checks.push({ id, label, passed: Boolean(passed), detail });
  if (outDir) fs.mkdirSync(outDir, { recursive: true });
  let cdp;
  try {
    const ver = await fetch(browser.wsUrl.replace(/^ws:/, 'http:').replace(/\/devtools\/browser\/.*/, '/json/version')).then((r) => r.json());
    const httpBase = browser.wsUrl.replace(/^ws:/, 'http:').replace(/\/devtools\/browser\/.*/, '');
    const pageInfo = await fetch(`${httpBase}/json/new?${encodeURIComponent(baseUrl)}`, { method: 'PUT' }).then((r) => r.json());
    cdp = new CdpClient(pageInfo.webSocketDebuggerUrl);
    await cdp.connect();
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Log.enable');
    await cdp.send('Network.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
    await sleep(900);

    const errs = () => cdp.events.filter((e) => (e.method === 'Runtime.exceptionThrown') || (e.method === 'Runtime.consoleAPICalled' && e.params?.type === 'error') || (e.method === 'Log.entryAdded' && e.params?.entry?.level === 'error')).map((e) => e.params?.exceptionDetails?.exception?.description || e.params?.exceptionDetails?.text || e.params?.entry?.text || 'console-error');
    const badNet = () => cdp.events.filter((e) => e.method === 'Network.responseReceived' && Number(e.params?.response?.status) >= 400).map((e) => `${e.params.response.status} ${e.params.response.url}`);

    const brandReady = await waitFor(cdp, "document.readyState==='complete' && document.body.innerText.includes('Agentic Scorecard')");
    rec('portal-load', 'Portal Load, Brand Title & Zero Console/HTTP Errors', brandReady && errs().length === 0 && badNet().length === 0, `${errs().length} console, ${badNet().length} net`);

    const deskOverflow = await cdp.eval('document.documentElement.scrollWidth - window.innerWidth');
    rec('desktop-layout', 'Desktop 1440x900 Zero Horizontal Overflow', Number(deskOverflow) <= 2, `delta=${deskOverflow}px`);

    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
    await sleep(200);
    const mobOverflow = await cdp.eval('document.documentElement.scrollWidth - window.innerWidth');
    rec('mobile-layout', 'Mobile 390x844 Zero Horizontal Overflow', Number(mobOverflow) <= 2, `delta=${mobOverflow}px`);
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
    await sleep(150);

    const viewIds = ['overview', 'repos', 'matrix', 'rubrics', 'anomalies', 'habits', 'integrations', 'portal-meta'];
    let viewsOk = true;
    for (const vid of viewIds) {
      await cdp.eval(`document.querySelector('.rail-btn[data-view="${vid}"]').click()`);
      await sleep(100);
      const ok = await cdp.eval(`document.getElementById('view-${vid}').classList.contains('active') && location.hash === '#view=${vid}'`);
      if (!ok) viewsOk = false;
      if (outDir && vid === 'rubrics') await cdp.shot(path.join(outDir, 'portal-rubrics.png'));
      if (outDir && vid === 'integrations') await cdp.shot(path.join(outDir, 'portal-integrations.png'));
    }
    rec('eight-view-rail', 'All 8 Sidebar Console Views & #view Hash Navigation', viewsOk);

    await cdp.eval(`document.querySelector('.rail-btn[data-view="repos"]').click()`);
    await sleep(150);
    if (outDir) await cdp.shot(path.join(outDir, 'portal-scan-manager.png'));
    const totalCards = await cdp.eval(`document.querySelectorAll('.repo-card').length`);
    await cdp.eval(`(() => { const first = (document.querySelector('.repo-card')?.innerText || '').trim().split(/\\s+/)[0] || ''; const q = document.getElementById('q'); q.value = first; q.dispatchEvent(new Event('input')); })()`);
    await sleep(100);
    const filteredCards = await cdp.eval(`Array.from(document.querySelectorAll('.repo-card')).filter(c => c.style.display !== 'none').length`);
    await cdp.eval(`(() => { const q = document.getElementById('q'); q.value = ''; q.dispatchEvent(new Event('input')); })()`);
    rec('repo-search-filter', 'Repositories Live Search Filter Narrows Cards', totalCards >= 1 && filteredCards === 1, `${totalCards} -> ${filteredCards}`);

    await cdp.eval(`document.querySelector('.rail-btn[data-view="overview"]').click(); document.querySelector('tr.repo-row').click();`);
    await sleep(200);
    const drawerW = await cdp.eval(`document.getElementById('inspector-drawer').classList.contains('open') ? document.getElementById('inspector-drawer').getBoundingClientRect().width : 0`);
    rec('inspector-drawer', 'Click Row Opens Slide-Over Inspector Drawer', Number(drawerW) > 300, `width=${Math.round(Number(drawerW))}px`);

    await cdp.eval(`Array.from(document.querySelectorAll('#inspector-drawer button')).find(b => b.textContent.includes('Run PR Gate')).click()`);
    const gateOk = await waitFor(cdp, `Boolean(document.querySelector('#drawer-api-out pre.gate-md') && document.querySelector('#drawer-api-out').innerText.includes('Agentic Scorecard PR Gate'))`, 20000);
    rec('live-pr-gate', 'Live POST /api/pr-gate Renders Inside Inspector', gateOk);

    await cdp.eval(`Array.from(document.querySelectorAll('#inspector-drawer button')).find(b => b.textContent.includes('Run Diff')).click()`);
    const diffOk = await waitFor(cdp, `document.querySelector('#drawer-api-out').innerText.includes('Run Diff') || document.querySelector('#drawer-api-out').innerText.includes('at least two')`, 6000);
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 });
    await sleep(150);
    const closedOk = await cdp.eval(`!document.getElementById('inspector-drawer').classList.contains('open')`);
    rec('live-run-diff-esc', 'Live GET /api/run-diff + Escape Closes Inspector', diffOk && closedOk);

    await cdp.eval(`document.querySelector('.kbd-btn').click()`);
    await sleep(100);
    await cdp.eval(`(() => { const p = document.getElementById('pal-input'); p.value = 'Matrix'; p.dispatchEvent(new Event('input')); })()`);
    await sleep(100);
    await cdp.eval(`document.querySelector('#pal-list .pal-item')?.click()`);
    await sleep(120);
    const palJumpOk = await cdp.eval(`document.getElementById('view-matrix').classList.contains('active') && !document.getElementById('cmd-palette').classList.contains('open')`);
    rec('command-palette', 'Ctrl+K Command Palette Search & View Jump', palJumpOk);

    await cdp.eval(`document.querySelector('.rail-btn[data-view="overview"]').click(); toggleTheme();`);
    await sleep(150);
    const lightTheme = await cdp.eval(`document.documentElement.dataset.theme === 'light'`);
    if (outDir) await cdp.shot(path.join(outDir, 'portal-light.png'));
    await cdp.eval(`toggleTheme()`);
    await sleep(150);
    const darkTheme = await cdp.eval(`document.documentElement.dataset.theme === 'dark'`);
    if (outDir) await cdp.shot(path.join(outDir, 'portal-dark.png'));
    rec('theme-toggle', 'Dark <-> Light Theme Switch & Contrast Toggle', lightTheme && darkTheme);

    await cdp.eval(`document.querySelector('.rail-btn[data-view="habits"]').click(); Array.from(document.querySelectorAll('#view-habits button')).find(b => b.textContent.includes('Route Models')).click();`);
    const routeOk = await waitFor(cdp, `document.getElementById('route-result').innerText.includes('PROPOSER CHAIR') || document.getElementById('route-result').innerText.includes('Proposer Chair')`, 6000);
    rec('dynamic-model-router', 'Live Dynamic Model Router Renders Roles', routeOk);

    const jargonHits = await cdp.eval(`(() => { const t = document.body.innerText; return (${JSON.stringify(JARGON)}).filter(j => j === 'next-step' ? /\\bnext-step\\b/.test(t) : t.toLowerCase().includes(j.toLowerCase())); })()`);
    rec('zero-jargon-ui', 'Zero Calibration/Horizon Jargon in Visible Portal Text', Array.isArray(jargonHits) && jargonHits.length === 0, JSON.stringify(jargonHits));

    const portalBg = await cdp.eval(`getComputedStyle(document.body).backgroundColor`);
    const firstReportHref = await cdp.eval(`document.querySelector('a[href$="-feedback-report.html"]')?.getAttribute('href') || ''`);
    await cdp.send('Page.navigate', { url: new URL(firstReportHref, baseUrl).toString() });
    await sleep(700);
    const reportBg = await cdp.eval(`getComputedStyle(document.body).backgroundColor`);
    const reportBrandOk = await cdp.eval(`Boolean(document.querySelector('nav.cmdbar svg'))`);
    for (const tabIdx of [2, 3, 4, 5]) {
      await cdp.eval(`document.querySelector('.tabs button:nth-child(${tabIdx})').click()`);
      await sleep(150);
      if (outDir) await cdp.shot(path.join(outDir, `report-tab${tabIdx}.png`));
    }
    const repOk = await cdp.eval(`document.getElementById('t5').classList.contains('active') && location.hash === '#tab=t5'`);
    await cdp.eval(`document.querySelector('.tabs button:nth-child(1)').click()`);
    await sleep(150);
    if (outDir) await cdp.shot(path.join(outDir, 'report-tab1.png'));
    rec('five-tab-report', '5-Tab Report Click-Through & #tab Hash Persistence', Boolean(firstReportHref) && repOk);

    await cdp.send('Page.navigate', { url: new URL('/site/index.html', baseUrl).toString() });
    await waitFor(cdp, "document.readyState==='complete' && Boolean(document.body)", 8000);
    await sleep(300);
    const siteBg = await cdp.eval(`getComputedStyle(document.body).backgroundColor`);
    const siteImgsOk = await cdp.eval(`(() => { const imgs = Array.from(document.images).filter(i => i.id !== 'lb-img'); imgs.forEach(i => { i.loading = 'eager'; }); return imgs.length >= 5 && imgs.every(i => i.complete ? i.naturalWidth > 0 : Boolean(i.getAttribute('src'))); })()`);
    const heroClean = await cdp.eval(`!document.querySelector('.figures') && document.body.innerText.includes('Agentic Scorecard') && Boolean(document.querySelector('a[href="ways-to-use.html"]')) && Boolean(document.querySelector('a[href="rubrics.html"]')) && Boolean(document.querySelector('a[href="agent-quickstart.html"]'))`);
    await cdp.eval(`openLightbox(0)`);
    await sleep(150);
    const lbOpen = await cdp.eval(`Boolean(document.getElementById('plate-lightbox')?.open)`);
    await cdp.eval(`closeLightbox()`);
    await sleep(100);
    const lbClosed = await cdp.eval(`!document.getElementById('plate-lightbox')?.open`);
    if (outDir) await cdp.shot(path.join(outDir, 'site-dark.png'));
    await cdp.send('Page.navigate', { url: new URL('/site/ways-to-use.html', baseUrl).toString() });
    await waitFor(cdp, "document.readyState==='complete' && typeof window.selectPipelineStage === 'function'", 8000);
    await cdp.eval(`selectPipelineStage(2)`);
    const stageOk = await cdp.eval(`(document.getElementById('pipeline-stage-label')?.textContent || '').includes('03')`);
    await cdp.send('Page.navigate', { url: new URL('/site/habits.html', baseUrl).toString() });
    await waitFor(cdp, "document.readyState==='complete' && Boolean(document.getElementById('habits-list-heading'))", 8000);
    const habitsOk = await cdp.eval(`(() => { const t = document.body.innerText; const titles = ['Clearly Bounded Role', 'Embedded in Workflows', 'Explicit Constraints', 'Defers Irreversibility', 'Optimizes for System Outcomes', 'Progress Through Structure', 'Visible Accountability']; return titles.every(x => t.includes(x)) && t.includes('EXTERNAL / OPERATIONAL') && !t.includes('Self-Scored across') && Boolean(document.querySelector('a[href*="agent-habits.github.io"]')); })()`);
    await cdp.send('Page.navigate', { url: new URL('/site/rubrics.html', baseUrl).toString() });
    await waitFor(cdp, "document.readyState==='complete' && Boolean(document.getElementById('rubric-global-search'))", 8000);
    await cdp.eval(`(() => { const f = document.getElementById('rubric-global-search'); f.value = 'agent-habits'; f.dispatchEvent(new Event('input')); })()`);
    await sleep(100);
    const filtRows = await cdp.eval(`Array.from(document.querySelectorAll('.disc-card')).filter(r => r.style.display !== 'none').length`);
    await cdp.eval(`(() => { const f = document.getElementById('rubric-global-search'); f.value = ''; setRubricIndexFilter('core'); })()`);
    const liteRows = await cdp.eval(`Array.from(document.querySelectorAll('.disc-card')).filter(r => r.style.display !== 'none').length`);
    const countText = await cdp.eval(`document.getElementById('rubric-index-count')?.textContent || ''`);
    await cdp.eval(`clearRubricIndexSearch()`);
    await cdp.send('Page.navigate', { url: new URL('/site/agent-quickstart.html', baseUrl).toString() });
    const agentsReady = await waitFor(cdp, "document.readyState==='complete' && Boolean(document.body) && document.querySelectorAll('.copy-btn').length >= 5", 8000);
    rec('static-site-assets', 'Static Docs Site Layered Multi-Page Flow, Pipeline, Rubric Filter & 7 Agent Habits', Boolean(siteImgsOk) && heroClean && stageOk && agentsReady && filtRows >= 1 && liteRows >= 1 && countText.includes('Showing') && lbOpen && lbClosed && Boolean(habitsOk), `imgs=${siteImgsOk}, heroClean=${heroClean}, stage=${stageOk}, agents=${agentsReady}, filtered=${filtRows}, core=${liteRows}, lb=${lbOpen}/${lbClosed}, habits=${habitsOk}`);
    rec('brand-unity', 'Portal & Report Share Console/Obsidian Chrome; Docs Site Uses Agent Habits Standard Palette', (portalBg === 'rgb(9, 11, 14)' || portalBg === 'rgb(17, 17, 17)') && (reportBg === 'rgb(17, 17, 17)' || reportBg === 'rgb(9, 11, 14)') && (siteBg === 'rgb(252, 252, 250)' || siteBg === 'rgb(17, 17, 17)') && reportBrandOk);

    const consoleErrors = errs();
    const failedRequests = badNet();
    const passedChecks = checks.filter((c) => c.passed).length;
    const score = Number((2.0 + (passedChecks / checks.length) * 8.0).toFixed(2));
    const grade = score >= 9.5 ? 'A+': score >= 8.5 ? 'A': score >= 7.0 ? 'B': 'C';
    const report = {
      auditId: 'agentic-scorecard-cdp-interactive-ui-e2e',
      baseUrl, browserExecutable: path.basename(browser.exe),
      score, grade, passedChecks, totalChecks: checks.length,
      consoleErrorsCount: consoleErrors.length, failedRequestsCount: failedRequests.length,
      consoleErrors, failedRequests, checks
    };
    if (outDir) fs.writeFileSync(path.join(outDir, 'clickthrough-report.json'), JSON.stringify(report, null, 2) + '\n');
    console.log(JSON.stringify(report, null, 2));
    return passedChecks === checks.length && consoleErrors.length === 0 && failedRequests.length === 0 ? 0: 1;
  } finally {
    if (cdp) cdp.close();
    try { browser.proc.kill('SIGKILL'); } catch {}
    await sleep(200);
    try { fs.rmSync(browser.userDir, { recursive: true, force: true }); } catch {}
  }
}

const [,, targetUrl, outDir] = process.argv;
if (!targetUrl) { console.error('Usage: node src/scripts/ui_clickthrough_audit.mjs <BASE_URL> [OUT_DIR]'); process.exit(2); }
runAudit(targetUrl, outDir || '').then((code) => process.exit(code)).catch((err) => { console.error(err); process.exit(1); });
