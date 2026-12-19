/**
 * Client-side vanilla JS for docs/site/index.html:
 * pipeline stage switcher, rubric search/tier filtering, live counter, expand-all,
 * mobile nav drawer, editorial <dialog> lightbox, universal copy buttons, scroll-spy,
 * and dark/light theme toggle.
 */

export function renderSiteInteractiveScript(platesJson, stagesJson) {
  return `
    (function () {
      var PLATES = ${platesJson};
      var STAGES = ${stagesJson};
      var activeTier = 'ALL';
      var activePlate = 0;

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

      function applyCatalogFilter() {
        var q = (document.getElementById('disc-filter')?.value || '').toLowerCase().trim();
        var rows = document.querySelectorAll('#disc-table tbody tr');
        var shown = 0;
        var crits = 0;
        var tierCrits = 0;
        rows.forEach(function (tr) {
          var txt = (tr.getAttribute('data-search') || tr.textContent || '').toLowerCase();
          var scope = tr.getAttribute('data-scope') || 'core';
          var tiers = (tr.getAttribute('data-tiers') || '').split(',');
          var isExt = tr.getAttribute('data-ext') === '1';
          var tierOk = activeTier === 'ALL'
            || (activeTier === 'EXT' ? isExt
              : (activeTier === 'lite' || activeTier === 'standard') ? (scope === 'core' && tiers.indexOf(activeTier) !== -1)
              : scope === activeTier);
          var vis = tierOk && (!q || txt.indexOf(q) !== -1);
          tr.style.display = vis ? '' : 'none';
          if (vis) {
            shown += 1;
            crits += Number(tr.getAttribute('data-crits') || 0);
            if (activeTier === 'lite') tierCrits += Number(tr.getAttribute('data-lite-crits') || 0);
            if (activeTier === 'standard') tierCrits += Number(tr.getAttribute('data-std-crits') || 0);
          }
        });
        var cntEl = document.getElementById('catalog-count');
        if (cntEl) {
          var critNote = (activeTier === 'lite' || activeTier === 'standard')
            ? tierCrits + ' ' + activeTier + ' criteria'
            : crits + ' criteria';
          cntEl.textContent = 'Showing ' + shown + ' of ' + rows.length + ' disciplines (' + critNote + ')';
        }
      }

      window.filterCatalog = applyCatalogFilter;
      window.filterSiteTier = function (tier, btn) {
        activeTier = tier || 'ALL';
        document.querySelectorAll('.filter-bar .btn-filter').forEach(function (b) { b.classList.remove('active'); });
        if (btn) btn.classList.add('active');
        applyCatalogFilter();
      };
      window.filterSiteBd = function (tier) { window.filterSiteTier(tier); };

      window.toggleAllCriteria = function (btn) {
        var dets = Array.from(document.querySelectorAll('#disc-table tbody tr')).filter(function (r) { return r.style.display !== 'none'; }).map(function (r) { return r.querySelector('details.crit-det'); }).filter(Boolean);
        var openAny = dets.some(function (d) { return !d.open; });
        dets.forEach(function (d) { d.open = openAny; });
        if (btn) btn.textContent = openAny ? 'Collapse All Criteria' : 'Expand All Criteria';
      };

      var dlg = document.getElementById('plate-lightbox');
      function renderPlate(idx) {
        if (!PLATES.length || !dlg) return;
        activePlate = (idx + PLATES.length) % PLATES.length;
        var p = PLATES[activePlate];
        var src = '../assets/screenshots/' + p.file;
        document.getElementById('lb-img').src = src;
        document.getElementById('lb-img').alt = p.alt;
        document.getElementById('lb-fig').textContent = p.fig + ' \u2014 ' + p.alt;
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
      if (mobBtn && mobNav) {
        mobBtn.addEventListener('click', function () {
          var isOpen = mobNav.classList.toggle('open');
          mobBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        });
        mobNav.querySelectorAll('a').forEach(function (a) {
          a.addEventListener('click', function () {
            mobNav.classList.remove('open');
            mobBtn.setAttribute('aria-expanded', 'false');
          });
        });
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
          var codeEl = btn.closest('.code-copy-box')?.querySelector('code');
          if (!codeEl || !navigator.clipboard) return;
          var orig = btn.textContent;
          navigator.clipboard.writeText(codeEl.textContent || '').then(function () {
            btn.textContent = 'Copied';
            setTimeout(function () { btn.textContent = orig; }, 1600);
          });
        });
      });

      if ('IntersectionObserver' in window) {
        var links = Array.from(document.querySelectorAll('.desktop-nav .nav-link'));
        var obs = new IntersectionObserver(function (entries) {
          entries.forEach(function (en) {
            if (!en.isIntersecting) return;
            var id = '#' + en.target.id;
            links.forEach(function (l) { l.classList.toggle('active', l.getAttribute('href') === id); });
          });
        }, { rootMargin: '-25% 0px -65% 0px' });
        document.querySelectorAll('main section[id]').forEach(function (s) { obs.observe(s); });
      }
    })();
  `;
}
