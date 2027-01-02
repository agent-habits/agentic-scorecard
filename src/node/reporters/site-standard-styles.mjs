/**
 * "The Standard" editorial stylesheet for the Agentic Scorecard GitHub Pages docs site.
 * Depth-aware self-hosted .woff2 fonts, zero CDN, booktabs tables, and Reading Room styles.
 */

export function renderStandardSiteStyles(depth = 0) {
  const fontBase = depth === 1 ? '../../assets/fonts' : '../assets/fonts';
  return `
    @font-face { font-family: 'Source Serif 4'; font-style: normal; font-weight: 400 600; font-display: swap; src: url('${fontBase}/source-serif-4-latin-600-normal.woff2') format('woff2'); }
    @font-face { font-family: 'IBM Plex Sans'; font-style: normal; font-weight: 400; font-display: swap; src: url('${fontBase}/ibm-plex-sans-latin-400-normal.woff2') format('woff2'); }
    @font-face { font-family: 'IBM Plex Sans'; font-style: normal; font-weight: 500; font-display: swap; src: url('${fontBase}/ibm-plex-sans-latin-500-normal.woff2') format('woff2'); }
    @font-face { font-family: 'IBM Plex Sans'; font-style: normal; font-weight: 600; font-display: swap; src: url('${fontBase}/ibm-plex-sans-latin-600-normal.woff2') format('woff2'); }
    @font-face { font-family: 'IBM Plex Mono'; font-style: normal; font-weight: 400; font-display: swap; src: url('${fontBase}/ibm-plex-mono-latin-400-normal.woff2') format('woff2'); }
    @font-face { font-family: 'IBM Plex Mono'; font-style: normal; font-weight: 500; font-display: swap; src: url('${fontBase}/ibm-plex-mono-latin-500-normal.woff2') format('woff2'); }

    :root {
      --font-serif: 'Source Serif 4', Georgia, 'Times New Roman', serif;
      --font-sans: 'IBM Plex Sans', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif;
      --font-mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      --paper: #fcfcfa; --paper-2: #f3f3ef; --paper-3: #e9e9e3;
      --ink: #141414; --ink-2: #333331; --ink-3: #6b6b66;
      --rule: #d9d9d2; --rule-strong: #141414;
      --seal: #8a1c2e; --seal-ink: #6e1524; --seal-wash: rgba(138, 28, 46, 0.06);
      --header-h: 60px;
    }
    [data-theme="dark"] {
      --paper: #111111; --paper-2: #1a1a19; --paper-3: #242423;
      --ink: #ecebe6; --ink-2: #c9c8c1; --ink-3: #a09f97;
      --rule: #2e2e2c; --rule-strong: #ecebe6;
      --seal: #d9727f; --seal-ink: #e9939e; --seal-wash: rgba(217, 114, 127, 0.08);
    }

    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html { font-family: var(--font-sans); color: var(--ink); background: var(--paper); scroll-behavior: smooth; scroll-padding-top: calc(var(--header-h) + 1.5rem); -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility; font-feature-settings: 'kern', 'liga'; }
    body { min-height: 100vh; display: flex; flex-direction: column; line-height: 1.6; font-size: 1rem; background: var(--paper); color: var(--ink); overflow-x: hidden; }
    ::selection { background: var(--seal); color: var(--paper); }
    :focus-visible { outline: 2px solid var(--seal); outline-offset: 2px; }
    a { color: var(--ink); text-decoration: underline; text-decoration-color: var(--seal); text-decoration-thickness: 1px; text-underline-offset: 0.2em; transition: color 0.12s ease, text-decoration-color 0.12s ease; }
    a:hover { color: var(--seal); text-decoration-thickness: 2px; }
    img, svg { display: block; max-width: 100%; }
    button { font-family: inherit; cursor: pointer; border: none; background: none; color: inherit; }

    .sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }
    .skip-link { position: absolute; left: -9999px; top: 0; z-index: 200; padding: 0.65rem 1rem; background: var(--ink); color: var(--paper); font-family: var(--font-mono); font-size: 0.78rem; text-decoration: none; }
    .skip-link:focus { left: 0.75rem; top: 0.75rem; color: var(--paper); }

    h1, h2, h3, h4 { font-family: var(--font-serif); color: var(--ink); font-weight: 600; line-height: 1.2; letter-spacing: -0.005em; font-optical-sizing: auto; }
    p { margin-bottom: 1.15rem; color: var(--ink-2); }
    strong { color: var(--ink); font-weight: 600; }
    code, kbd { font-family: var(--font-mono); font-size: 0.86em; background: var(--paper-2); color: var(--ink); border: 1px solid var(--rule); padding: 0.08em 0.35em; border-radius: 0; overflow-wrap: anywhere; }
    pre { font-family: var(--font-mono); font-size: 0.82rem; background: var(--paper-2); border: 1px solid var(--rule); border-left: 2px solid var(--ink); padding: 1rem 1.25rem; overflow-x: auto; margin-bottom: 1.25rem; line-height: 1.6; color: var(--ink); }
    pre code { background: none; border: none; padding: 0; font-size: inherit; color: inherit; overflow-wrap: normal; }

    .container { width: 100%; max-width: 1200px; margin: 0 auto; padding: 0 1.5rem; }
    .rule-double { border: 0; height: 5px; border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule-strong); margin: 0; }
    .kicker { display: inline-block; font-family: var(--font-mono); font-size: 0.72rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); line-height: 1.4; }
    .kicker.muted { color: var(--ink-3); }
    .tag-mono { display: inline-block; font-family: var(--font-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.11em; color: var(--ink-3); white-space: nowrap; }
    .tag-mono.seal { color: var(--seal); }

    .btn { display: inline-flex; align-items: center; justify-content: center; gap: 0.55rem; font-family: var(--font-sans); font-weight: 500; font-size: 0.9rem; letter-spacing: 0.01em; padding: 0.7rem 1.2rem; border: 1px solid var(--ink); transition: background-color 0.12s ease, color 0.12s ease, border-color 0.12s ease; text-decoration: none !important; line-height: 1.2; }
    .btn-sm { padding: 0.35rem 0.65rem; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.1em; }
    .btn-primary { background: var(--ink); color: var(--paper); }
    .btn-primary:hover { background: var(--seal); border-color: var(--seal); color: var(--paper); }
    .btn-secondary { background: transparent; color: var(--ink); }
    .btn-secondary:hover { background: var(--ink); color: var(--paper); }

    .site-header { position: sticky; top: 0; z-index: 50; height: var(--header-h); background: var(--paper); border-bottom: 3px double var(--rule-strong); }
    .header-inner { max-width: 1440px; height: 100%; margin: 0 auto; padding: 0 1.5rem; display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; }
    .header-left { display: flex; align-items: center; gap: 0.75rem; }
    .brand-link { display: flex; align-items: center; gap: 0.75rem; text-decoration: none; color: var(--ink); }
    .brand-link:hover { color: var(--ink); }
    .brand-title { font-family: var(--font-serif); font-size: 0.92rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.16em; color: var(--ink); white-space: nowrap; }
    .desktop-nav { display: flex; align-items: stretch; gap: 1.65rem; height: 100%; }
    .nav-link { position: relative; display: flex; align-items: center; font-size: 0.875rem; color: var(--ink-2); text-decoration: none; white-space: nowrap; }
    .nav-link::after { content: ''; position: absolute; left: 0; right: 0; bottom: -3px; height: 3px; background: transparent; }
    .nav-link:hover { color: var(--ink); }
    .nav-link:hover::after { background: var(--rule); }
    .nav-link.active { color: var(--ink); font-weight: 500; }
    .nav-link.active::after { background: var(--seal); }
    .header-right { display: flex; align-items: center; gap: 1.15rem; }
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

    .title-page { padding: 4.5rem 0 4rem; border-bottom: 1px solid var(--rule); }
    .title-page.subpage { padding: 2.75rem 0 3rem; }
    .title-grid { display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 3rem; align-items: start; }
    .title-grid > *, .section-grid > * { min-width: 0; }
    .title-meta { display: flex; flex-direction: column; gap: 0.4rem; padding-top: 0.9rem; border-top: 1px solid var(--rule-strong); margin-top: 0.6rem; }
    .title-main { max-width: 52rem; }
    .title { font-size: clamp(2.6rem, 6.2vw, 4.75rem); font-weight: 400; letter-spacing: -0.025em; line-height: 1.02; margin-bottom: 2rem; }
    .title-page.subpage .title { font-size: clamp(2.1rem, 4.4vw, 3.25rem); margin-bottom: 1.25rem; }
    .title em { font-style: italic; font-weight: 400; }
    .title-rule { margin-bottom: 2rem; }
    .title-page.subpage .title-rule { margin-bottom: 1.25rem; }
    .title-lead { font-family: var(--font-serif); font-size: clamp(1.12rem, 1.85vw, 1.38rem); line-height: 1.55; color: var(--ink-2); max-width: 44rem; margin-bottom: 2.25rem; }
    .title-page.subpage .title-lead { margin-bottom: 0; }
    .title-actions { display: flex; gap: 0.75rem; flex-wrap: wrap; }

    .breadcrumbs { margin-bottom: 1.6rem; }
    .breadcrumbs ol { display: flex; align-items: center; flex-wrap: wrap; gap: 0.45rem; list-style: none; font-family: var(--font-mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-3); }
    .breadcrumbs a { color: var(--ink-2); text-decoration: none; }
    .breadcrumbs a:hover { color: var(--seal); text-decoration: underline; }
    .manual-pagination { display: flex; justify-content: space-between; align-items: stretch; gap: 1.5rem; margin-top: 3rem; padding-top: 1.75rem; border-top: 2px solid var(--rule-strong); flex-wrap: wrap; }
    .page-nav { display: flex; flex-direction: column; gap: 0.3rem; padding: 0.9rem 1.25rem; border: 1px solid var(--rule); text-decoration: none; color: var(--ink); min-width: 240px; transition: border-color 0.12s ease, background-color 0.12s ease; }
    .page-nav:hover { border-color: var(--ink); background: var(--paper-2); color: var(--ink); }
    .nav-direction { font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); }
    .nav-title { font-family: var(--font-serif); font-size: 1.12rem; font-weight: 500; }

    .prose p, .prose li { font-family: var(--font-serif); font-size: 1.06rem; line-height: 1.7; }
    .front-section { padding: 4.25rem 0; border-bottom: 1px solid var(--rule); }
    .front-section.last { border-bottom: 0; }
    .section-grid { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 3.5rem; align-items: start; }
    .section-head, .section-head-full { display: flex; flex-direction: column; align-items: flex-start; }
    .section-head-full { margin-bottom: 1.85rem; max-width: 54rem; }
    .section-mark { font-family: var(--font-mono); font-size: 0.72rem; color: var(--ink-3); margin-bottom: 0.4rem; }
    .section-head h2, .section-head-full h2 { font-size: clamp(1.7rem, 2.8vw, 2.25rem); font-weight: 500; letter-spacing: -0.015em; line-height: 1.12; margin: 0.55rem 0 0.9rem; }
    .section-head p { font-size: 1rem; color: var(--ink-2); max-width: 30rem; }
    .section-head-full p { font-size: 1rem; color: var(--ink-2); }
    .section-head .btn { margin-top: 0.5rem; }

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
    .station-tab-btn:last-child { border-right: 1px solid var(--rule); }
    .tab-num { font-family: var(--font-mono); font-size: 0.68rem; color: var(--seal); }
    .station-tab-btn.active .tab-num { color: inherit; }
    .schematic-canvas { background: var(--paper-2); padding: 1.15rem 1rem; border-bottom: 1px solid var(--rule); }
    .schematic-canvas g[data-stage] { cursor: pointer; }
    .schematic-canvas g[data-stage].is-active .stage-bar { fill: var(--seal); }
    .schematic-canvas g[data-stage].is-active .stage-box { stroke: var(--seal); stroke-width: 2; }
    .schematic-note { display: flex; gap: 0.85rem; align-items: baseline; padding: 0.75rem 0; font-size: 0.9rem; color: var(--ink-2); flex-wrap: wrap; }
    .schematic-note strong { font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); white-space: nowrap; }

    .tier-scale { margin: 0.25rem 0 1.75rem; padding-top: 0.9rem; border-top: 1px solid var(--rule); }
    .tier-scale-head { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; flex-wrap: wrap; margin-bottom: 0.75rem; }
    .tier-legend { display: flex; gap: 1rem; font-family: var(--font-mono); font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--ink-3); }
    .legend-swatch { display: inline-block; width: 10px; height: 8px; margin-right: 0.35rem; vertical-align: middle; }
    .legend-swatch.int { background: var(--ink); }
    .legend-swatch.ext { background: var(--seal); }
    .tier-bar-row { display: grid; grid-template-columns: 7.5rem minmax(0, 1fr) 4.8rem; gap: 0.85rem; align-items: center; padding: 0.35rem 0; }
    .tier-bar-label { font-family: var(--font-mono); font-size: 0.76rem; color: var(--ink); }
    .tier-bar-track { display: flex; height: 12px; background: var(--paper-2); border: 1px solid var(--rule); }
    .tier-seg-int { height: 100%; background: var(--ink); }
    .tier-seg-ext { height: 100%; background: var(--seal); }
    .tier-bar-val { font-family: var(--font-mono); font-size: 0.72rem; color: var(--ink-3); text-align: right; white-space: nowrap; }

    .callout { border: 1px solid var(--rule); border-top: 2px solid var(--ink); background: var(--paper-2); padding: 1.1rem 1.3rem 0.35rem; margin: 1.25rem 0 0; width: 100%; }
    .callout-title { font-family: var(--font-mono); font-size: 0.72rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); margin-bottom: 0.5rem; }
    .callout p { color: var(--ink); font-size: 0.94rem; }

    .register { list-style: none; border-top: 2px solid var(--rule-strong); }
    .register li { border-bottom: 1px solid var(--rule); }
    .register-row { display: grid; grid-template-columns: 3.1rem minmax(0, 1fr) auto; gap: 1.15rem; align-items: baseline; padding: 1.15rem 0.25rem; }
    .register-row.link-row { text-decoration: none; color: var(--ink); transition: background-color 0.12s ease; }
    .register-row.link-row:hover { background: var(--paper-2); }
    .register-row.link-row:hover .reg-title { text-decoration: underline; text-decoration-color: var(--seal); text-underline-offset: 0.2em; }
    .reg-num { font-family: var(--font-serif); font-size: 1.05rem; font-weight: 500; color: var(--seal); }
    .reg-body { display: flex; flex-direction: column; gap: 0.28rem; min-width: 0; }
    .reg-title { font-family: var(--font-serif); font-size: 1.22rem; font-weight: 500; line-height: 1.25; color: var(--ink); }
    .reg-blurb { font-size: 0.92rem; color: var(--ink-2); line-height: 1.55; }
    .reg-lead { font-family: var(--font-serif); font-style: italic; font-size: 0.98rem; color: var(--ink); }
    .reg-cat { font-family: var(--font-mono); font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-3); text-align: right; white-space: nowrap; }

    .gallery-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.75rem; margin-top: 1.25rem; }
    .plate a { display: block; border: 1px solid var(--rule-strong); padding: 0.45rem; background: var(--paper); cursor: zoom-in; }
    .plate a:hover { border-color: var(--seal); }
    .plate img { width: 100%; height: auto; filter: grayscale(0.06); transition: filter 0.2s ease; }
    .plate a:hover img { filter: none; }

    dialog.lightbox { margin: auto; max-width: min(1160px, 94vw); width: 94vw; padding: 0; border: 1px solid var(--ink); border-top-width: 3px; background: var(--paper); color: var(--ink); }
    dialog.lightbox::backdrop { background: rgba(17, 17, 17, 0.82); }
    .lb-bar, .lb-foot { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: 0.7rem 1rem; flex-wrap: wrap; }
    .lb-bar { border-bottom: 1px solid var(--rule); }
    .lb-controls { display: flex; }
    .lb-body { padding: 0.85rem; background: var(--paper-2); display: flex; justify-content: center; }
    .lb-body img { max-height: 74vh; width: auto; border: 1px solid var(--rule-strong); }
    .lb-foot { border-top: 1px solid var(--rule); font-size: 0.86rem; color: var(--ink-2); }

    .ledger { display: grid; grid-template-columns: 1fr 1fr; margin-top: 2rem; border-top: 2px solid var(--rule-strong); }
    .ledger-col { padding: 1.2rem 1.4rem 0 0; }
    .ledger-col + .ledger-col { padding-left: 1.4rem; border-left: 1px solid var(--rule); }
    .ledger-col h3 { font-size: 1.05rem; margin: 0 0 0.85rem; display: flex; align-items: baseline; gap: 0.55rem; }
    .ledger-mark { font-family: var(--font-mono); color: var(--seal); }
    .ledger-col ul { list-style: none; }
    .ledger-col li { font-size: 0.9rem; line-height: 1.55; margin-bottom: 0.8rem; color: var(--ink-2); }

    .table-wrap { width: 100%; overflow-x: auto; margin: 1.25rem 0; }
    table { width: 100%; border-collapse: collapse; font-size: 0.9rem; text-align: left; border-top: 2px solid var(--ink); border-bottom: 2px solid var(--ink); }
    th, td { padding: 0.65rem 0.9rem 0.65rem 0; vertical-align: top; }
    th { font-family: var(--font-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.1em; color: var(--ink-3); border-bottom: 1px solid var(--ink); white-space: nowrap; }
    td { border-bottom: 1px solid var(--rule); color: var(--ink-2); }
    tr:last-child td { border-bottom: none; }

    .filter-strip { border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule); margin-bottom: 1rem; }
    .filter-bar { display: flex; flex-wrap: wrap; gap: 0.5rem 0.75rem; align-items: center; padding: 0.6rem 0; }
    .search-input { flex: 1 1 240px; max-width: 340px; padding: 0.42rem 0.65rem; font-family: var(--font-mono); font-size: 0.76rem; border: 1px solid var(--rule); background: var(--paper); color: var(--ink); }
    .search-input:focus { border-color: var(--ink); outline: none; }
    .catalog-meta { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: 0.45rem 0; border-top: 1px solid var(--rule); flex-wrap: wrap; }

    /* Reading Rooms, discipline cards & global search */
    .disc-cards { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.15rem; margin-top: 1.25rem; }
    .disc-card { display: flex; flex-direction: column; gap: 0.55rem; padding: 1.2rem; border: 1px solid var(--rule); border-top: 2px solid var(--rule-strong); background: var(--paper); text-decoration: none; transition: border-color 0.12s ease, background-color 0.12s ease; }
    .disc-card:hover { border-color: var(--seal); background: var(--paper-2); }
    .disc-card-top { display: flex; justify-content: space-between; align-items: baseline; gap: 0.5rem; flex-wrap: wrap; }
    .disc-card h3 { font-size: 1.22rem; font-weight: 500; margin: 0; }
    .disc-card p { font-size: 0.88rem; color: var(--ink-2); margin: 0; line-height: 1.5; }
    .disc-card-meta { display: flex; flex-wrap: wrap; gap: 0.4rem 0.9rem; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--ink-3); margin-top: auto; padding-top: 0.45rem; border-top: 1px solid var(--rule); }
    .search-results { list-style: none; border: 1px solid var(--rule); border-top: 2px solid var(--seal); background: var(--paper-2); margin: 0.5rem 0 1rem; }
    .search-results li { border-bottom: 1px solid var(--rule); }
    .search-results li:last-child { border-bottom: 0; }
    .search-results a { display: block; padding: 0.65rem 0.9rem; text-decoration: none; font-size: 0.86rem; }
    .search-results a:hover { background: var(--paper-3); }

    .rr-narrative { margin: 1rem 0 1.25rem; width: 100%; min-width: 0; max-width: 100%; overflow-wrap: anywhere; }
    .rr-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; margin: 1rem 0; width: 100%; }
    .rr-box { border-left: 2px solid var(--rule-strong); padding: 0.25rem 0 0.25rem 0.9rem; min-width: 0; overflow-wrap: anywhere; }
    .rr-box p { font-size: 0.92rem; margin: 0.25rem 0 0; }
    .persp-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.75rem; margin: 0.75rem 0 1rem; width: 100%; }
    .persp-card { border: 1px solid var(--rule); background: var(--paper-2); padding: 0.75rem 0.9rem; font-size: 0.86rem; min-width: 0; overflow-wrap: anywhere; }
    .persp-card strong { display: block; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--seal); margin-bottom: 0.3rem; }
    .ref-list { list-style: none; border-top: 1px solid var(--rule); margin: 0.65rem 0 1rem; }
    .ref-item { padding: 0.55rem 0; border-bottom: 1px dashed var(--rule); font-size: 0.86rem; min-width: 0; overflow-wrap: anywhere; }
    .ref-item .tag-mono { white-space: normal; overflow-wrap: anywhere; }
    .ref-why { color: var(--ink-2); margin: 0.2rem 0 0; font-size: 0.83rem; }
    .hint-det summary { font-family: var(--font-mono); font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--ink-3); cursor: pointer; margin-top: 0.25rem; }
    .crit-meta-strip { display: flex; flex-wrap: wrap; gap: 0.45rem 1.25rem; padding: 0.65rem 0.85rem; border: 1px solid var(--rule); background: var(--paper-2); font-family: var(--font-mono); font-size: 0.72rem; margin: 0.85rem 0; }
    .crit-actions { display: flex; flex-wrap: wrap; gap: 0.6rem; margin-top: 0.9rem; }
    .rank-table td:first-child { font-family: var(--font-mono); font-weight: 500; color: var(--seal); width: 2.5rem; }

    details.crit-det { border: 1px solid var(--rule); border-top: 2px solid var(--rule-strong); margin-bottom: 0.9rem; background: var(--paper); max-width: 100%; }
    details.crit-det > summary { padding: 0.85rem 1rem; cursor: pointer; user-select: none; list-style: none; display: flex; justify-content: space-between; align-items: flex-start; gap: 0.85rem; }
    details.crit-det > summary::-webkit-details-marker { display: none; }
    details.crit-det > summary::after { content: '+'; font-family: var(--font-mono); color: var(--seal); font-size: 1.05rem; flex-shrink: 0; }
    details.crit-det[open] > summary::after { content: '−'; }
    details.crit-det[open] > summary { border-bottom: 1px solid var(--rule); background: var(--paper-2); }
    .crit-sum-main { display: flex; flex-direction: column; gap: 0.25rem; min-width: 0; }
    .crit-sum-title { font-family: var(--font-serif); font-size: 1.08rem; font-weight: 500; color: var(--ink); }
    .crit-sum-tags { display: flex; flex-wrap: wrap; gap: 0.35rem 0.65rem; align-items: center; }
    .crit-body { padding: 1rem 1.15rem; min-width: 0; max-width: 100%; overflow-wrap: anywhere; }
    .crit-list { list-style: none; padding: 0.25rem 0 0.5rem; font-size: 0.84rem; }
    .crit-list li { padding: 0.35rem 0; border-top: 1px dashed var(--rule); display: flex; flex-wrap: wrap; gap: 0.35rem 0.65rem; align-items: baseline; }

    .dl-list { list-style: none; border-top: 2px solid var(--rule-strong); margin: 0 0 1.5rem; }
    .dl-list li { padding: 0.72rem 0; border-bottom: 1px solid var(--rule); display: flex; justify-content: space-between; align-items: center; gap: 1rem; font-size: 0.92rem; flex-wrap: wrap; }
    .qs-label { display: block; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-3); margin: 0.25rem 0 0.45rem; }
    .code-copy-box { position: relative; margin-bottom: 1.25rem; }
    .code-copy-box pre { margin: 0; padding: 1rem 5.5rem 1rem 1.25rem; font-size: 0.8rem; }
    .code-copy-box.wrap-copy pre { white-space: pre-wrap; overflow-wrap: anywhere; overflow-x: hidden; }
    .copy-btn { position: absolute; top: 0.75rem; right: 0.75rem; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; padding: 0.38rem 0.65rem; border: 1px solid var(--ink); background: var(--paper); color: var(--ink); }
    .copy-btn:hover { background: var(--ink); color: var(--paper); }
    .badge-block { display: flex; flex-direction: column; gap: 0.75rem; border-top: 2px solid var(--rule-strong); padding-top: 1.5rem; }
    .badge-specimen { display: inline-flex; align-self: flex-start; align-items: center; padding: 1.25rem 1.5rem; border: 1px dashed var(--ink-3); margin-bottom: 0.5rem; }

    .site-footer { border-top: 3px double var(--rule-strong); background: var(--paper); padding: 3.25rem 1.5rem 2rem; margin-top: auto; }
    .footer-inner { max-width: 1440px; margin: 0 auto; display: flex; flex-direction: column; gap: 2.5rem; }
    .footer-top { display: flex; justify-content: space-between; gap: 3rem; flex-wrap: wrap; }
    .footer-brand { max-width: 340px; }
    .brand-line { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 0.9rem; }
    .brand-name { font-family: var(--font-serif); font-size: 0.85rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.16em; }
    .brand-tagline { font-family: var(--font-serif); font-style: italic; font-size: 1rem; color: var(--ink-2); line-height: 1.55; margin: 0; }
    .footer-links-group { display: flex; gap: 3.5rem; flex-wrap: wrap; }
    .link-col { display: flex; flex-direction: column; gap: 0.5rem; min-width: 140px; }
    .col-title { font-family: var(--font-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.14em; color: var(--ink-3); padding-bottom: 0.5rem; margin-bottom: 0.2rem; border-bottom: 1px solid var(--rule); }
    .link-col a { font-size: 0.88rem; color: var(--ink-2); text-decoration: none; }
    .link-col a:hover { color: var(--seal); text-decoration: underline; }
    .footer-bottom { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding-top: 1.25rem; border-top: 1px solid var(--rule); flex-wrap: wrap; }
    .copyright-text { font-family: var(--font-mono); font-size: 0.72rem; color: var(--ink-3); margin: 0; }
    .alpha-banner { background: var(--paper-2); border-bottom: 1px solid var(--rule); padding: 0.5rem 1.5rem; font-size: 0.8rem; color: var(--ink-2); }
    .alpha-banner-inner { max-width: 1440px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem 0.75rem; }
    .alpha-tag { font-family: var(--font-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.1em; color: var(--seal); white-space: nowrap; }

    @media (max-width: 960px) {
      .desktop-nav { display: none; }
      .mobile-toggle-btn { display: inline-flex; }
      .title-grid, .section-grid, .gallery-grid, .disc-cards, .rr-grid, .persp-grid { grid-template-columns: 1fr; gap: 1.5rem; }
      .title-meta { flex-direction: row; flex-wrap: wrap; gap: 1.25rem; border-top: 0; padding-top: 0; margin-top: 0; }
    }
    @media (max-width: 640px) {
      .title-page { padding: 2.75rem 0 2.5rem; }
      .front-section { padding: 3rem 0; }
      .page-nav { width: 100%; min-width: 0; }
      .register-row { grid-template-columns: 2.4rem minmax(0, 1fr); }
      .reg-cat { display: none; }
      .ledger { grid-template-columns: 1fr; }
      .ledger-col + .ledger-col { padding-left: 0; border-left: 0; border-top: 1px solid var(--rule); }
      .schematic-canvas { display: none; }
      .tier-bar-row { grid-template-columns: 6rem minmax(0, 1fr) 4rem; }
      .code-copy-box pre { padding-right: 1rem; padding-top: 2.75rem; }
      .footer-top { flex-direction: column; gap: 2rem; }
      .footer-links-group { gap: 2rem; }
    }
    @media (max-width: 520px) { .brand-title { font-size: 0.78rem; letter-spacing: 0.1em; } .source-link { display: none; } }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { transition: none !important; animation: none !important; } html { scroll-behavior: auto; } }
    @media print { .site-header, .alpha-banner, .filter-strip, .copy-btn, #theme-toggle-btn, .skip-link, dialog.lightbox, .schematic-controls { display: none !important; } body { background: #fff; color: #000; } .front-section { padding: 1.4rem 0; break-inside: avoid; } }
  `;
}
