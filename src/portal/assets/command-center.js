(function () {
  "use strict";
  const dataEl = document.getElementById("portal-data");
  const PORTAL = dataEl ? JSON.parse(dataEl.textContent || "{}"): { repos: [] };
  const REPOS = PORTAL.repos || [];
  const VIEW_TITLES = {
    overview: "Agentic Scorecard / Posture Overview",
    repos: "Agentic Scorecard / Workspace Repositories",
    matrix: "Agentic Scorecard / Discipline Heatmap",
    rubrics: "Agentic Scorecard / Rubrics & Policy Studio",
    anomalies: "Agentic Scorecard / Components & Anomalies",
    habits: "Agentic Scorecard / Agent Habits & CI Ops",
    integrations: "Agentic Scorecard / CI & Integrations Hub",
    "portal-meta": "Agentic Scorecard / Portal Sub-Project",
  };
  let statusFilter = "ALL";
  let palIdx = 0;

  function toast(msg, kind) {
    const stack = document.getElementById("toast-stack");
    if (!stack) return;
    const el = document.createElement("div");
    el.className = "toast " + (kind || "");
    el.textContent = msg;
    stack.appendChild(el);
    setTimeout(() => el.remove(), 4200);
  }

  window.toggleTheme = function () {
    const root = document.documentElement;
    const next = root.dataset.theme === "dark" ? "light": "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("ah-theme", next); } catch (e) {}
  };
  try {
    const saved = localStorage.getItem("ah-theme");
    if (saved) document.documentElement.dataset.theme = saved;
  } catch (e) {}

  window.showView = function (id, btn, skipHash) {
    document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
    document.querySelectorAll(".rail-btn").forEach((b) => b.classList.remove("active"));
    const target = document.getElementById("view-" + id);
    if (target) target.classList.add("active");
    const activeBtn = btn || document.querySelector('.rail-btn[data-view="' + id + '"]');
    if (activeBtn) activeBtn.classList.add("active");
    const crumb = document.getElementById("cmd-crumb");
    if (crumb) crumb.textContent = VIEW_TITLES[id] || "Agentic Scorecard";
    if (!skipHash && window.history && window.history.replaceState) {
      window.history.replaceState(null, "", "#view=" + encodeURIComponent(id));
    }
  };

  window.setStatus = function (st, btn) {
    statusFilter = st;
    document.querySelectorAll("[data-status-btn]").forEach((b) => b.classList.toggle("on", b === btn));
    window.filterCards();
  };

  window.filterCards = function () {
    const q = (document.getElementById("q")?.value || "").toLowerCase();
    document.querySelectorAll(".repo-card, tr.repo-row").forEach((el) => {
      const okQ = !q || (el.dataset.name || "").includes(q);
      const okS = statusFilter === "ALL" || el.dataset.status === statusFilter;
      el.style.display = okQ && okS ? "": "none";
    });
  };

  window.sortCards = function () {
    const k = document.getElementById("sortSel")?.value || "static";
    const box = document.getElementById("cards");
    if (!box) return;
    const arr = Array.from(box.children);
    arr.sort((a, b) => parseFloat(b.dataset[k] || 0) - parseFloat(a.dataset[k] || 0));
    arr.forEach((el) => box.appendChild(el));
  };

  window.filterAnomalies = function (sev, btn) {
    document.querySelectorAll("[data-anom-btn]").forEach((b) => b.classList.toggle("on", b === btn));
    const q = (document.getElementById("anom-q")?.value || "").toLowerCase();
    document.querySelectorAll("#anom-tbl tbody tr").forEach((r) => {
      const okS = sev === "ALL" || r.dataset.sev === sev;
      const okQ = !q || r.textContent.toLowerCase().includes(q);
      r.style.display = okS && okQ ? "": "none";
    });
  };

  function escHtml(s) {
    return String(s == null ? "": s).replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
  }

  function sparklineSvg(hist) {
    if (!hist || !hist.length) return '<div class="muted">No SQLite history yet.</div>';
    const pts = hist.slice(-12);
    const coords = pts.map((v, i) => {
      const x = 8 + (pts.length === 1 ? 190: (i / (pts.length - 1)) * 384);
      const y = 52 - (Math.max(0, Math.min(10, Number(v) || 0)) / 10) * 42;
      return x.toFixed(1) + "," + y.toFixed(1);
    });
    return '<svg viewBox="0 0 400 62" width="100%" role="img" aria-label="SQLite score sparkline"><polyline fill="none" stroke="var(--acc)" stroke-width="2" points="' + coords.join(" ") + '"/></svg>';
  }

  window.openInspector = function (repoName) {
    const repo = REPOS.find((r) => r.repoName === repoName);
    if (!repo) return;
    const body = document.getElementById("drawer-body");
    const title = document.getElementById("drawer-title");
    if (title) title.textContent = repo.repoName;
    if (!body) return;
    const gks = (repo.failedGatekeepers || []).map((g) => "<li>" + escHtml(g) + "</li>").join("") || "<li>All gatekeepers passed.</li>";
    const comps = (repo.components || []).slice(0, 8).map((c) => "<tr><td><code>" + escHtml(c.id) + "</code></td><td>" + escHtml(c.maturity) + "</td><td class='num'><b>" + Number(c.score).toFixed(2) + "</b></td></tr>").join("") || "<tr><td colspan='3'>No components recorded.</td></tr>";
    const imps = (repo.topImprovements || []).map((it) => "<li><span class='pill " + (it.priority === "P0" ? "bad": "warn") + "'>" + escHtml(it.priority) + "</span> " + escHtml(it.title) + "</li>").join("") || "<li>No open improvements.</li>";
    body.innerHTML =
      "<div class='kpi-grid' style='grid-template-columns:repeat(2,1fr);margin:0'>" +
      "<div class='kpi'><small>Score → Target</small><b>" + repo.staticScore.toFixed(2) + " → " + repo.targetScore.toFixed(2) + "</b><span class='sub'>Δ +" + repo.potentialGain.toFixed(2) + "</span></div>" +
      "<div class='kpi " + (repo.gatekeepersPassed ? "ok": "bad") + "'><small>Gate Verdict</small><b>" + escHtml(repo.tier) + "-Tier</b><span class='sub'>" + escHtml(repo.gateAction) + "</span></div></div>" +
      "<div class='panel' style='margin:0'><div class='panel-hdr'><h3>SQLite Trend (" + (repo.historyScores || []).length + " runs)</h3><span class='mono muted'>" + escHtml(repo.rubricFingerprint || "") + "</span></div>" + sparklineSvg(repo.historyScores) + "</div>" +
      "<div style='display:flex;flex-wrap:wrap;gap:6px'>" +
      "<a class='btn' href='/repos/" + escHtml(repo.repoName) + "/" + escHtml(repo.repoName) + "-feedback-report.html'>Open Full 5-Tab Report →</a>" +
      "<button class='btn ghost' onclick=\"rescoreRepo('" + escHtml(repo.repoName) + "', this)\">↻ Re-Scan</button>" +
      "<button class='btn ghost' onclick=\"runPrGate('" + escHtml(repo.repoName) + "', this)\">Run PR Gate</button>" +
      "<button class='btn ghost' onclick=\"runDiff('" + escHtml(repo.repoName) + "', this)\">Run Diff</button>" +
      "<button class='btn ghost' onclick=\"runSyncPlan('" + escHtml(repo.repoName) + "', this)\">Sync Plan</button></div>" +
      "<div id='drawer-api-out'></div>" +
      "<div><h4 style='margin:0 0 6px'>Components (" + (repo.components || []).length + ")</h4><table><thead><tr><th>Component</th><th>Maturity</th><th>Score</th></tr></thead><tbody>" + comps + "</tbody></table></div>" +
      "<div><h4 style='margin:0 0 6px'>Failing Gatekeepers</h4><ul class='checklist'>" + gks + "</ul></div>" +
      "<div><h4 style='margin:0 0 6px'>Top Focus Backlog</h4><ul class='checklist'>" + imps + "</ul></div>";
    document.getElementById("drawer-backdrop")?.classList.add("open");
    document.getElementById("inspector-drawer")?.classList.add("open");
  };

  window.closeInspector = function () {
    document.getElementById("drawer-backdrop")?.classList.remove("open");
    document.getElementById("inspector-drawer")?.classList.remove("open");
  };

  async function apiJson(url, method, body) {
    const opts = method ? { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) }: {};
    const r = await fetch(url, opts);
    const j = await r.json();
    if (!r.ok || j.ok === false) throw new Error(j.error || ("HTTP " + r.status));
    return j;
  }

  async function withBusy(btn, busyTxt, fn, errPrefix) {
    const orig = btn ? btn.textContent: "";
    if (btn) { btn.disabled = true; btn.textContent = busyTxt; }
    try { return await fn(); }
    catch (e) { toast((errPrefix || "") + e.message, "bad"); }
    finally { if (btn) { btn.disabled = false; btn.textContent = orig; } }
  }

  window.rescoreRepo = (name, btn) => withBusy(btn, "Scanning...", async () => {
    const j = await apiJson("/api/rescore", "POST", { repo: name });
    toast("Re-scanned " + name + " (" + Number(j.finalScore).toFixed(2) + "/10)", "ok");
    setTimeout(() => location.reload(), 650);
  }, "API error: ");

  window.runPrGate = (name, btn) => withBusy(btn, "Evaluating...", async () => {
    const j = await apiJson("/api/pr-gate", "POST", { repo: name });
    toast("PR Gate " + name + ": " + j.verdict + " (" + Number(j.score).toFixed(2) + ")", j.passed ? "ok": "bad");
    const box = document.getElementById("drawer-api-out") || document.getElementById("ops-api-out");
    if (box) box.innerHTML = "<pre class='gate-md'>" + escHtml(j.prCommentMarkdown || JSON.stringify(j, null, 2)) + "</pre>";
  }, "PR Gate error: ");

  window.runDiff = (name, btn) => withBusy(btn, "Diffing...", async () => {
    const j = await apiJson("/api/run-diff?repo=" + encodeURIComponent(name));
    const box = document.getElementById("drawer-api-out") || document.getElementById("ops-api-out");
    if (!j.hasDiff) {
      toast(name + ": " + (j.status || "INSUFFICIENT_HISTORY"), "");
      if (box) box.innerHTML = "<div class='panel' style='margin:0'>" + escHtml(j.note || "Only 1 run stored so far.") + "</div>";
      return;
    }
    const rows = [...(j.regressedCriteria || []), ...(j.improvedCriteria || [])].slice(0, 8)
      .map((c) => "<tr><td><code>" + escHtml(c.criterionId) + "</code></td><td class='num'>" + Number(c.prevScore).toFixed(2) + "</td><td class='num'>" + Number(c.currScore).toFixed(2) + "</td><td class='num'><b>" + (c.delta >= 0 ? "+": "") + Number(c.delta).toFixed(2) + "</b></td></tr>").join("") || "<tr><td colspan='4'>No criterion deltas (" + j.unchangedCount + " unchanged).</td></tr>";
    if (box) box.innerHTML = "<div class='panel' style='margin:0'><div class='panel-hdr'><h3>Run Diff (" + escHtml(j.status) + " · Δ " + (j.overallDelta >= 0 ? "+": "") + Number(j.overallDelta).toFixed(2) + ")</h3></div>" + (j.subtleNote ? "<p class='muted' style='font-size:11.5px'>" + escHtml(j.subtleNote) + "</p>": "") + "<table><thead><tr><th>Criterion</th><th>Prev</th><th>Curr</th><th>Δ</th></tr></thead><tbody>" + rows + "</tbody></table></div>";
    toast("Run diff loaded for " + name + " (" + j.status + ")", "ok");
  }, "Diff error: ");

  window.runSyncPlan = (name, btn) => withBusy(btn, "Planning...", async () => {
    const j = await apiJson("/api/sync-plan", "POST", { repo: name });
    toast("Dry-run sync plan saved (" + j.issuesCount + " draft issues)", "ok");
    const box = document.getElementById("drawer-api-out") || document.getElementById("ops-api-out");
    if (box) box.innerHTML = "<pre class='gate-md'>" + escHtml(JSON.stringify({ mode: j.mode, issuesCount: j.issuesCount, filesWritten: j.filesWritten }, null, 2)) + "</pre>";
  }, "Sync error: ");

  window.refreshModelRoute = async function () {
    const repo = document.getElementById("route-repo")?.value || (REPOS[0] && REPOS[0].repoName) || "";
    const vram = document.getElementById("route-vram")?.value || "";
    const disc = document.getElementById("route-disc")?.value || "engineering-design";
    try {
      const qs = new URLSearchParams({ repo: repo, discipline: disc });
      if (vram) qs.set("vram", vram);
      const j = await apiJson("/api/route-model?" + qs.toString());
      const el = document.getElementById("route-result");
      if (el) el.innerHTML = "<div class='router-slot'><small>Proposer Chair</small><b><code>" + escHtml(j.primaryChair) + "</code></b></div><div class='router-slot'><small>Adversarial Prosecutor</small><b><code>" + escHtml(j.adversarialProsecutor) + "</code></b></div><div class='router-slot'><small>Chief Arbiter</small><b><code>" + escHtml(j.chiefArbiter) + "</code></b></div><div class='router-slot'><small>Cross-Family / VRAM Fits</small><b>" + (j.crossFamilyVerified ? "Verified": "Single") + " · " + j.vramFitCount + "</b></div>";
      toast("Dynamic model route updated for " + repo, "ok");
    } catch (e) { toast("Route query error: " + e.message, "bad"); }
  };

  window.openScanManager = function () {
    window.showView("repos");
    document.getElementById("ws-path-input")?.focus();
  };

  window.addWorkspaceDir = function (btn) {
    const raw = (document.getElementById("ws-path-input")?.value || "").trim();
    if (!raw) return toast("Enter a local directory path first.", "bad");
    return withBusy(btn, "Adding...", async () => {
      const j = await apiJson("/api/workspaces", "POST", { path: raw });
      toast("Added workspace: " + j.workspace.name, "ok");
      setTimeout(() => location.reload(), 350);
    });
  };

  window.removeWorkspaceDir = (name, btn) => withBusy(btn, "×", async () => {
    await apiJson("/api/workspaces/remove", "POST", { name });
    toast("Removed " + name + " from session", "ok");
    setTimeout(() => location.reload(), 300);
  }, "Remove error: ");

  window.checkOllamaModels = function (btn) {
    const url = (document.getElementById("scan-ollama-url")?.value || "").trim();
    const pill = document.getElementById("ollama-status-pill");
    return withBusy(btn, "Checking...", async () => {
      const j = await apiJson("/api/ollama/status" + (url ? "?url=" + encodeURIComponent(url): ""));
      if (pill) {
        pill.className = "pill " + (j.reachable ? "ok": "warn");
        pill.textContent = j.reachable ? ("Connected · " + j.installedCount + " models"): "Ollama: Offline";
      }
      const names = (j.models || []).map((m) => m.name).filter(Boolean);
      const fill = (id, autoLbl, pref) => {
        const sel = document.getElementById(id);
        if (!sel) return;
        const opts = ['<option value="">' + escHtml(autoLbl) + (pref ? " (" + escHtml(pref) + ")": "") + "</option>"];
        Array.from(new Set([...(pref ? [pref]: []), ...names])).forEach((n) => opts.push('<option value="' + escHtml(n) + '">' + escHtml(n) + "</option>"));
        sel.innerHTML = opts.join("");
      };
      fill("scan-primary-model", "Auto", j.recommendedPrimary);
      fill("scan-adv-model", "Auto", j.recommendedAdversarial);
      toast(j.reachable ? ("Ollama reachable: " + j.installedCount + " model(s)"): "Ollama offline at " + (url || "127.0.0.1:11434"), j.reachable ? "ok": "");
    }, "Ollama check error: ");
  };

  window.launchManagedScan = async function (btn) {
    const out = document.getElementById("scan-job-status"), orig = btn ? btn.textContent: "", g = (id) => document.getElementById(id)?.value || "";
    const payload = { repo: g("scan-repo-sel"), profile: g("scan-profile") || "comprehensive", mode: g("scan-mode") || "static", maxBatches: g("scan-batches") || "4", ollamaUrl: g("scan-ollama-url").trim(), primaryModel: g("scan-primary-model"), adversarialModel: g("scan-adv-model"), asyncRun: true };
    const doneBtn = () => { if (btn) { btn.disabled = false; btn.textContent = orig; } };
    if (btn) { btn.disabled = true; btn.textContent = "Running..."; }
    if (out) out.textContent = "Launching " + payload.mode + " (" + payload.profile + ") scan on " + payload.repo + "...";
    try {
      const j = await apiJson("/api/scan", "POST", payload), jobId = j.job.jobId;
      const poll = async () => {
        try {
          const pj = await apiJson("/api/scan?jobId=" + encodeURIComponent(jobId));
          if (pj.status === "queued" || pj.status === "running") {
            if (out) out.textContent = "[" + jobId + "] " + pj.stage + "...";
            return setTimeout(poll, 800);
          }
          const res = pj.result || {};
          if (pj.status === "completed") {
            if (out) out.innerHTML = "[" + escHtml(jobId) + "] Complete: <b>" + Number(res.finalScore || 0).toFixed(2) + "/10</b> (" + escHtml(res.tier) + "-Tier) · <a class='btn xs ghost' href='" + escHtml(res.reportUrl || "#") + "'>Open 5-Tab Report →</a>";
            toast("Scan completed for " + pj.repo + " (" + Number(res.finalScore || 0).toFixed(2) + "/10)", "ok");
          } else {
            if (out) out.textContent = "[" + jobId + "] Failed: " + (pj.error || "Unknown error");
            toast("Scan failed: " + (pj.error || "Error"), "bad");
          }
        } catch (e) { if (out) out.textContent = "Poll error: " + e.message; }
        doneBtn();
      };
      setTimeout(poll, 400);
    } catch (e) { if (out) out.textContent = "Error: " + e.message; toast(e.message, "bad"); doneBtn(); }
  };

  function buildPaletteItems(q) {
    const items = [
      { label: "Add Target Directory / Run Ollama Scan", hint: "repos", fn: () => window.openScanManager() },
      ...Object.entries(VIEW_TITLES).map(([id, label]) => ({ label: "Go to: " + label.replace("Agentic Scorecard / ", ""), hint: id, fn: () => window.showView(id) })),
      ...REPOS.map((r) => ({ label: "Inspect Repo: " + r.repoName + " (" + r.staticScore.toFixed(2) + ")", hint: r.tier + "-Tier", fn: () => window.openInspector(r.repoName) })),
      ...REPOS.map((r) => ({ label: "Run PR Gate: " + r.repoName, hint: "API", fn: () => window.runPrGate(r.repoName) })),
      { label: "Toggle Dark / Light Theme", hint: "UI", fn: () => window.toggleTheme() },
      { label: "Print / Export PDF Report", hint: "Print", fn: () => window.print() },
    ];
    const low = (q || "").toLowerCase();
    return low ? items.filter((it) => it.label.toLowerCase().includes(low) || it.hint.toLowerCase().includes(low)) : items;
  }

  function renderPalette() {
    const list = document.getElementById("pal-list");
    const q = document.getElementById("pal-input")?.value || "";
    const filtered = buildPaletteItems(q).slice(0, 14);
    if (palIdx >= filtered.length) palIdx = Math.max(0, filtered.length - 1);
    if (!list) return;
    list.innerHTML = "";
    filtered.forEach((it, idx) => {
      const b = document.createElement("button");
      b.className = "pal-item" + (idx === palIdx ? " sel": "");
      b.innerHTML = "<span>" + escHtml(it.label) + "</span><span class='pill mut'>" + escHtml(it.hint) + "</span>";
      b.onclick = () => { window.closePalette(); it.fn(); };
      list.appendChild(b);
    });
    list._items = filtered;
  }

  window.openPalette = function () {
    document.getElementById("pal-backdrop")?.classList.add("open");
    document.getElementById("cmd-palette")?.classList.add("open");
    const inp = document.getElementById("pal-input");
    if (inp) { inp.value = ""; inp.focus(); }
    palIdx = 0;
    renderPalette();
  };

  window.closePalette = function () {
    document.getElementById("pal-backdrop")?.classList.remove("open");
    document.getElementById("cmd-palette")?.classList.remove("open");
  };

  document.getElementById("pal-input")?.addEventListener("input", () => { palIdx = 0; renderPalette(); });
  document.addEventListener("keydown", (ev) => {
    const palOpen = document.getElementById("cmd-palette")?.classList.contains("open");
    if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "k") {
      ev.preventDefault();
      palOpen ? window.closePalette() : window.openPalette();
      return;
    }
    if (ev.key === "Escape") { window.closePalette(); window.closeInspector(); return; }
    if (palOpen) {
      const items = document.getElementById("pal-list")?._items || [];
      if (ev.key === "ArrowDown") { ev.preventDefault(); palIdx = (palIdx + 1) % Math.max(1, items.length); renderPalette(); }
      else if (ev.key === "ArrowUp") { ev.preventDefault(); palIdx = (palIdx - 1 + Math.max(1, items.length)) % Math.max(1, items.length); renderPalette(); }
      else if (ev.key === "Enter" && items[palIdx]) { ev.preventDefault(); window.closePalette(); items[palIdx].fn(); }
    }
  });

  function applyHash() {
    const raw = (window.location.hash || "").replace(/^#/, "");
    if (!raw) return;
    const p = new URLSearchParams(raw);
    const v = p.get("view");
    if (v && document.getElementById("view-" + v)) window.showView(v, null, true);
    const r = p.get("repo");
    if (r) window.openInspector(r);
  }
  window.addEventListener("hashchange", applyHash);
  applyHash();
})();
