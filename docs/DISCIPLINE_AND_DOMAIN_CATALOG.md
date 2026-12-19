# Universal Discipline & Domain Catalog (Brainstorm & Taxonomy Matrix)

> **Status:** Living Multi-Industry Taxonomy Catalog (`v1.1.0`)
> **Architecture:** `Scope` vs. `Depth` Orthogonality
> **Origin:** [`docs/VISION_AND_ORIGIN.md`](VISION_AND_ORIGIN.md) & [`docs/FRAMEWORK_ARCHITECTURE.md`](FRAMEWORK_ARCHITECTURE.md)

---

## 1. Orthogonality Principle: Scope (Which Disciplines/Domains) vs. Depth (`lite` / `standard` / `comprehensive`)

In `agentic-scorecard`, **Scope** and **Depth** are two independent axes:

1. **Axis 1 — Scope (Modular Discipline & Domain Selection)**:
   Users choose which Disciplines ($L_1$) and Domains ($L_2$) apply to their repository:
   * *A SaaS microservice* might select: `engineering-design`, `quality`, `reliability`, `security-compliance`, `financial`.
   * *An indie video game or tabletop RPG* might select: `engineering-design`, `gameplay-mechanics`, `game-development`, `artistic-audiovisual`, `narrative-writing`, `user-experience`.
   * *A scientific computing or academic paper repo* might select: `scientific-methodology`, `academic-scholarship`, `narrative-writing`, `quality`.

2. **Axis 2 — Depth (`--profile lite | standard | comprehensive`)**:
   Once the Disciplines and Domains are selected, the Depth profile controls how deeply each selected Domain is evaluated:
   * **`lite` (Level-1 Depth)**: Evaluates 1 primary Gatekeeper/Anchor Category and 1 primary Criterion per selected Domain using fast deterministic probes (`$0` cost).
   * **`standard` (Level-2 Depth)**: Evaluates core Categories and standard Criteria across all selected Disciplines/Domains.
   * **`comprehensive` (Level-3 Exhaustive Depth)**: Evaluates every Category, sub-criterion, edge-case benchmark, and runs **Adversarial Meta-Scoring Cross-Examination**.

---

## 2. Master Multi-Industry Brainstorm Catalog (16 Macro Disciplines · 64 Domains)

Below is the comprehensive brainstorm catalog of Disciplines ($L_1$) and Domains ($L_2$) across **Software Engineering**, **Product & Business**, **Gameplay & Game Development**, **Creative Writing & Artistic Direction**, and **Scientific & Academic Research**.

### Cluster A: Software Engineering, Operations & Security

#### 1. `engineering-design` — Engineering Design & Software Architecture

* **Chair Persona**: *Principal Software Architect & Systems Designer*
* **Domains ($L_2$)**:
  1. `eng.solid-principles`: Single Responsibility (SRP), Open/Closed (OCP), Liskov Substitution (LSP), Interface Segregation (ISP), Dependency Inversion (DIP).
  2. `eng.contracts-and-schemas`: Formal JSON/Type Schemas, API Contracts, Data-Driven Manifest Sharding, Zero-Bloat Dependency Hygiene.
  3. `eng.domain-driven-design`: Bounded Contexts, Ubiquitous Language, Pure Domain Models vs. Infrastructure Decoupling.
  4. `eng.performance-and-concurrency`: Algorithmic Complexity, Frame/Latency Budgets, Memory Footprint & Leak Prevention.

#### 2. `quality` — Quality Assurance, Testing & Verification

* **Chair Persona**: *VP of Quality Engineering & Verification Systems*
* **Domains ($L_2$)**:
  1. `qual.automated-testing`: Unit, Integration, and E2E Coverage, Assertion Density, Fast Deterministic Execution (`< 2s`).
  2. `qual.drift-and-synchronization`: Dual-Declaration Version Sync, Cross-Artifact Schema Drift, Asset Hash Integrity.
  3. `qual.simulation-and-chaos`: Seeded PRNG Chaos Fuzzing, State Machine Invariant Stress Testing, Monte Carlo Permutation Audits.
  4. `qual.static-analysis-and-types`: Strict Type Safety (`tsc`), Linter Zero-Warning Gates, Dead-Code Elimination.

#### 3. `reliability` — Reliability, Observability & Operational Resilience

* **Chair Persona**: *Principal Site Reliability Engineer (SRE)*
* **Domains ($L_2$)**:
  1. `rel.observability-and-trends`: Longitudinal Telemetry Ledgers, Structured Diagnostic State Exports, Regression Blocking.
  2. `rel.persistence-and-recovery`: Transactional Undo/Redo, Corruption Fallbacks, Schema Migrations, Snapshot Vaults.
  3. `rel.offline-and-edge-resilience`: Zero-Backend Static Purity, Service Worker / Local-First Autonomy, Graceful Degradation.
  4. `rel.incident-and-self-healing`: Fault Isolation, Error Boundaries, Automated Rollback & Recovery Playbooks.

#### 4. `security-compliance` — Security, Privacy & Governance Compliance *(Blueprint)*

* **Chair Persona**: *Chief Information Security Officer (CISO) & Threat Modeler*
* **Domains ($L_2$)**:
  1. `sec.permission-boundaries`: Habit 3 Explicit Agent Constraints, Least-Privilege Execution, Read-Only Probe Safety.
  2. `sec.secret-and-supply-chain`: Zero Hardcoded Credentials, Dependency Vulnerability Auditing, SBOM & Lockfile Integrity.
  3. `sec.input-and-injection-safety`: Sanitization, XSS/CSRF/Command-Injection Prevention, Untrusted Payload Validation.
  4. `sec.privacy-and-regulatory`: Zero Telemetry Leak, Local Data Ownership, License & Attribution Compliance.

---

### Cluster B: Product, UX, Financial & Customer Success

#### 5. `user-experience` — User Experience (UX), Accessibility & Developer Ergonomics (DX)

* **Chair Persona**: *Principal UX/DX Director & Human Factors Architect*
* **Domains ($L_2$)**:
  1. `ux.accessibility-and-inclusivity`: WCAG 2.2 AA Contrast, Colorblind Geometric Glyphs, Screen-Reader ARIA Semantics, Keyboard Focus Rings.
  2. `ux.information-architecture`: Cognitive Zone Isolation, Progressive Disclosure, Visual Hierarchy & Wayfinding.
  3. `ux.multi-device-and-input-parity`: Desktop Keyboard/Mouse, Mobile Touch Gestures ($\ge 44\text{px}$ targets), Tablet Stylus, Gamepad Parity.
  4. `ux.developer-ergonomics`: 1-Command CLI Workflows, Subagent Prompt Hydration, Actionable Error Copy.

#### 6. `product` — Product Strategy, Agent Habits & SDLC Governance

* **Chair Persona**: *Chief Product Governor & Agent Habits Steward*
* **Domains ($L_2$)**:
  1. `prod.vision-and-habits`: Verbatim Human Vision Fidelity, The Seven Habits of Effective Agentic Systems, Self-Scoring Dogfooding.
  2. `prod.lifecycle-traceability`: Unbroken `Prompt → ADR → Initiative → Epic → Story → Task → PR` Traceability Pyramid.
  3. `prod.prioritization-and-maturity`: SDLC Stage Alignment, Risk-Weighted Remediation Queues, Feature Value vs. Complexity.
  4. `prod.domain-ruleset-fidelity`: Adherence to Canonical Product Rulesets without Unrequested Feature Drift.

#### 7. `financial` — Financial, Token & Computational Efficiency (FinOps)

* **Chair Persona**: *Chief FinOps & Resource Efficiency Economist*
* **Domains ($L_2$)**:
  1. `fin.cost-and-tiering`: Tiered Evaluation Depth (`lite` `$0` token cost vs. `comprehensive`), Deterministic Pre-Filtering before LLM Calls.
  2. `fin.bundle-and-storage-efficiency`: Serialization Hygiene, Code Splitting, Asset Compression, Repository Size Budgets.
  3. `fin.infrastructure-and-hosting`: Zero-Cost Static Hosting (GitHub Pages / Edge CDN), Serverless Cold-Start Minimization.
  4. `fin.roi-and-maintenance-cost`: Maintenance Burden Ratio, Technical Debt Interest vs. Feature Velocity.

#### 8. `customer-success` — Customer Success, Onboarding & Community Ecosystem

* **Chair Persona**: *VP of Customer Success & Developer Relations*
* **Domains ($L_2$)**:
  1. `cs.onboarding-and-examples`: 60-Second Quickstart, Multi-Archetype Reference Examples, Copy-Pasteable Starter Templates.
  2. `cs.feedback-and-issue-channels`: 1-Click Telemetry Bug Reporting, Structured GitHub Issue Forms, Community Triage Workflows.
  3. `cs.documentation-and-handbooks`: In-App Guides, Interactive Walkthroughs, Troubleshooting Playbooks.
  4. `cs.adoption-and-retention`: Time-to-First-Value, Upgrade/Migration Smoothness, Ecosystem Extensibility.

---

### Cluster C: Gameplay, Game Development & Interactive Worlds

#### 9. `gameplay-mechanics` — Gameplay Design, Balance & Player Psychology *(Active in Catalog + Blueprint Expansion)*

* **Chair Persona**: *Creative Game Director & Principal Systems Balancer (Benchmarks: Portal 2, Zelda, Slay the Spire, Celeste)*
* **Domains ($L_2$)**:
  1. `game.core-loop-and-feel`: Tactile "Juice", Micro-Interactions, Kinetic Responsiveness, Cognitive Eureka ("Aha!") Moments.
  2. `game.mathematical-balance`: Expected Success (ES) Budgets (e.g., `9.0 ES` Character Ledger), Economy Velocity, Anti-Dilution Pyramids, Non-Degenerate Strategies.
  3. `game.spatial-and-level-architecture`: Kishōtenketsu Pacing (`Ki → Shō → Ten → Ketsu`), Corridor Inertia, Loopback Shortcuts, Zero-Bypass Gating Integrity.
  4. `game.progression-and-agency`: Meaningful Decision Forks (vs. Linear Fetch Chores), Par Calibration ($1.15\times \text{BFS}_{\text{optimal}}$), Risk/Reward Tension.

#### 10. `game-development` — Game Engine Architecture, Tooling & Content Pipelines *(Blueprint)*

* **Chair Persona**: *Principal Game Engine & Technical Art Architect*
* **Domains ($L_2$)**:
  1. `gamedev.state-and-simulation`: Deterministic Finite State Machines (FSM), Seedable PRNG Replay Parity, Physics/Collision Precision.
  2. `gamedev.level-and-world-editors`: In-Engine Authoring Studios, BFS Solvability Validators, 1-Click Auto-Fixers, Prefab Stamping.
  3. `gamedev.multiplayer-and-table-sync`: Peer-to-Peer Table Sync (WebRTC / BroadcastChannel), Turn Handoff Ceremonies, Conflict Resolution.
  4. `gamedev.asset-and-modding-pipeline`: Open/Closed Multi-Shard Content Catalogs, Automated Graphic Fallbacks, Print-Ready Card/Board Exporters.

---

### Cluster D: Writing, Artistic Direction & Audiovisual Craft

#### 11. `narrative-writing` — Writing, Narrative Design & Editorial Craft *(Active in Catalog + Blueprint Expansion)*

* **Chair Persona**: *Editor-in-Chief & Principal Narrative Designer (Benchmarks: Disco Elysium, Ursula K. Le Guin, New Yorker Editorial Standards)*
* **Domains ($L_2$)**:
  1. `writ.clarity-and-voice`: Economical Prose, Distinct Voice & Tone Consistency, Elimination of Boilerplate/Clichés.
  2. `writ.worldbuilding-and-lore`: Diegetic Environmental Storytelling, Causal Historical Coherence, Cultural & Faction Depth.
  3. `writ.structural-pacing`: Narrative Arcs, Dramatic Tension & Release, Subversion of Tropes, Reader Engagement.
  4. `writ.editorial-and-typographic-rigor`: Grammar & Syntax Precision, Semantic Terminology Consistency, Publication-Grade Typesetting.

#### 12. `artistic-audiovisual` — Visual Art, Aesthetics, Shaders & Sound Design *(Active in Catalog + Blueprint Expansion)*

* **Chair Persona**: *Principal Art Director & Sound Designer (Benchmarks: Monument Valley, Hades, Inkarnate)*
* **Domains ($L_2$)**:
  1. `art.color-and-composition`: Thematic Palette Harmony, Tonal Contrast & Readability, Silhouette Recognition, Visual Hierarchy.
  2. `art.depth-lighting-and-shaders`: 2.5D/3D Architectural Depth, Dynamic Light Cones, Procedural Surface Shaders (Caustics, Magma), Particle Ecosystems.
  3. `art.illustration-and-card-layout`: Aspect-Ratio Composition (`63:88` Poker, `70:120` Tarot), Bleed/Cut Geometry, Cartographic Cartouches & Heraldry.
  4. `art.acoustic-and-soundscape`: Procedural Web Audio Synthesis, Pitch Micro-Randomization ($\pm 50\text{ cents}$), Musical Stingers, Ear-Fatigue Prevention.

---

### Cluster E: Scientific Research, Academic Scholarship & Data Science

#### 13. `scientific-methodology` — Scientific Rigor, Reproducibility & Empirical Validation *(Active in Catalog + Blueprint Expansion)*

* **Chair Persona**: *Principal Research Scientist & Reproducibility Chair (Benchmarks: Nature / Science Peer Review, ACM Artifact Evaluation)*
* **Domains ($L_2$)**:
  1. `sci.hypothesis-and-falsifiability`: Explicit Null/Alternative Hypotheses, Falsifiable Predictions, Pre-Registered Evaluation Criteria.
  2. `sci.reproducibility-and-determinism`: Fixed Random Seeds, Locked Environment Manifests, 1-Command End-to-End Reproduction of Figures/Tables.
  3. `sci.statistical-and-mathematical-validity`: Sample Size & Statistical Power, Confidence Intervals, Baseline Ablation Studies, Sanity Invariants.
  4. `sci.data-provenance-and-hygiene`: Raw vs. Processed Data Lineage, Checksum Integrity, Bias & Outlier Documentation.

#### 14. `academic-scholarship` — Academic Literature, Citations & Pedagogical Clarity *(Active in Catalog + Blueprint Expansion)*

* **Chair Persona**: *Tenured Academic Editor & Peer Review Chair*
* **Domains ($L_2$)**:
  1. `acad.citation-and-attribution`: Primary Source Verification, BibTeX/DOI Completeness, Honest Prior-Work Comparison.
  2. `acad.argumentation-and-proof`: Logical Proof Rigor, Formal Notation Consistency, Explicit Limitations & Threats to Validity.
  3. `acad.pedagogical-and-visual-explanation`: Intuitive Diagrams, Worked Examples, Self-Contained Abstracts & Executive Summaries.
  4. `acad.ethical-and-open-science`: Open-Access Licensing, Artifact Sharing, Conflict-of-Interest & Dual-Use Transparency.

#### 15. `data-and-ai-systems` — AI/Agent Engineering, Prompting & Evaluation Harnesses *(Blueprint)*

* **Chair Persona**: *Principal AI Systems & Eval Architect*
* **Domains ($L_2$)**:
  1. `ai.evals-and-calibration`: Golden Datasets, Anti-Inflation Judge Calibration, Inter-Rater Agreement, Adversarial Red-Teaming.
  2. `ai.context-and-prompt-architecture`: Structured Persona Inheritance, Token Budget Efficiency, Grounded Retrieval Citations.
  3. `ai.guardrails-and-determinism`: Schema-Constrained Outputs, Fallback Handling, Escalation on High Uncertainty.

#### 16. `legal-and-ip-governance` — Open-Source Licensing, IP & Brand Governance *(Blueprint)*

* **Chair Persona**: *Open-Source Legal & Governance Counsel*
* **Domains ($L_2$)**:
  1. `leg.license-compatibility`: Permissive/Copyleft License Audit, Third-Party Notice Attribution.
  2. `leg.contributor-and-editorial-authority`: Maintainer Editorial Charter, Code of Conduct, Trademark & Badge Usage Guidelines.
