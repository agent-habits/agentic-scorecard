/**
 * Unit Tests: Markdown, HTML Dashboard, Breakdown Helper & Static Site Reporters.
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { evaluateAndRollup } from '../../src/node/core/rollup-engine.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';
import { generateHtmlDashboard } from '../../src/node/reporters/html-dashboard-reporter.mjs';
import { generateScoringRegisterMarkdown } from '../../src/node/reporters/markdown-reporter.mjs';
import { renderSiteBreakdownSection } from '../../src/node/reporters/site-breakdown-helper.mjs';
import { generateStaticDocumentationSite } from '../../src/node/reporters/static-site-generator.mjs';

export function runReportersTests() {
  const { litePack } = generatePresetPacks();
  const sampleReport = evaluateAndRollup(litePack, {}, { targetRepo: { name: 'reporter-demo', path: '/tmp/reporter-demo' } });

  const md = generateScoringRegisterMarkdown(sampleReport);
  assert.ok(md.includes('Master Repository Scoring Register'), 'Expected Markdown register heading');
  assert.ok(md.includes('engineering-design'), 'Expected discipline row in Markdown');

  const dash = generateHtmlDashboard(sampleReport, []);
  assert.ok(dash.includes('<!DOCTYPE html>') && dash.includes('reporter-demo'), 'Expected standalone HTML dashboard');

  const bd = renderSiteBreakdownSection(sampleReport);
  assert.ok(bd.includes('Score') && bd.includes('Target'), 'Expected Score | Target columns in breakdown helper');

  const tmpSite = fs.mkdtempSync(path.join(os.tmpdir(), 'repo-scoring-site-test-'));
  const htmlReturned = generateStaticDocumentationSite(sampleReport, tmpSite);
  const indexPath = path.join(tmpSite, 'index.html');
  assert.ok(fs.existsSync(indexPath) && typeof htmlReturned === 'string', 'Expected static docs/site index.html to be generated');
  const html = fs.readFileSync(indexPath, 'utf8');
  assert.ok(html.includes('practices-agent-habits.svg'), 'Expected Agent Habits badge in generated docs/site HTML');
  fs.rmSync(tmpSite, { recursive: true, force: true });
}
