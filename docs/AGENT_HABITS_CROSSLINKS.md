# Agent Habits Ecosystem Cross-Linking & Launch Kit

Ready-to-paste snippets for integrating **`Agentic Scorecard` (`@agent-habits/agentic-scorecard`)** into the **[`agent-habits`](https://github.com/agent-habits)** organization repository and **[`agent-habits.github.io`](https://agent-habits.github.io)** documentation docs/site once the public mirror is pushed to `https://github.com/agent-habits/agentic-scorecard`.

---

## 1. Repository Badge Embeds (`README.md` / Project Galleries)

Add the **Practices Agent Habits** badge inside adopting repositories, linking to the ecosystem site:

```markdown
[![Practices Agent Habits](https://agent-habits.github.io/docs/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io)
[![Governed by Agentic Scorecard](https://img.shields.io/badge/Governed%20by-Agentic%20Scorecard-0f766e)](https://github.com/agent-habits/agentic-scorecard)
```

For inline repo bundling (using the SVG asset packaged inside this repo):

```markdown
[![Practices Agent Habits](docs/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io)
```

---

## 2. Ecosystem Card Snippet for `agent-habits` GitHub `README.md`

```markdown
### [`agentic-scorecard`](https://github.com/agent-habits/agentic-scorecard) — 4-Level Governance, Earned Autonomy & Rubric Telemetry

An independent, zero-dependency Python & Node.js evaluation platform operationalizing **Human-Above-the-Loop** oversight and the **Seven Agent Habits** across 20 Disciplines and 93 calibrated criteria (`Disciplines → Domains → Categories → Criteria`).

* **Progressive Profiles**: `lite` (9 core gatekeepers, `$0` static) → `standard` (38) → `comprehensive` (60) → `full-catalog` (93).
* **Universal AI & Local Stack**: Supports BYO Ollama / LM Studio / OpenAI-compatible / Anthropic / Gemini endpoints plus turnkey Docker Compose with Hugging Face GGUF auto-pull (`bundled-llm`) or host endpoints (`byo-host`).
* **Resources**: [Framework Architecture](https://github.com/agent-habits/agentic-scorecard/blob/main/docs/FRAMEWORK_ARCHITECTURE.md) · [Documentation Wiki](https://github.com/agent-habits/agentic-scorecard/blob/main/docs/wiki/Home.md) · [Universal Skill Guide](https://github.com/agent-habits/agentic-scorecard/blob/main/.agents/skills/agentic-scorecard/SKILL.md)
```

---

## 3. HTML Showcase Card for `agent-habits.github.io`

```html
<article class="ecosystem-card" aria-labelledby="agentic-scorecard-title">
  <div class="ecosystem-card__header">
    <img src="https://raw.githubusercontent.com/agent-habits/agentic-scorecard/main/docs/assets/brand/agentic-scorecard-mark.svg" alt="Agentic Scorecard emblem" width="36" height="36" />
    <h3 id="agentic-scorecard-title">Agentic Scorecard</h3>
    <span class="ecosystem-badge">Earned Autonomy &amp; Governance</span>
  </div>
  <p>
    Grade any repository across <strong>20 Disciplines</strong> and <strong>93 calibrated 1–10 criteria</strong>
    using zero-dependency static analyzers, adversarial LLM cross-examination, SQLite trend ledgers,
    and an offline Web Command Center.
  </p>
  <p class="ecosystem-card__links">
    <a href="https://github.com/agent-habits/agentic-scorecard">GitHub Repository</a> ·
    <a href="https://github.com/agent-habits/agentic-scorecard/blob/main/docs/FRAMEWORK_ARCHITECTURE.md">Architecture</a> ·
    <a href="https://github.com/agent-habits/agentic-scorecard/blob/main/docs/wiki/Home.md">Docs Wiki</a>
  </p>
</article>
```
