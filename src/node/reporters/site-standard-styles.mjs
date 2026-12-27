/**
 * "The Standard" editorial stylesheet for the Agentic Scorecard GitHub Pages docs site.
 * Mirrors https://agent-habits.github.io/ visual system 1:1 (paper, ink, regal seal,
 * Scotch double rules, Source Serif 4 + IBM Plex, booktabs tables, borderless identifiers).
 */

export function renderStandardSiteStyles() {
  return `
    :root {
      --font-serif: 'Source Serif 4', 'Source Serif Pro', Georgia, 'Times New Roman', serif;
      --font-sans: 'IBM Plex Sans', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif;
      --font-mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;

      --paper: #fcfcfa;
      --paper-2: #f3f3ef;
      --paper-3: #e9e9e3;
      --ink: #141414;
      --ink-2: #333331;
      --ink-3: #6b6b66;
      --rule: #d9d9d2;
      --rule-strong: #141414;

      --seal: #8a1c2e;
      --seal-ink: #6e1524;
      --seal-wash: rgba(138, 28, 46, 0.06);
      --header-h: 60px;
    }

    [data-theme="dark"] {
      --paper: #111111;
      --paper-2: #1a1a19;
      --paper-3: #242423;
      --ink: #ecebe6;
      --ink-2: #c9c8c1;
      --ink-3: #a09f97;
      --rule: #2e2e2c;
      --rule-strong: #ecebe6;
      --seal: #d9727f;
      --seal-ink: #e9939e;
      --seal-wash: rgba(217, 114, 127, 0.08);
    }

    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html {
      font-family: var(--font-sans); color: var(--ink); background: var(--paper);
      scroll-behavior: smooth; scroll-padding-top: calc(var(--header-h) + 1.5rem);
      -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;
      text-rendering: optimizeLegibility; font-feature-settings: 'kern', 'liga';
    }
    body { min-height: 100vh; display: flex; flex-direction: column; line-height: 1.6; font-size: 1rem; background: var(--paper); color: var(--ink); overflow-x: hidden; }
    ::selection { background: var(--seal); color: var(--paper); }
    :focus-visible { outline: 2px solid var(--seal); outline-offset: 2px; }
    a { color: var(--ink); text-decoration: underline; text-decoration-color: var(--seal); text-decoration-thickness: 1px; text-underline-offset: 0.2em; transition: color 0.12s ease, text-decoration-color 0.12s ease; }
    a:hover { color: var(--seal); text-decoration-thickness: 2px; }
    img, svg { display: block; max-width: 100%; }
    button { font-family: inherit; cursor: pointer; border: none; background: none; color: inherit; }

    .skip-link { position: absolute; left: -9999px; top: 0; z-index: 200; padding: 0.65rem 1rem; background: var(--ink); color: var(--paper); font-family: var(--font-mono); font-size: 0.78rem; text-decoration: none; }
    .skip-link:focus { left: 0.75rem; top: 0.75rem; color: var(--paper); }

    h1, h2, h3, h4 { font-family: var(--font-serif); color: var(--ink); font-weight: 600; line-height: 1.2; letter-spacing: -0.005em; font-optical-sizing: auto; }
    p { margin-bottom: 1.15rem; color: var(--ink-2); }
    strong { color: var(--ink); font-weight: 600; }
    code, kbd { font-family: var(--font-mono); font-size: 0.86em; background: var(--paper-2); color: var(--ink); border: 1px solid var(--rule); padding: 0.08em 0.35em; border-radius: 0; overflow-wrap: anywhere; }
    pre { font-family: var(--font-mono); font-size: 0.82rem; background: var(--paper-2); border: 1px solid var(--rule); border-left: 2px solid var(--ink); padding: 1rem 1.25rem; border-radius: 0; overflow-x: auto; margin-bottom: 1.25rem; line-height: 1.6; color: var(--ink); }
    pre code { background: none; border: none; padding: 0; font-size: inherit; color: inherit; overflow-wrap: normal; }

    .container { width: 100%; max-width: 1200px; margin: 0 auto; padding: 0 1.5rem; }
    .rule-double { border: 0; height: 5px; border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule-strong); margin: 0; }
    .kicker { display: inline-block; font-family: var(--font-mono); font-size: 0.72rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); line-height: 1.4; padding: 0; border: 0; background: none; border-radius: 0; }
    .kicker.muted { color: var(--ink-3); }
    .tag-mono { display: inline-block; font-family: var(--font-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.11em; color: var(--ink-3); padding: 0; border: 0; background: none; white-space: nowrap; }
    .tag-mono.seal { color: var(--seal); }

    /* Buttons — 1:1 with global.css */
    .btn { display: inline-flex; align-items: center; justify-content: center; gap: 0.55rem; font-family: var(--font-sans); font-weight: 500; font-size: 0.9rem; letter-spacing: 0.01em; padding: 0.7rem 1.2rem; border-radius: 0; border: 1px solid var(--ink); transition: background-color 0.12s ease, color 0.12s ease, border-color 0.12s ease; text-decoration: none !important; line-height: 1.2; }
    .btn-primary { background: var(--ink); color: var(--paper); }
    .btn-primary:hover { background: var(--seal); border-color: var(--seal); color: var(--paper); }
    .btn-secondary { background: transparent; color: var(--ink); }
    .btn-secondary:hover { background: var(--ink); color: var(--paper); }

    /* Masthead & mobile drawer — 1:1 with Header.astro */
    .site-header { position: sticky; top: 0; z-index: 50; height: var(--header-h); background: var(--paper); border-bottom: 3px double var(--rule-strong); }
    .header-inner { max-width: 1440px; height: 100%; margin: 0 auto; padding: 0 1.5rem; display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; }
    .header-left { display: flex; align-items: center; gap: 0.75rem; }
    .brand-link { display: flex; align-items: center; gap: 0.75rem; text-decoration: none; color: var(--ink); }
    .brand-link:hover { color: var(--ink); }
    .brand-title { font-family: var(--font-serif); font-size: 0.92rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.16em; color: var(--ink); white-space: nowrap; }
    .desktop-nav { display: flex; align-items: stretch; gap: 1.75rem; height: 100%; }
    .nav-link { position: relative; display: flex; align-items: center; font-size: 0.875rem; font-weight: 400; color: var(--ink-2); text-decoration: none; white-space: nowrap; }
    .nav-link::after { content: ''; position: absolute; left: 0; right: 0; bottom: -3px; height: 3px; background: transparent; }
    .nav-link:hover { color: var(--ink); }
    .nav-link:hover::after { background: var(--rule); }
    .nav-link.active { color: var(--ink); font-weight: 500; }
    .nav-link.active::after { background: var(--seal); }
    .header-right { display: flex; align-items: center; gap: 1.25rem; }
    .source-link { display: inline-flex; gap: 0.3rem; font-family: var(--font-mono); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-2); text-decoration: none; white-space: nowrap; }
    .source-link:hover { color: var(--seal); }
    .icon-btn { display: inline-flex; align-items: center; justify-content: center; width: 32px; height: 32px; border: 1px solid var(--rule); color: var(--ink-2); flex-shrink: 0; transition: border-color 0.12s ease, color 0.12s ease; }
    .icon-btn:hover { border-color: var(--ink); color: var(--ink); }
    .theme-toggle-btn .icon-moon { display: none; }
    [data-theme="dark"] .theme-toggle-btn .icon-moon { display: block; }
    [data-theme="dark"] .theme-toggle-btn .icon-sun { display: none; }
    .mobile-toggle-btn { display: none; }
    .mobile-nav { display: none; flex-direction: column; background: var(--paper); border-bottom: 1px solid var(--rule-strong); padding: 0.5rem 1.5rem 1rem; margin-top: 3px; }
    .mobile-nav.open { display: flex; }
    .mobile-nav-link { font-family: var(--font-serif); font-size: 1.1rem; padding: 0.65rem 0; border-bottom: 1px solid var(--rule); text-decoration: none; color: var(--ink); }
    .mobile-nav-link:last-child { border-bottom: 0; }

    /* Title frontispiece — 1:1 with index.astro (clean, no KPI strip) */
    .title-page { padding: 4.5rem 0 4rem; border-bottom: 1px solid var(--rule); }
    .title-page.subpage { padding: 2.75rem 0 3rem; }
    .title-grid { display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 3rem; align-items: start; }
    .title-grid > *, .section-grid > * { min-width: 0; }
    .title-meta { display: flex; flex-direction: column; gap: 0.4rem; padding-top: 0.9rem; border-top: 1px solid var(--rule-strong); align-self: start; margin-top: 0.6rem; }
    .title-main { max-width: 52rem; }
    .title { font-size: clamp(2.6rem, 6.2vw, 4.75rem); font-weight: 400; letter-spacing: -0.025em; line-height: 1.02; margin-bottom: 2rem; }
    .title-page.subpage .title { font-size: clamp(2.2rem, 4.6vw, 3.4rem); margin-bottom: 1.35rem; }
    .title em { font-style: italic; font-weight: 400; color: inherit; }
    .title-rule { max-width: 100%; margin-bottom: 2rem; }
    .title-page.subpage .title-rule { margin-bottom: 1.35rem; }
    .title-lead { font-family: var(--font-serif); font-size: clamp(1.15rem, 1.9vw, 1.4rem); line-height: 1.55; color: var(--ink-2); max-width: 44rem; margin-bottom: 2.25rem; }
    .title-page.subpage .title-lead { margin-bottom: 0; }
    .title-actions { display: flex; gap: 0.75rem; flex-wrap: wrap; }

    /* Sub-page breadcrumbs & pagination — 1:1 with ManualLayout.astro */
    .breadcrumbs { margin-bottom: 1.75rem; }
    .breadcrumbs ol { display: flex; align-items: center; flex-wrap: wrap; gap: 0.5rem; list-style: none; padding: 0; font-family: var(--font-mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-3); }
    .breadcrumbs a { color: var(--ink-2); text-decoration: none; }
    .breadcrumbs a:hover { color: var(--seal); text-decoration: underline; }
    .crumb-sep { color: var(--ink-3); }
    .manual-pagination { display: flex; justify-content: space-between; align-items: stretch; gap: 1.5rem; margin-top: 3rem; padding-top: 1.75rem; border-top: 2px solid var(--rule-strong); flex-wrap: wrap; }
    .page-nav { display: flex; flex-direction: column; gap: 0.3rem; padding: 0.9rem 1.25rem; border: 1px solid var(--rule); text-decoration: none; color: var(--ink); min-width: 240px; transition: border-color 0.12s ease, background-color 0.12s ease; }
    .page-nav:hover { border-color: var(--ink); background: var(--paper-2); color: var(--ink); }
    .nav-direction { font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); }
    .nav-title { font-family: var(--font-serif); font-size: 1.12rem; font-weight: 500; }

    /* Editorial prose — 1:1 with index.astro */
    .prose p, .prose li { font-family: var(--font-serif); font-size: 1.08rem; line-height: 1.7; }
    .prose > p:last-of-type { margin-bottom: 1.5rem; }

    /* Sections — 1:1 with index.astro */
    .front-section { padding: 5rem 0; border-bottom: 1px solid var(--rule); }
    .front-section.last { border-bottom: 0; }
    .section-grid { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 4rem; align-items: start; }
    .section-head, .section-head-full { position: relative; display: flex; flex-direction: column; align-items: flex-start; }
    .section-head-full { margin-bottom: 2rem; max-width: 50rem; }
    .section-mark { font-family: var(--font-mono); font-size: 0.72rem; color: var(--ink-3); margin-bottom: 0.4rem; }
    .section-head h2, .section-head-full h2 { font-size: clamp(1.75rem, 3vw, 2.3rem); font-weight: 500; letter-spacing: -0.015em; line-height: 1.12; margin: 0.6rem 0 1rem; }
    .section-head p { font-size: 1rem; color: var(--ink-2); max-width: 30rem; }
    .section-head-full p { font-size: 1rem; color: var(--ink-2); }
    .section-head .btn { margin-top: 0.5rem; }

    /* Interactive schematic & control strip — modeled after architecture.astro */
    figure { margin: 0; }
    figcaption { font-family: var(--font-mono); font-size: 0.72rem; letter-spacing: 0.04em; color: var(--ink-3); margin-top: 0.65rem; line-height: 1.5; }
    figcaption b { color: var(--ink); font-weight: 500; text-transform: uppercase; letter-spacing: 0.12em; margin-right: 0.5em; }

    .schematic-card { border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule); margin-bottom: 1.75rem; }
    .schematic-controls { display: flex; align-items: center; flex-wrap: wrap; gap: 0.35rem 0.9rem; padding: 0.6rem 0; border-bottom: 1px solid var(--rule); }
    .controls-label { font-family: var(--font-mono); font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-3); white-space: nowrap; }
    .station-pills-bar { display: flex; gap: 0; flex-wrap: wrap; }
    .station-tab-btn { display: inline-flex; align-items: baseline; gap: 0.38rem; padding: 0.32rem 0.7rem; border-left: 1px solid var(--rule); color: var(--ink-2); font-size: 0.8rem; white-space: nowrap; transition: background-color 0.12s ease, color 0.12s ease; }
    .station-tab-btn:hover { color: var(--ink); background: var(--paper-2); }
    .station-tab-btn.active { background: var(--ink); color: var(--paper); }
    .tab-num { font-family: var(--font-mono); font-size: 0.68rem; color: var(--seal); }
    .station-tab-btn.active .tab-num { color: inherit; }
    .schematic-canvas { background: var(--paper-2); padding: 1.15rem 1rem; border-bottom: 1px solid var(--rule); }
    .schematic-canvas g[data-stage] { cursor: pointer; }
    .schematic-canvas g[data-stage] .stage-bar { transition: fill 0.12s ease; }
    .schematic-canvas g[data-stage].is-active .stage-bar { fill: var(--seal); }
    .schematic-canvas g[data-stage].is-active .stage-box { stroke: var(--seal); stroke-width: 2; }
    .schematic-note { display: flex; gap: 0.85rem; align-items: baseline; padding: 0.75rem 0; font-size: 0.88rem; color: var(--ink-2); }
    .schematic-note strong { font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); white-space: nowrap; }

    /* Tier scale visual — hairline print-instrument bars */
    .tier-scale { margin: 0.25rem 0 1.75rem; padding-top: 0.9rem; border-top: 1px solid var(--rule); }
    .tier-scale-head { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; flex-wrap: wrap; margin-bottom: 0.75rem; }
    .tier-legend { display: flex; gap: 1rem; font-family: var(--font-mono); font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--ink-3); }
    .legend-swatch { display: inline-block; width: 10px; height: 8px; margin-right: 0.35rem; vertical-align: middle; }
    .legend-swatch.int { background: var(--ink); }
    .legend-swatch.ext { background: var(--seal); }
    .tier-bar-row { display: grid; grid-template-columns: 7.5rem minmax(0, 1fr) 4.5rem; gap: 0.85rem; align-items: center; padding: 0.35rem 0; }
    .tier-bar-label { font-family: var(--font-mono); font-size: 0.76rem; color: var(--ink); }
    .tier-bar-track { display: flex; height: 12px; background: var(--paper-2); border: 1px solid var(--rule); }
    .tier-seg-int { height: 100%; background: var(--ink); }
    .tier-seg-ext { height: 100%; background: var(--seal); }
    .tier-bar-val { font-family: var(--font-mono); font-size: 0.72rem; color: var(--ink-3); text-align: right; white-space: nowrap; }

    .callout { border: 1px solid var(--rule); border-top: 2px solid var(--ink); background: var(--paper-2); padding: 1.15rem 1.35rem 0.35rem; margin: 1.25rem 0 0; width: 100%; }
    .callout-title { font-family: var(--font-mono); font-size: 0.72rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); margin-bottom: 0.55rem; }
    .callout p { color: var(--ink); font-size: 0.94rem; }

    /* Register rows — 1:1 with index.astro */
    .register { list-style: none; padding: 0; margin: 0; border-top: 2px solid var(--rule-strong); }
    .register li { margin: 0; border-bottom: 1px solid var(--rule); }
    .register-row { display: grid; grid-template-columns: 3.25rem minmax(0, 1fr) auto; gap: 1.25rem; align-items: baseline; padding: 1.2rem 0.25rem; }
    .register-row.link-row { text-decoration: none; color: var(--ink); transition: background-color 0.12s ease; }
    .register-row.link-row:hover { background: var(--paper-2); color: var(--ink); }
    .register-row.link-row:hover .reg-title { text-decoration: underline; text-decoration-color: var(--seal); text-decoration-thickness: 1px; text-underline-offset: 0.2em; }
    .reg-num { font-family: var(--font-serif); font-size: 1.05rem; font-weight: 500; color: var(--seal); letter-spacing: 0.03em; }
    .reg-body { display: flex; flex-direction: column; gap: 0.3rem; min-width: 0; }
    .reg-title { font-family: var(--font-serif); font-size: 1.25rem; font-weight: 500; line-height: 1.25; color: var(--ink); }
    .reg-blurb { font-size: 0.92rem; color: var(--ink-2); line-height: 1.55; }
    .reg-lead { font-family: var(--font-serif); font-style: italic; font-size: 0.98rem; color: var(--ink); }
    .reg-cat { font-family: var(--font-mono); font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-3); text-align: right; white-space: nowrap; }

    /* Framed plates gallery & editorial lightbox */
    .gallery-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.85rem; margin-top: 1.25rem; }
    .plate a { display: block; border: 1px solid var(--rule-strong); padding: 0.5rem; background: var(--paper); cursor: zoom-in; transition: border-color 0.12s ease; }
    .plate a:hover { border-color: var(--seal); }
    .plate img { width: 100%; height: auto; filter: grayscale(0.08); transition: filter 0.2s ease; }
    .plate a:hover img { filter: none; }

    dialog.lightbox { margin: auto; max-width: min(1160px, 94vw); width: 94vw; padding: 0; border: 1px solid var(--ink); border-top-width: 3px; background: var(--paper); color: var(--ink); }
    dialog.lightbox::backdrop { background: rgba(17, 17, 17, 0.82); }
    .lb-bar { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: 0.7rem 1rem; border-bottom: 1px solid var(--rule); background: var(--paper); flex-wrap: wrap; }
    .lb-controls { display: flex; border-right: 1px solid var(--rule); }
    .lb-body { padding: 0.85rem; background: var(--paper-2); display: flex; justify-content: center; }
    .lb-body img { max-height: 74vh; width: auto; border: 1px solid var(--rule-strong); }
    .lb-foot { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: 0.75rem 1rem; border-top: 1px solid var(--rule); font-size: 0.86rem; color: var(--ink-2); flex-wrap: wrap; }

    /* Ledger, booktabs tables & disclosure */
    .ledger { display: grid; grid-template-columns: 1fr 1fr; margin-top: 2.25rem; border-top: 2px solid var(--rule-strong); }
    .ledger-col { padding: 1.25rem 1.5rem 0 0; }
    .ledger-col + .ledger-col { padding-left: 1.5rem; border-left: 1px solid var(--rule); }
    .ledger-col h3 { font-size: 1.05rem; margin: 0 0 1rem; display: flex; align-items: baseline; gap: 0.6rem; }
    .ledger-mark { font-family: var(--font-mono); color: var(--seal); }
    .ledger-col ul { list-style: none; padding: 0; margin: 0; }
    .ledger-col li { font-size: 0.9rem; line-height: 1.55; margin-bottom: 0.85rem; color: var(--ink-2); }

    .table-wrap { width: 100%; overflow-x: auto; margin: 1.5rem 0; }
    table { width: 100%; border-collapse: collapse; font-size: 0.92rem; text-align: left; border-top: 2px solid var(--ink); border-bottom: 2px solid var(--ink); }
    #disc-table { min-width: 660px; }
    th, td { padding: 0.7rem 1rem 0.7rem 0; vertical-align: top; }
    th { font-family: var(--font-mono); font-size: 0.7rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.1em; color: var(--ink-3); border-bottom: 1px solid var(--ink); background: none; white-space: nowrap; }
    td { border-bottom: 1px solid var(--rule); color: var(--ink-2); }
    tr:last-child td { border-bottom: none; }

    .filter-strip { border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule); margin-bottom: 0.85rem; }
    .filter-bar { display: flex; flex-wrap: wrap; gap: 0.5rem 1rem; align-items: center; padding: 0.6rem 0; }
    .search-input { flex: 1 1 240px; max-width: 320px; padding: 0.42rem 0.65rem; font-family: var(--font-mono); font-size: 0.76rem; border: 1px solid var(--rule); background: var(--paper); color: var(--ink); border-radius: 0; }
    .search-input:focus { border-color: var(--ink); outline: none; }
    .filter-bar .station-tab-btn:last-child { border-right: 1px solid var(--rule); }
    .catalog-meta { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: 0.45rem 0; border-top: 1px solid var(--rule); flex-wrap: wrap; }

    details.crit-det { border-top: 1px solid var(--rule); margin-top: 0.55rem; }
    details.crit-det summary { font-family: var(--font-mono); font-size: 0.71rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--seal); padding: 0.5rem 0; cursor: pointer; user-select: none; list-style: none; display: flex; align-items: center; justify-content: space-between; gap: 0.75rem; flex-wrap: nowrap; }
    details.crit-det summary > span { min-width: 0; }
    details.crit-det summary code { text-transform: none; letter-spacing: 0; font-size: 0.75rem; }
    details.crit-det summary::-webkit-details-marker { display: none; }
    details.crit-det summary::after { content: '+'; font-family: var(--font-mono); color: var(--ink-3); font-size: 0.9rem; flex-shrink: 0; }
    details.crit-det[open] summary::after { content: '−'; }
    .crit-list { list-style: none; padding: 0.25rem 0 0.5rem; margin: 0; font-size: 0.84rem; }
    .crit-list li { padding: 0.35rem 0; border-top: 1px dashed var(--rule); display: flex; flex-wrap: wrap; gap: 0.35rem 0.65rem; align-items: baseline; }

    .dl-list { list-style: none; padding: 0; margin: 0 0 2rem; border-top: 2px solid var(--rule-strong); }
    .dl-list li { padding: 0.72rem 0; border-bottom: 1px solid var(--rule); display: flex; justify-content: space-between; align-items: center; gap: 1rem; font-size: 0.92rem; }

    /* Copyable code & Badge specimen — 1:1 with index.astro */
    .qs-label { display: block; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-3); margin: 0.25rem 0 0.45rem; }
    .code-copy-box { position: relative; margin-bottom: 1.25rem; }
    .code-copy-box pre { margin: 0; padding: 1rem 5.5rem 1rem 1.25rem; font-size: 0.8rem; }
    .code-copy-box.wrap-copy pre { white-space: pre-wrap; overflow-wrap: anywhere; overflow-x: hidden; }
    .copy-btn { position: absolute; top: 0.75rem; right: 0.75rem; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; padding: 0.4rem 0.7rem; border: 1px solid var(--ink); background: var(--paper); color: var(--ink); }
    .copy-btn:hover { background: var(--ink); color: var(--paper); }
    .badge-block { display: flex; flex-direction: column; gap: 0.75rem; border-top: 2px solid var(--rule-strong); padding-top: 1.5rem; }
    .badge-specimen { display: inline-flex; align-self: flex-start; flex-wrap: wrap; align-items: center; gap: 1.25rem; padding: 1.25rem 1.5rem; border: 1px dashed var(--ink-3); margin-bottom: 0.5rem; }

    /* Footer — 1:1 with Footer.astro */
    .site-footer { border-top: 3px double var(--rule-strong); background: var(--paper); padding: 3.5rem 1.5rem 2rem; margin-top: auto; }
    .footer-inner { max-width: 1440px; margin: 0 auto; display: flex; flex-direction: column; gap: 3rem; }
    .footer-top { display: flex; justify-content: space-between; gap: 3rem; flex-wrap: wrap; }
    .footer-brand { max-width: 340px; }
    .brand-line { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 1rem; }
    .brand-name { font-family: var(--font-serif); font-size: 0.85rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.16em; color: var(--ink); }
    .brand-tagline { font-family: var(--font-serif); font-style: italic; font-size: 1rem; color: var(--ink-2); line-height: 1.55; margin: 0; }
    .footer-links-group { display: flex; gap: 4rem; flex-wrap: wrap; }
    .link-col { display: flex; flex-direction: column; gap: 0.55rem; min-width: 140px; }
    .col-title { font-family: var(--font-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.14em; color: var(--ink-3); padding-bottom: 0.55rem; margin-bottom: 0.2rem; border-bottom: 1px solid var(--rule); }
    .link-col a { font-size: 0.88rem; color: var(--ink-2); text-decoration: none; }
    .link-col a:hover { color: var(--seal); text-decoration: underline; }
    .footer-bottom { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding-top: 1.25rem; border-top: 1px solid var(--rule); flex-wrap: wrap; }
    .copyright-text { font-family: var(--font-mono); font-size: 0.72rem; letter-spacing: 0.02em; color: var(--ink-3); margin: 0; }

    /* Early Preview / Alpha notice bar */
    .alpha-banner { background: var(--paper-2); border-bottom: 1px solid var(--rule); padding: 0.5rem 1.5rem; font-size: 0.8rem; color: var(--ink-2); }
    .alpha-banner-inner { max-width: 1440px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem 0.75rem; }
    .alpha-tag { font-family: var(--font-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.1em; color: var(--seal); white-space: nowrap; }

    @media (max-width: 960px) {
      .desktop-nav { display: none; }
      .mobile-toggle-btn { display: inline-flex; }
      .title-grid, .section-grid, .gallery-grid { grid-template-columns: 1fr; gap: 2rem; }
      .title-meta { flex-direction: row; flex-wrap: wrap; gap: 1.25rem; border-top: 0; padding-top: 0; margin-top: 0; }
    }
    @media (max-width: 640px) {
      .title-page { padding: 3rem 0 2.75rem; }
      .front-section { padding: 3.5rem 0; }
      .page-nav { width: 100%; min-width: 0; }
      .register-row { grid-template-columns: 2.5rem minmax(0, 1fr); }
      .reg-cat { display: none; }
      .ledger { grid-template-columns: 1fr; }
      .ledger-col + .ledger-col { padding-left: 0; border-left: 0; border-top: 1px solid var(--rule); }
      .tier-bar-row { grid-template-columns: 6rem minmax(0, 1fr) 4rem; }
      .code-copy-box pre { padding-right: 1rem; padding-top: 2.75rem; }
      .footer-top { flex-direction: column; gap: 2.5rem; }
      .footer-links-group { gap: 2rem; }
    }
    @media (max-width: 520px) {
      .brand-title { font-size: 0.78rem; letter-spacing: 0.1em; }
      .source-link { display: none; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { transition: none !important; animation: none !important; }
      html { scroll-behavior: auto; }
    }
    @media print {
      .site-header, .alpha-banner, .filter-strip, .copy-btn, #theme-toggle-btn, .skip-link, dialog.lightbox, .schematic-controls { display: none !important; }
      body { background: #fff; color: #000; }
      .front-section { padding: 1.4rem 0; break-inside: avoid; }
    }
  `;
}
