/**
 * "The Standard" editorial stylesheet for the Agentic Scorecard GitHub Pages docs site.
 * Matches https://agent-habits.github.io/ visual system 1:1 (paper, ink, regal seal, Scotch rules).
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
      -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility;
    }
    body { min-height: 100vh; display: flex; flex-direction: column; line-height: 1.6; font-size: 1rem; background: var(--paper); color: var(--ink); }
    ::selection { background: var(--seal); color: var(--paper); }
    :focus-visible { outline: 2px solid var(--seal); outline-offset: 2px; }
    a { color: var(--ink); text-decoration: underline; text-decoration-color: var(--seal); text-decoration-thickness: 1px; text-underline-offset: 0.2em; transition: color 0.12s ease, text-decoration-color 0.12s ease; }
    a:hover { color: var(--seal); text-decoration-thickness: 2px; }
    img, svg { display: block; max-width: 100%; }
    button { font-family: inherit; cursor: pointer; border: none; background: none; color: inherit; }

    h1, h2, h3, h4 { font-family: var(--font-serif); color: var(--ink); font-weight: 600; line-height: 1.18; letter-spacing: -0.008em; }
    p { margin-bottom: 1.05rem; color: var(--ink-2); }
    strong { color: var(--ink); font-weight: 600; }
    code, kbd { font-family: var(--font-mono); font-size: 0.84em; background: var(--paper-2); color: var(--ink); border: 1px solid var(--rule); padding: 0.08em 0.32em; }
    pre { font-family: var(--font-mono); font-size: 0.82rem; background: var(--paper-2); border: 1px solid var(--rule); border-left: 2px solid var(--ink); padding: 0.95rem 1.15rem; overflow-x: auto; margin-bottom: 1.1rem; line-height: 1.6; color: var(--ink); }
    pre code { background: none; border: none; padding: 0; font-size: inherit; }

    .container { max-width: 1200px; margin: 0 auto; padding: 0 1.5rem; }
    .rule-double { border: 0; height: 5px; border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule-strong); margin: 0; }
    .kicker { display: inline-block; font-family: var(--font-mono); font-size: 0.72rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); line-height: 1.4; }
    .kicker.muted { color: var(--ink-3); }
    .tag-mono { display: inline-block; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.1em; padding: 0.12rem 0.42rem; border: 1px solid var(--rule); color: var(--ink-2); background: var(--paper); white-space: nowrap; }
    .tag-mono.seal { border-color: var(--seal); color: var(--seal); background: var(--seal-wash); }

    .btn { display: inline-flex; align-items: center; gap: 0.4rem; padding: 0.62rem 1.15rem; font-family: var(--font-mono); font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.1em; text-decoration: none; border: 1px solid var(--rule-strong); transition: background 0.12s ease, color 0.12s ease; }
    .btn-primary { background: var(--ink); color: var(--paper); border-color: var(--ink); }
    .btn-primary:hover { background: var(--seal); border-color: var(--seal); color: var(--paper); text-decoration: none; }
    .btn-secondary { background: var(--paper); color: var(--ink); border-color: var(--rule-strong); }
    .btn-secondary:hover { background: var(--paper-2); color: var(--seal); text-decoration: none; }
    .btn-filter { padding: 0.4rem 0.75rem; font-family: var(--font-mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em; border: 1px solid var(--rule); color: var(--ink-2); background: var(--paper); }
    .btn-filter:hover, .btn-filter.active { border-color: var(--seal); color: var(--seal); background: var(--seal-wash); }

    /* Masthead */
    .site-header { position: sticky; top: 0; z-index: 50; height: var(--header-h); background: var(--paper); border-bottom: 3px double var(--rule-strong); }
    .header-inner { max-width: 1440px; height: 100%; margin: 0 auto; padding: 0 1.5rem; display: flex; align-items: center; justify-content: space-between; gap: 1.25rem; }
    .brand-link { display: flex; align-items: center; gap: 0.68rem; text-decoration: none; color: var(--ink); }
    .brand-link:hover { color: var(--ink); }
    .brand-title { font-family: var(--font-serif); font-size: 0.9rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.16em; white-space: nowrap; }
    .desktop-nav { display: flex; align-items: stretch; gap: 1.4rem; height: 100%; }
    .nav-link { position: relative; display: flex; align-items: center; font-size: 0.86rem; color: var(--ink-2); text-decoration: none; white-space: nowrap; }
    .nav-link:hover { color: var(--ink); }
    .nav-link::after { content: ''; position: absolute; left: 0; right: 0; bottom: -3px; height: 3px; background: transparent; }
    .nav-link:hover::after { background: var(--seal); }
    .header-right { display: flex; align-items: center; gap: 0.9rem; }
    .source-link { display: inline-flex; gap: 0.25rem; font-family: var(--font-mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.11em; color: var(--ink-2); text-decoration: none; white-space: nowrap; }
    .source-link:hover { color: var(--seal); }
    .icon-btn { display: inline-flex; align-items: center; justify-content: center; width: 32px; height: 32px; border: 1px solid var(--rule); color: var(--ink-2); }
    .icon-btn:hover { border-color: var(--ink); color: var(--ink); }
    .theme-toggle-btn .icon-moon { display: none; }
    [data-theme="dark"] .theme-toggle-btn .icon-moon { display: block; }
    [data-theme="dark"] .theme-toggle-btn .icon-sun { display: none; }

    /* Title frontispiece */
    .title-page { padding: 4.5rem 0 0; border-bottom: 1px solid var(--rule); }
    .title-grid { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 9fr); gap: 3rem; align-items: start; }
    .title-meta { display: flex; flex-direction: column; gap: 0.55rem; padding-top: 0.7rem; border-top: 1px solid var(--rule); }
    .title { font-size: clamp(2.4rem, 4.8vw, 3.6rem); font-weight: 500; letter-spacing: -0.02em; line-height: 1.06; margin-bottom: 1.4rem; }
    .title em { font-style: italic; color: var(--seal); font-weight: 400; }
    .title-rule { max-width: 100%; margin-bottom: 1.75rem; }
    .title-lead { font-family: var(--font-serif); font-size: clamp(1.1rem, 1.8vw, 1.32rem); line-height: 1.58; color: var(--ink-2); max-width: 44rem; margin-bottom: 2rem; }
    .title-actions { display: flex; gap: 0.65rem; flex-wrap: wrap; }

    .figures { display: grid; grid-template-columns: repeat(4, 1fr); margin-top: 3.75rem; border-top: 1px solid var(--rule-strong); }
    .figure-cell { display: flex; flex-direction: column-reverse; gap: 0.3rem; padding: 1.25rem 1.25rem 1.25rem 0; }
    .figure-cell + .figure-cell { padding-left: 1.5rem; border-left: 1px solid var(--rule); }
    .figure-cell dd { font-family: var(--font-serif); font-size: 1.95rem; font-weight: 400; line-height: 1; color: var(--ink); }
    .figure-cell dt { font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--ink-3); }

    /* Sections */
    .front-section { padding: 4.5rem 0; border-bottom: 1px solid var(--rule); }
    .front-section.last { border-bottom: 0; }
    .section-grid { display: grid; grid-template-columns: minmax(0, 4.5fr) minmax(0, 7.5fr); gap: 3.5rem; align-items: start; }
    .section-head { display: flex; flex-direction: column; align-items: flex-start; }
    .section-head-full { margin-bottom: 2rem; max-width: 46rem; }
    .section-mark { font-family: var(--font-mono); font-size: 0.72rem; color: var(--ink-3); margin-bottom: 0.35rem; }
    .section-head h2, .section-head-full h2 { font-size: clamp(1.7rem, 2.8vw, 2.2rem); font-weight: 500; letter-spacing: -0.015em; line-height: 1.14; margin: 0.5rem 0 0.85rem; }
    .section-head p, .section-head-full p { font-size: 0.98rem; color: var(--ink-2); }

    .callout { border: 1px solid var(--rule); border-top: 2px solid var(--ink); background: var(--paper-2); padding: 1.05rem 1.25rem 0.25rem; margin: 1.25rem 0 1.75rem; }
    .callout-title { font-family: var(--font-mono); font-size: 0.7rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.12em; color: var(--seal); margin-bottom: 0.45rem; }
    .callout p { color: var(--ink); font-size: 0.94rem; }

    /* Register rows (7 Habits + examples) */
    .register { list-style: none; padding: 0; margin: 0; border-top: 2px solid var(--rule-strong); }
    .register li { border-bottom: 1px solid var(--rule); }
    .register-row { display: grid; grid-template-columns: 2.8rem minmax(0, 1fr) auto; gap: 1.1rem; align-items: baseline; padding: 1.1rem 0.25rem; }
    .register-row.link-row { text-decoration: none; color: var(--ink); }
    .register-row.link-row:hover { background: var(--paper-2); color: var(--ink); }
    .reg-num { font-family: var(--font-serif); font-size: 1.05rem; font-weight: 500; color: var(--seal); }
    .reg-body { display: flex; flex-direction: column; gap: 0.25rem; }
    .reg-title { font-family: var(--font-serif); font-size: 1.22rem; font-weight: 500; line-height: 1.25; }
    .reg-blurb { font-size: 0.9rem; color: var(--ink-2); line-height: 1.55; }
    .reg-lead { font-family: var(--font-serif); font-style: italic; font-size: 0.98rem; color: var(--ink); }
    .reg-cat { font-family: var(--font-mono); font-size: 0.65rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--ink-3); text-align: right; white-space: nowrap; }

    /* Framed plates gallery */
    .gallery-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.75rem; margin-top: 1.5rem; }
    .plate { margin: 0; }
    .plate a { display: block; border: 1px solid var(--rule-strong); padding: 0.4rem; background: var(--paper); }
    .plate img { width: 100%; height: auto; }
    .plate figcaption { margin-top: 0.6rem; font-size: 0.82rem; color: var(--ink-3); line-height: 1.45; }
    .plate figcaption b { font-family: var(--font-mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--seal); margin-right: 0.45rem; }

    /* Ledger & Tables */
    .ledger { display: grid; grid-template-columns: 1fr 1fr; margin-top: 1.75rem; border-top: 2px solid var(--rule-strong); }
    .ledger-col { padding: 1.15rem 1.35rem 0 0; }
    .ledger-col + .ledger-col { padding-left: 1.35rem; border-left: 1px solid var(--rule); }
    .ledger-col h3 { font-size: 1.05rem; margin: 0 0 0.75rem; display: flex; gap: 0.5rem; align-items: baseline; }
    .ledger-mark { font-family: var(--font-mono); color: var(--seal); }
    .ledger-col ul { list-style: none; padding: 0; margin: 0; }
    .ledger-col li { font-size: 0.88rem; line-height: 1.55; margin-bottom: 0.7rem; color: var(--ink-2); }

    .table-wrap { overflow-x: auto; border-top: 2px solid var(--rule-strong); }
    table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
    th { font-family: var(--font-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.1em; text-align: left; color: var(--ink-3); padding: 0.75rem 0.65rem; border-bottom: 1px solid var(--rule-strong); background: var(--paper-2); }
    td { padding: 0.7rem 0.65rem; border-bottom: 1px solid var(--rule); vertical-align: top; color: var(--ink-2); }
    .filter-bar { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; margin-bottom: 1rem; }
    .search-input { flex: 1 1 240px; max-width: 340px; padding: 0.45rem 0.7rem; font-family: var(--font-mono); font-size: 0.8rem; border: 1px solid var(--rule-strong); background: var(--paper); color: var(--ink); }

    details.crit-det { border-top: 1px solid var(--rule); margin-top: 0.4rem; }
    details.crit-det summary { font-family: var(--font-mono); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--seal); padding: 0.35rem 0; cursor: pointer; list-style: none; }
    .crit-list { list-style: none; padding: 0.35rem 0 0.25rem; margin: 0; font-size: 0.82rem; }
    .crit-list li { padding: 0.3rem 0; border-top: 1px dashed var(--rule); display: flex; flex-wrap: wrap; gap: 0.4rem; align-items: baseline; }

    .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.5rem; }
    .dl-list { list-style: none; padding: 0; margin: 0; border-top: 1px solid var(--rule); }
    .dl-list li { padding: 0.65rem 0; border-bottom: 1px solid var(--rule); display: flex; justify-content: space-between; gap: 1rem; font-size: 0.9rem; }

    /* Badge specimen */
    .badge-block { display: flex; flex-direction: column; gap: 0.85rem; border-top: 2px solid var(--rule-strong); padding-top: 1.4rem; }
    .badge-specimen { display: flex; flex-wrap: wrap; align-items: center; gap: 1.25rem; padding: 1.15rem 1.35rem; border: 1px dashed var(--ink-3); }
    .code-copy-box { position: relative; }
    .code-copy-box pre { margin: 0; padding: 0.85rem 5.5rem 0.85rem 1rem; font-size: 0.78rem; }
    .copy-btn { position: absolute; top: 0.55rem; right: 0.55rem; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.1em; padding: 0.35rem 0.65rem; border: 1px solid var(--ink); background: var(--paper); color: var(--ink); }
    .copy-btn:hover { background: var(--ink); color: var(--paper); }

    /* Footer */
    .site-footer { border-top: 3px double var(--rule-strong); background: var(--paper); padding: 3.25rem 1.5rem 2rem; margin-top: auto; }
    .footer-inner { max-width: 1440px; margin: 0 auto; display: flex; flex-direction: column; gap: 2.5rem; }
    .footer-top { display: flex; justify-content: space-between; gap: 2.5rem; flex-wrap: wrap; }
    .footer-brand { max-width: 340px; }
    .brand-line { display: flex; align-items: center; gap: 0.65rem; margin-bottom: 0.85rem; }
    .brand-name { font-family: var(--font-serif); font-size: 0.84rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.16em; }
    .brand-tagline { font-family: var(--font-serif); font-style: italic; font-size: 0.96rem; color: var(--ink-2); margin: 0; }
    .footer-links-group { display: flex; gap: 3.5rem; flex-wrap: wrap; }
    .link-col { display: flex; flex-direction: column; gap: 0.5rem; min-width: 140px; }
    .col-title { font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.14em; color: var(--ink-3); padding-bottom: 0.45rem; border-bottom: 1px solid var(--rule); }
    .link-col a { font-size: 0.86rem; color: var(--ink-2); text-decoration: none; }
    .link-col a:hover { color: var(--seal); text-decoration: underline; }
    .footer-bottom { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding-top: 1.15rem; border-top: 1px solid var(--rule); flex-wrap: wrap; }
    .copyright-text { font-family: var(--font-mono); font-size: 0.72rem; color: var(--ink-3); margin: 0; }

    @media (max-width: 960px) {
      .desktop-nav { display: none; }
      .title-grid, .section-grid, .gallery-grid, .grid-2, .ledger { grid-template-columns: 1fr; gap: 1.75rem; }
      .title-meta { flex-direction: row; flex-wrap: wrap; gap: 1rem; border-top: 0; padding-top: 0; }
      .figures { grid-template-columns: repeat(2, 1fr); }
      .figure-cell:nth-child(3) { padding-left: 0; border-left: 0; }
      .figure-cell:nth-child(n + 3) { border-top: 1px solid var(--rule); }
      .ledger-col + .ledger-col { padding-left: 0; border-left: 0; border-top: 1px solid var(--rule); }
    }
    @media (max-width: 640px) {
      .source-link { display: none; }
      .register-row { grid-template-columns: 2.2rem minmax(0, 1fr); }
      .reg-cat { display: none; }
      .title-page { padding-top: 2.75rem; }
      .front-section { padding: 3.25rem 0; }
    }
    @media print {
      .site-header, .filter-bar, .copy-btn, #theme-toggle-btn { display: none !important; }
      body { background: #fff; color: #000; }
      .front-section { padding: 1.5rem 0; break-inside: avoid; }
    }
  `;
}
