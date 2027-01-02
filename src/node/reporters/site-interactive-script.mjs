/**
 * Client-side vanilla JS for Agentic Scorecard's layered static docs site:
 * depth-aware lightbox (with counter), Escape/outside-click mobile nav, clipboard fallback
 * with aria-live feedback, pipeline switcher, index/discipline filters, and hash auto-open.
 * Scroll-spy is strictly scoped to index.html only.
 */

export function renderSiteInteractiveScript({
  plates = [],
  stages = [],
  depth = 0,
  isHome = false,
  enableRubricIndex = false,
  enableDisciplinePage = false
} = {}) {
  const shotBase = depth === 1 ? '../../assets/screenshots/' : '../assets/screenshots/';
  const platesJson = JSON.stringify(plates);
  const stagesJson = JSON.stringify(stages);

  const spyBlock = isHome
    ? `
      if ('IntersectionObserver' in window) {
        var spyLinks = Array.from(document.querySelectorAll('.desktop-nav .nav-link'));
        var obs = new IntersectionObserver(function (entries) {
          entries.forEach(function (en) {
            if (!en.isIntersecting) return;
            var id = '#' + en.target.id;
            spyLinks.forEach(function (l) { if ((l.getAttribute('href') || '').charAt(0) === '#') l.classList.toggle('active', l.getAttribute('href') === id); });
          });
        }, { rootMargin: '-25% 0px -65% 0px' });
        document.querySelectorAll('main section[id]').forEach(function (s) { obs.observe(s); });
      }`
    : '';

  const rubricIndexBlock = enableRubricIndex
    ? `
      var activeScope = 'ALL';
      var idxCache = null;
      var idxLoading = false;
      function applyDiscCards() {
        var q = (document.getElementById('rubric-global-search')?.value || '').toLowerCase().trim();
        var cards = document.querySelectorAll('.disc-card');
        var shown = 0;
        var crits = 0;
        cards.forEach(function (c) {
          var scope = c.getAttribute('data-scope') || 'core';
          var isExt = c.getAttribute('data-ext') === '1';
          var hasNoLlm = c.getAttribute('data-nollm') === '1';
          var txt = (c.getAttribute('data-search') || c.textContent || '').toLowerCase();
          var scopeOk = activeScope === 'ALL' || (activeScope === 'EXT' ? isExt : activeScope === 'nollm' ? hasNoLlm : scope === activeScope);
          var vis = scopeOk && (!q || txt.indexOf(q) !== -1);
          c.style.display = vis ? '' : 'none';
          if (vis) { shown += 1; crits += Number(c.getAttribute('data-crits') || 0); }
        });
        var cnt = document.getElementById('rubric-index-count');
        if (cnt) cnt.textContent = 'Showing ' + shown + ' of ' + cards.length + ' disciplines (' + crits + ' criteria)';
        var resBox = document.getElementById('rubric-search-results');
        if (!resBox) return;
        if (!q || q.length < 2) { resBox.innerHTML = ''; resBox.hidden = true; return; }
        function renderHits(list) {
          var hits = list.filter(function (it) {
            return (it.id + ' ' + it.title + ' ' + (it.summary || '') + ' ' + (it.domainTitle || '') + ' ' + (it.standards || []).join(' ')).toLowerCase().indexOf(q) !== -1;
          }).slice(0, 12);
          if (!hits.length) { resBox.innerHTML = '<li style="padding:0.65rem 0.9rem;color:var(--ink-3);font-size:0.84rem">No matching criteria found.</li>'; resBox.hidden = false; return; }
          resBox.innerHTML = hits.map(function (it) {
            var safe = function (v) { return String(v || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
            return '<li><a href="rubrics/' + safe(it.discId) + '.html#' + safe(it.id) + '"><code>' + safe(it.id) + '</code> <strong>' + safe(it.title) + '</strong> <span class="tag-mono">' + safe(it.mode || 'static') + '</span><br><span style="color:var(--ink-3);font-size:0.8rem">' + safe(it.summary || it.domainTitle) + '</span></a></li>';
          }).join('');
          resBox.hidden = false;
        }
        if (idxCache) { renderHits(idxCache); return; }
        if (!idxLoading && typeof fetch === 'function') {
          idxLoading = true;
          fetch('rubrics/search-index.json').then(function (r) { return r.ok ? r.json() : []; }).then(function (data) {
            idxCache = Array.isArray(data) ? data : [];
            idxLoading = false;
            renderHits(idxCache);
          }).catch(function () { idxLoading = false; idxCache = []; });
        }
      }
      window.filterRubricIndex = applyDiscCards;
      window.setRubricIndexFilter = function (scope, btn) {
        activeScope = scope || 'ALL';
        document.querySelectorAll('.filter-bar .btn-filter').forEach(function (b) { b.classList.remove('active'); });
        if (btn) btn.classList.add('active');
        applyDiscCards();
      };
      window.clearRubricIndexSearch = function () {
        var inp = document.getElementById('rubric-global-search');
        if (inp) inp.value = '';
        activeScope = 'ALL';
        document.querySelectorAll('.filter-bar .btn-filter').forEach(function (b) { b.classList.toggle('active', b.getAttribute('data-filter') === 'ALL'); });
        applyDiscCards();
      };`
    : '';

  const discPageBlock = enableDisciplinePage
    ? `
      var activeCritFilter = 'ALL';
      function applyCritFilter() {
        var q = (document.getElementById('disc-crit-filter')?.value || '').toLowerCase().trim();
        var cards = document.querySelectorAll('details.crit-card');
        var shown = 0;
        cards.forEach(function (el) {
          var tiers = (el.getAttribute('data-tiers') || '').split(',');
          var isExt = el.getAttribute('data-ext') === '1';
          var isGk = el.getAttribute('data-gk') === '1';
          var isNoLlm = el.getAttribute('data-nollm') === '1';
          var txt = (el.getAttribute('data-search') || el.textContent || '').toLowerCase();
          var fOk = activeCritFilter === 'ALL'
            || (activeCritFilter === 'EXT' ? isExt
              : activeCritFilter === 'gatekeeper' ? isGk
              : activeCritFilter === 'nollm' ? isNoLlm
              : tiers.indexOf(activeCritFilter) !== -1);
          var vis = fOk && (!q || txt.indexOf(q) !== -1);
          el.style.display = vis ? '' : 'none';
          if (vis) shown += 1;
        });
        document.querySelectorAll('section[data-domain-sec]').forEach(function (sec) {
          var anyVis = Array.from(sec.querySelectorAll('details.crit-card')).some(function (c) { return c.style.display !== 'none'; });
          sec.style.display = anyVis ? '' : 'none';
        });
        var cnt = document.getElementById('disc-crit-count');
        if (cnt) cnt.textContent = 'Showing ' + shown + ' of ' + cards.length + ' criteria';
      }
      window.filterDisciplineCriteria = applyCritFilter;
      window.setDisciplineFilter = function (f, btn) {
        activeCritFilter = f || 'ALL';
        document.querySelectorAll('.filter-bar .btn-filter').forEach(function (b) { b.classList.remove('active'); });
        if (btn) btn.classList.add('active');
        applyCritFilter();
      };
      window.clearDisciplineFilter = function () {
        var inp = document.getElementById('disc-crit-filter');
        if (inp) inp.value = '';
        activeCritFilter = 'ALL';
        document.querySelectorAll('.filter-bar .btn-filter').forEach(function (b) { b.classList.toggle('active', b.getAttribute('data-filter') === 'ALL'); });
        applyCritFilter();
      };
      window.toggleAllCriteria = function (btn) {
        var dets = Array.from(document.querySelectorAll('details.crit-card')).filter(function (d) { return d.style.display !== 'none'; });
        var openAny = dets.some(function (d) { return !d.open; });
        dets.forEach(function (d) { d.open = openAny; });
        if (btn) btn.textContent = openAny ? 'Collapse All' : 'Expand All';
      };
      function openHashCriterion() {
        var h = (location.hash || '').replace(/^#/, '');
        if (!h) return;
        var el = document.getElementById(h);
        if (el && el.tagName === 'DETAILS') {
          el.style.display = '';
          el.open = true;
          el.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }
      openHashCriterion();
      window.addEventListener('hashchange', openHashCriterion);`
    : '';

  return `
    (function () {
      var PLATES = ${platesJson};
      var STAGES = ${stagesJson};
      var SHOT_BASE = '${shotBase}';
      var activePlate = 0;

      function announce(msg) {
        var live = document.getElementById('copy-live-region');
        if (!live) return;
        live.textContent = '';
        setTimeout(function () { live.textContent = msg; }, 20);
      }

      function copyText(text, btn, doneLabel) {
        var orig = btn.getAttribute('data-orig-label') || btn.textContent;
        btn.setAttribute('data-orig-label', orig);
        function ok() {
          btn.textContent = doneLabel || 'Copied';
          announce('Copied to clipboard');
          setTimeout(function () { btn.textContent = orig; }, 1600);
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(ok).catch(function () { fallbackCopy(text, ok); });
        } else {
          fallbackCopy(text, ok);
        }
      }
      function fallbackCopy(text, done) {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand('copy'); done(); } catch (_) {}
        document.body.removeChild(ta);
      }

      window.selectPipelineStage = function (idx) {
        if (!STAGES.length) return;
        var st = STAGES[Math.max(0, Math.min(idx, STAGES.length - 1))];
        document.querySelectorAll('[data-stage-btn]').forEach(function (btn) {
          var isOn = Number(btn.getAttribute('data-stage-btn')) === idx;
          btn.classList.toggle('active', isOn);
          btn.setAttribute('aria-selected', isOn ? 'true' : 'false');
        });
        document.querySelectorAll('g[data-stage]').forEach(function (g) {
          g.classList.toggle('is-active', Number(g.getAttribute('data-stage')) === idx);
        });
        var lbl = document.getElementById('pipeline-stage-label');
        var txt = document.getElementById('pipeline-stage-text');
        if (lbl) lbl.textContent = 'Stage ' + st.num + ' \u00B7 ' + st.label;
        if (txt) txt.textContent = st.note;
      };

      var dlg = document.getElementById('plate-lightbox');
      function renderPlate(idx) {
        if (!PLATES.length || !dlg) return;
        activePlate = (idx + PLATES.length) % PLATES.length;
        var p = PLATES[activePlate];
        var src = SHOT_BASE + p.file;
        document.getElementById('lb-img').src = src;
        document.getElementById('lb-img').alt = p.alt;
        document.getElementById('lb-fig').textContent = p.fig + ' (' + (activePlate + 1) + ' / ' + PLATES.length + ') \u2014 ' + p.alt;
        document.getElementById('lb-caption').textContent = p.caption;
        document.getElementById('lb-raw').href = src;
      }
      window.openLightbox = function (idx) {
        if (!dlg || typeof dlg.showModal !== 'function') return true;
        renderPlate(idx);
        dlg.showModal();
        return false;
      };
      window.stepLightbox = function (delta) { renderPlate(activePlate + delta); };
      window.closeLightbox = function () { if (dlg && dlg.open) dlg.close(); };
      if (dlg) {
        dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
        document.addEventListener('keydown', function (e) {
          if (!dlg.open) return;
          if (e.key === 'ArrowRight') renderPlate(activePlate + 1);
          if (e.key === 'ArrowLeft') renderPlate(activePlate - 1);
        });
      }

      var mobBtn = document.getElementById('mobile-menu-toggle');
      var mobNav = document.getElementById('mobile-nav');
      function closeMob() {
        if (mobNav && mobBtn) { mobNav.classList.remove('open'); mobBtn.setAttribute('aria-expanded', 'false'); }
      }
      if (mobBtn && mobNav) {
        mobBtn.addEventListener('click', function (e) {
          e.stopPropagation();
          var isOpen = mobNav.classList.toggle('open');
          mobBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        });
        mobNav.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', closeMob); });
        document.addEventListener('click', function (e) { if (mobNav.classList.contains('open') && !mobNav.contains(e.target) && e.target !== mobBtn) closeMob(); });
        document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMob(); });
      }

      var themeBtn = document.getElementById('theme-toggle-btn');
      if (themeBtn) {
        themeBtn.addEventListener('click', function () {
          var next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
          document.documentElement.setAttribute('data-theme', next);
          localStorage.setItem('theme', next);
        });
      }

      document.querySelectorAll('.copy-btn').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var explicit = btn.getAttribute('data-copy-text');
          if (explicit) { copyText(explicit, btn, 'Copied Link'); return; }
          var codeEl = btn.closest('.code-copy-box')?.querySelector('code');
          if (codeEl) copyText(codeEl.textContent || '', btn, 'Copied');
        });
      });
${rubricIndexBlock}${discPageBlock}${spyBlock}
    })();
  `;
}
