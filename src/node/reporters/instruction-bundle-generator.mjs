/**
 * Downloadable Agent Instruction Set Bundle Generator & Adopter Scaffolder.
 *
 * Builds self-contained instruction set artifacts in `docs/site/downloads/` so users can:
 *   1. Download a single ready-to-use `AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md` or
 *      `agentic-scorecard-instructions-bundle.json` directly from the Static Site (`docs/site/downloads/`)
 *      or from the GitHub Actions CI Artifact uploaded on every build.
 *   2. Run `install-agentic-scorecard.sh` / `install-agentic-scorecard.ps1` or `agentic-scorecard --export-bundle <dir>`
 *      to scaffold the Agent Skill, Governance Rule, `AGENTS.md` template, and `agentic-scorecard.config.json`.
 */

import fs from 'node:fs';
import path from 'node:path';
import { FRAMEWORK_VERSION } from '../core/version.mjs';

function readIfExists(filePath) {
  return fs.existsSync(filePath) ? fs.readFileSync(filePath, 'utf8'): '';
}

export function generateInstructionSetBundles(rootDir, siteDownloadsDir) {
  const root = path.resolve(rootDir);
  const downloadsDir = siteDownloadsDir || path.join(root, 'docs/site', 'downloads');
  fs.mkdirSync(downloadsDir, { recursive: true });

  const skillMd = readIfExists(path.join(root, '.agents', 'skills', 'agentic-scorecard', 'SKILL.md'));
  const ruleMd = readIfExists(path.join(root, '.agents', 'rules', 'agentic-scorecard-governance.md'));
  const agentsTemplateMd = readIfExists(path.join(root, 'docs', 'templates', 'instructions', 'AGENTS.template.md'));
  const copilotTemplateMd = readIfExists(path.join(root, 'docs', 'templates', 'instructions', 'copilot-instructions.template.md'));
  const starterConfigJson = readIfExists(path.join(root, 'examples', 'lightweight-starter', 'repo-score.config.json'));
  const fullConfigJson = readIfExists(path.join(root, 'agentic-scorecard.config.json'));

  const bundleJson = {
    bundleId: 'agent-habits-agentic-scorecard-instruction-set',
    version: FRAMEWORK_VERSION,
    generatedAt: '2026-11-22T15:55:00.000Z',
    repository: 'https://github.com/agent-habits/agentic-scorecard',
    files: {
      '.agents/skills/agentic-scorecard/SKILL.md': skillMd,
      '.agents/rules/agentic-scorecard-governance.md': ruleMd,
      'AGENTS.agentic-scorecard.md': agentsTemplateMd,
      '.github/copilot-instructions.agentic-scorecard.md': copilotTemplateMd,
      'agentic-scorecard.config.json': starterConfigJson
    },
    presetsAvailable: ['lite', 'standard', 'comprehensive'],
    installationChannels: {
      pythonLocal: 'PYTHONPATH=src/python python -m agentic_scorecard --target . --profile standard',
      nodeLocal: 'node src/node/bin/agentic-scorecard.mjs --target . --mode once --profile standard',
      offlineZip: 'PYTHONPATH=src/python python -m agentic_scorecard --export-zip --zip-tier standard --zip-disciplines agent-habits,security',
      gitClone: 'git clone https://github.com/agent-habits/agentic-scorecard.git',
      plannedNpm: 'npx @agent-habits/agentic-scorecard --target . (coming soon — not yet published)',
      plannedPypi: 'pip install agentic-scorecard (coming soon — not yet published)'
    }
  };

  const bundleMarkdown = `# Agentic Scorecard — @agent-habits/agentic-scorecard (v${FRAMEWORK_VERSION}) — Downloadable Master Agent Instruction Set Bundle

> **Purpose:** Drop this single file into your repository or AI Coding Agent context window (or unpack its sections into \`AGENTS.md\`, \`.agents/skills/agentic-scorecard/SKILL.md\`, \`.agents/rules/agentic-scorecard-governance.md\`, and \`agentic-scorecard.config.json\`) to enforce 4-Level Human-Above-the-Loop Governance.  
> **Source Repository:** https://github.com/agent-habits/agentic-scorecard

---

## 1. Quick Installation Without Package Managers (Zero Runtime Deps)

> Note: Public PyPI and npm registry packages are **Coming Soon** (not yet published). Use a local clone, \`pip install -e .\`, or the Offline Markdown ZIP kit today.

\`\`\`bash
# Option A: Python Primary CLI (clone + stdlib Python >= 3.9)
git clone https://github.com/agent-habits/agentic-scorecard.git
PYTHONPATH=agentic-scorecard/src/python python -m agentic_scorecard --target . --profile standard

# Option B: Auto-Export Skill, Rules & Starter Config via Node.js CLI
node agentic-scorecard/src/node/bin/agentic-scorecard.mjs --export-bundle /path/to/your/project
\`\`\`

---

## 2. File 1: \`.agents/skills/agentic-scorecard/SKILL.md\`

\`\`\`markdown
${skillMd.trim()}
\`\`\`

---

## 3. File 2: \`.agents/rules/agentic-scorecard-governance.md\`

\`\`\`markdown
${ruleMd.trim()}
\`\`\`

---

## 4. File 3: \`AGENTS.md\` Governance Section (\`docs/templates/instructions/AGENTS.template.md\`)

\`\`\`markdown
${agentsTemplateMd.trim()}
\`\`\`

---

## 5. File 4: Starter \`agentic-scorecard.config.json\`

\`\`\`json
${starterConfigJson.trim()}
\`\`\`

---

## 6. File 5: Reference Comprehensive \`agentic-scorecard.config.json\`

\`\`\`json
${fullConfigJson.trim()}
\`\`\`
`;

  const installSh = `#!/usr/bin/env bash
# One-command POSIX bootstrapper for Agentic Scorecard (@agent-habits/agentic-scorecard)
set -euo pipefail
TARGET_DIR="\${1:-.}"
echo "[agentic-scorecard] Bootstrapping Agent Habits Agentic Scorecard into \$TARGET_DIR..."
TMP_DIR="\$(mktemp -d)"
git clone --depth 1 https://github.com/agent-habits/agentic-scorecard.git "\$TMP_DIR/agentic-scorecard"
node "\$TMP_DIR/agentic-scorecard/src/node/bin/agentic-scorecard.mjs" --export-bundle "\$TARGET_DIR"
rm -rf "\$TMP_DIR"
echo "[agentic-scorecard] Done!"
`;

  const installPs1 = `# One-command Windows PowerShell bootstrapper for Agentic Scorecard (@agent-habits/agentic-scorecard)
param([string]$TargetDir = ".")
Write-Host "[agentic-scorecard] Bootstrapping Agent Habits Agentic Scorecard into $TargetDir..."
$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) "agentic-scorecard-init"
if (Test-Path $TmpDir) { Remove-Item -Recurse -Force $TmpDir }
git clone --depth 1 https://github.com/agent-habits/agentic-scorecard.git $TmpDir
node "$TmpDir/src/node/bin/agentic-scorecard.mjs" --export-bundle $TargetDir
Remove-Item -Recurse -Force $TmpDir
Write-Host "[agentic-scorecard] Done!"
`;

  const mdPath = path.join(downloadsDir, 'AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md');
  const jsonPath = path.join(downloadsDir, 'agentic-scorecard-instructions-bundle.json');
  const shPath = path.join(downloadsDir, 'install-agentic-scorecard.sh');
  const ps1Path = path.join(downloadsDir, 'install-agentic-scorecard.ps1');

  fs.writeFileSync(mdPath, bundleMarkdown, 'utf8');
  fs.writeFileSync(jsonPath, JSON.stringify(bundleJson, null, 2) + '\n', 'utf8');
  fs.writeFileSync(shPath, installSh, 'utf8');
  fs.writeFileSync(ps1Path, installPs1, 'utf8');

  return { mdPath, jsonPath, shPath, ps1Path, bundleJson };
}

/**
 * Exports the portable instruction set & starter config directly into a target project directory.
 */
export function exportInstructionBundleToDirectory(rootDir, targetDir) {
  const root = path.resolve(rootDir);
  const dest = path.resolve(targetDir);
  fs.mkdirSync(dest, { recursive: true });

  const mappings = [
    ['.agents/skills/agentic-scorecard/SKILL.md', '.agents/skills/agentic-scorecard/SKILL.md'],
    ['.agents/rules/agentic-scorecard-governance.md', '.agents/rules/agentic-scorecard-governance.md'],
    ['docs/templates/instructions/AGENTS.template.md', 'AGENTS.agentic-scorecard.md'],
    ['docs/templates/instructions/copilot-instructions.template.md', '.github/copilot-instructions.agentic-scorecard.md'],
    ['examples/lightweight-starter/repo-score.config.json', 'agentic-scorecard.config.json']
  ];

  const filesWritten = [];
  for (const [srcRel, dstRel] of mappings) {
    const srcFull = path.join(root, srcRel);
    const dstFull = path.join(dest, dstRel);
    if (fs.existsSync(srcFull)) {
      fs.mkdirSync(path.dirname(dstFull), { recursive: true });
      fs.copyFileSync(srcFull, dstFull);
      filesWritten.push(dstRel);
    }
  }

  return {
    destination: dest.replace(/\\/g, '/'),
    version: FRAMEWORK_VERSION,
    filesWritten
  };
}
