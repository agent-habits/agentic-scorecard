(function () {
  "use strict";
  let RUBRIC_CACHE = null;

  function toastMsg(msg, kind) {
    if (typeof window.showToast === "function") window.showToast(msg, kind);
    const box = document.getElementById("toast-stack");
    if (!box) return;
    const d = document.createElement("div");
    d.className = "toast " + (kind || "ok");
    d.textContent = msg;
    box.appendChild(d);
    setTimeout(() => d.remove(), 3600);
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
  }

  function activeRepo(selId) {
    const el = document.getElementById(selId || "wb-repo-sel") || document.getElementById("wb-repo-sel");
    return el ? el.value : "";
  }

  function renderDiffHtml(raw) {
    return String(raw || "").split("\n").map((ln) => {
      if (ln.startsWith("+") && !ln.startsWith("+++")) return "<span class='diff-add'>" + esc(ln) + "</span>";
      if (ln.startsWith("-") && !ln.startsWith("---")) return "<span class='diff-del'>" + esc(ln) + "</span>";
      return esc(ln);
    }).join("\n");
  }

  window.showSuggestedDiff = function (critId, title, encodedDiff) {
    const meta = document.getElementById("wb-diff-meta");
    const box = document.getElementById("wb-diff-box");
    const txt = decodeURIComponent(encodedDiff || "");
    if (meta) meta.innerHTML = "<strong>" + esc(critId) + "</strong> — " + esc(title);
    if (box) box.innerHTML = renderDiffHtml(txt);
  };

  window.copyWbDiff = function () {
    const box = document.getElementById("wb-diff-box");
    if (box && navigator.clipboard) navigator.clipboard.writeText(box.textContent || "");
    toastMsg("Suggested patch copied to clipboard", "ok");
  };

  window.renderRubricList = function () {
    const host = document.getElementById("wb-rubric-list");
    if (!host || !RUBRIC_CACHE) return;
    const q = (document.getElementById("wb-search")?.value || "").toLowerCase().trim();
    const html = (RUBRIC_CACHE.disciplines || []).map((d) => {
      const crits = (d.criteria || []).filter((c) => !q || c.id.toLowerCase().includes(q) || c.title.toLowerCase().includes(q) || d.id.toLowerCase().includes(q));
      if (q && crits.length === 0) return "";
      const tag = d.autoDetected ? "<span class='pill ok'>AUTO-DETECTED</span>" : (d.scope === "core" ? "<span class='pill mut'>CORE</span>" : "<span class='pill mut'>CATALOG</span>");
      const rows = crits.slice(0, 12).map((c) =>
        "<div class='wb-crit-row'><div><code>" + esc(c.id) + "</code> <span>" + esc(c.title) + "</span></div>" +
        "<div class='btn-group'><span class='pill mut'>" + esc(c.tiers.join("/")) + "</span>" +
        "<button class='btn xs ghost' onclick=\"showSuggestedDiff('" + esc(c.id) + "','" + esc(c.title.replace(/'/g, "")) + "','" + encodeURIComponent(c.suggestedDiff) + "')\">Diff</button></div></div>"
      ).join("");
      return "<details class='wb-disc'" + (d.enabled ? " open" : "") + "><summary>" +
        "<label class='wb-check' onclick='event.stopPropagation()'><input type='checkbox' class='wb-disc-chk' data-disc='" + esc(d.id) + "'" + (d.enabled ? " checked" : "") + "/> <b>" + esc(d.title) + "</b></label>" +
        "<div class='btn-group'>" + tag + "<span class='pill mut'>" + d.criteriaCount + " criteria</span></div></summary>" + rows + "</details>";
    }).join("");
    host.innerHTML = html || "<div class='muted'>No matching rubric criteria found.</div>";
  };

  window.filterRubricCatalog = function () { window.renderRubricList(); };

  window.loadRubricStudio = async function (repo) {
    const rname = repo || activeRepo("wb-repo-sel");
    if (!rname) return;
    try {
      const r = await fetch("/api/rubric-catalog?repo=" + encodeURIComponent(rname));
      const j = await r.json();
      RUBRIC_CACHE = j;
      const cfg = j.config || {};
      const s = (id, v) => { const el = document.getElementById(id); if (el && v != null) el.value = String(v); };
      const c = (id, v) => { const el = document.getElementById(id); if (el) el.checked = Boolean(v); };
      s("wb-profile", cfg.profile || "comprehensive");
      s("wb-strict", cfg.uiStrictness || "strict");
      s("wb-horizon", cfg.uiHorizon || "inc");
      s("wb-min-score", cfg.minimumPassScore || 6.5);
      s("wb-max-lines", cfg.maxFileLines || 350);
      c("wb-autodetect", cfg.autoDetectedEnabled !== false);
      c("wb-block-reg", cfg.blockOnRegression !== false);
      const cp = document.getElementById("wb-cfg-path");
      if (cp) cp.textContent = cfg.configPath || "agentic-scorecard.config.json";
      const cnt = document.getElementById("wb-crit-cnt");
      if (cnt) cnt.textContent = String(j.totalCriteria || 149);
      const arch = document.getElementById("wb-arch-tags");
      if (arch) arch.innerHTML = "<span class='muted' style='font-size:11.5px'>Detected Archetypes:</span> " + (cfg.detectedArchetypes || []).map((a) => "<span class='pill ok'>" + esc(a) + "</span>").join(" ");
      window.renderRubricList();
    } catch (e) { toastMsg("Rubric load error: " + e.message, "bad"); }
  };

  window.saveRepoConfig = async function (rescan, btn) {
    const rname = activeRepo("wb-repo-sel");
    if (!rname) return;
    const disabled = Array.from(document.querySelectorAll(".wb-disc-chk")).filter((el) => !el.checked).map((el) => el.dataset.disc);
    const payload = {
      repo: rname,
      rescan: Boolean(rescan),
      updates: {
        profile: document.getElementById("wb-profile")?.value || "comprehensive",
        scoringStrictness: document.getElementById("wb-strict")?.value || "strict",
        planningHorizon: document.getElementById("wb-horizon")?.value || "inc",
        minimumPassScore: Number(document.getElementById("wb-min-score")?.value || 6.5),
        maxFileLines: Number(document.getElementById("wb-max-lines")?.value || 350),
        autoDetectedEnabled: Boolean(document.getElementById("wb-autodetect")?.checked),
        blockOnRegression: Boolean(document.getElementById("wb-block-reg")?.checked),
        disabledDisciplines: disabled,
      },
    };
    if (btn) btn.disabled = true;
    try {
      const r = await fetch("/api/repo-config", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const j = await r.json();
      if (!r.ok || j.ok === false) throw new Error(j.error || "Save failed");
      toastMsg(rescan ? ("Saved & rescanned " + rname + ": " + Number(j.rescoredFinalScore || 0).toFixed(2)) : ("Saved config for " + rname), "ok");
      if (rescan) setTimeout(() => location.reload(), 900);
    } catch (e) { toastMsg(e.message, "bad"); } finally { if (btn) btn.disabled = false; }
  };

  window.runTriageAction = async function (repo, compPath, action, rescan, btn) {
    if (btn) btn.disabled = true;
    try {
      const r = await fetch("/api/triage-action", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ repo, componentPath: compPath, action, rescan: Boolean(rescan) }) });
      const j = await r.json();
      if (!r.ok || j.ok === false) throw new Error(j.error || "Triage failed");
      toastMsg("Applied `" + action + "` on `" + compPath + "`" + (rescan ? " & rescanned" : ""), "ok");
      if (rescan) setTimeout(() => location.reload(), 900);
    } catch (e) { toastMsg(e.message, "bad"); } finally { if (btn) btn.disabled = false; }
  };

  window.loadIntegrationsHub = async function (repo) {
    const rname = repo || activeRepo("int-repo-sel") || activeRepo("wb-repo-sel");
    const host = document.getElementById("int-cards");
    if (!rname || !host) return;
    try {
      const r = await fetch("/api/integrations?repo=" + encodeURIComponent(rname));
      const j = await r.json();
      host.innerHTML = (j.integrations || []).map((it) => {
        const cls = it.status === "ACTIVE" ? "ok" : (it.status === "CONFIGURABLE" ? "warn" : (it.status === "INVALID" ? "bad" : "mut"));
        return "<div class='stub-card'><div class='panel-hdr'><h4>" + esc(it.name) + "</h4><span class='pill " + cls + "'>" + esc(it.status) + "</span></div>" +
          "<div class='muted' style='font-size:12px;margin-bottom:8px'>" + esc(it.detail) + "</div>" +
          "<div style='display:flex;justify-content:space-between;align-items:center;gap:8px'><span class='pill mut'>" + esc(it.category) + "</span><code>" + esc(it.template) + "</code></div></div>";
      }).join("");
    } catch (e) { toastMsg("Integrations load error: " + e.message, "bad"); }
  };

  window.downloadOfflineZip = function () {
    const rname = activeRepo("int-repo-sel") || activeRepo("wb-repo-sel");
    const params = new URLSearchParams();
    if (rname) params.set("repo", rname);
    const tier = document.getElementById("zip-tier")?.value;
    if (tier) params.set("tier", tier);
    const discs = (document.getElementById("zip-disciplines")?.value || "").trim();
    if (discs) params.set("disciplines", discs);
    const chk = (id, key) => {
      const el = document.getElementById(id);
      if (el) params.set(key, el.checked ? "1" : "0");
    };
    chk("zip-inc-agents", "agents");
    chk("zip-inc-templates", "templates");
    chk("zip-inc-docs", "docs");
    window.location.href = "/api/export-zip?" + params.toString();
  };

  document.addEventListener("DOMContentLoaded", function () {
    loadRubricStudio();
    loadIntegrationsHub();
  });
})();
