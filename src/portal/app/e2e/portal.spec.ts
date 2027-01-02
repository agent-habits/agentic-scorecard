import fs from 'node:fs';
import path from 'node:path';
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { installApiFixtures } from './portal-fixtures';

const ROUTES = ['/', '/findings', '/repos', '/repos/alpha-service', '/repos/new', '/copilot', '/scans', '/gates', '/policy', '/policy/disciplines/engineering-design', '/policy/domains/eng.solid-principles', '/policy/criteria/eng.solid.srp.file-cohesion', '/habits', '/settings', '/settings/runtime'];
const THEMES = ['console', 'paper'] as const;
const VIEWPORTS = [
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'mobile', width: 390, height: 844 },
] as const;

const SELF_BADGE_RE = /\b(?:Grade\s*A\+|10\/10\s*UX|UX\s*Self-Score|self-awarded)\b/i;

test.describe('Portal E2E, axe accessibility & performance matrix', () => {
  const axeViolations: Array<{ route: string; theme: string; viewport: string; id: string; impact: string }> = [];
  let maxOverviewMs = 0;
  let maxSwitchMs = 0;

  test.beforeEach(async ({ page }) => {
    await installApiFixtures(page);
  });

  test('Overview interactive under 1s and renders all 5 operational states', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    const t0 = Date.now();
    await page.goto('/');
    await page.locator('main').getByRole('link', { name: 'alpha-service', exact: true }).waitFor();
    maxOverviewMs = Date.now() - t0;
    expect(maxOverviewMs).toBeLessThan(1000);
    for (const repo of ['alpha-service', 'beta-lib', 'gamma-api', 'delta-new', 'epsilon-legacy']) {
      await expect(page.locator('main').getByRole('link', { name: repo, exact: true })).toBeVisible();
    }
    const bodyText = await page.locator('body').innerText();
    expect(bodyText).not.toMatch(SELF_BADGE_RE);
  });

  test('Reading Rooms, Governance Cockpit simulator & Settings task groups render cleanly', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto('/policy/disciplines/engineering-design');
    await expect(page.getByRole('heading', { name: 'Engineering Design & Architecture' })).toBeVisible();
    await expect(page.getByText('Why this discipline exists')).toBeVisible();
    await expect(page.getByRole('link', { name: 'SOLID Principles & Modularity' })).toBeVisible();

    await page.getByRole('link', { name: 'SOLID Principles & Modularity' }).click();
    await expect(page.getByText('About this domain')).toBeVisible();
    await expect(page.getByRole('link', { name: 'File Cohesion & SRP Bounds' })).toBeVisible();

    await page.goto('/policy');
    await expect(page.getByText('Governance Cockpit')).toBeVisible();
    await page.getByRole('button', { name: 'Preview impact' }).click();
    await expect(page.getByText(/Live Impact Preview/)).toBeVisible();

    await page.goto('/settings');
    await expect(page.getByRole('tab', { name: 'AI Models & Cost Throttle' })).toBeVisible();
    await expect(page.getByRole('tab', { name: 'Scan Depth & Speed Throttle' })).toBeVisible();
    await expect(page.getByRole('tab', { name: 'Backup & Export' })).toBeVisible();
  });

  test('AI Copilot full-page workspace renders sessions, memory, queue, approvals & settings', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto('/copilot');
    await expect(page.getByRole('heading', { name: 'AI Copilot' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Ask AI' })).toHaveCount(0);
    await expect(page.getByRole('link', { name: 'AI Copilot' }).first()).toBeVisible();
    await expect(page.getByText('~1240 / 8192 tok (15%)')).toBeVisible();
    await page.getByRole('button', { name: 'Context' }).click();
    await expect(page.getByRole('checkbox', { name: /Agent Habits/ })).toBeVisible();
    await expect(page.getByText('Pending approvals (2)')).toBeVisible();
    await expect(page.getByText('Unlock Top Findings context')).toBeVisible();
    await expect(page.getByText('Policy diff proposal')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Approve & apply' })).toBeVisible();
    await page.getByRole('tab', { name: /Memory/ }).click();
    await expect(page.getByText('Prioritize quick wins.')).toBeVisible();
    await page.getByRole('tab', { name: /Queue/ }).click();
    await expect(page.getByText('Finding: Missing secret scan')).toBeVisible();
    await page.getByRole('button', { name: 'Copilot settings' }).click();
    await expect(page.getByText('Copilot settings & model selection')).toBeVisible();
  });

  for (const theme of THEMES) {
    for (const vp of VIEWPORTS) {
      test(`Zero serious/critical axe violations across 10 routes (${theme}, ${vp.name})`, async ({ page }) => {
        await page.setViewportSize({ width: vp.width, height: vp.height });
        await page.addInitScript((t) => {
          localStorage.setItem('asc-portal-theme', t);
          document.documentElement.setAttribute('data-theme', t);
        }, theme);
        const runBad: Array<{ route: string; id: string; impact: string }> = [];
        for (const route of ROUTES) {
          const s0 = Date.now();
          await page.goto(route);
          await page.locator('main').waitFor();
          const sw = Date.now() - s0;
          if (sw > maxSwitchMs && route !== '/') maxSwitchMs = sw;
          const res = await new AxeBuilder({ page }).analyze();
          const bad = res.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical');
          for (const v of bad) {
            axeViolations.push({ route, theme, viewport: vp.name, id: v.id, impact: v.impact ?? 'unknown' });
            runBad.push({ route, id: v.id, impact: v.impact ?? 'unknown' });
          }
        }
        expect(runBad, `axe violations (${theme}/${vp.name}): ${JSON.stringify(runBad)}`).toEqual([]);
      });
    }
  }

  test.afterAll(() => {
    const outDir = path.resolve(process.cwd(), 'test-results');
    fs.mkdirSync(outDir, { recursive: true });
    fs.writeFileSync(
      path.join(outDir, 'portal-qa.json'),
      JSON.stringify(
        {
          status: axeViolations.length === 0 ? 'pass' : 'fail',
          generatedAt: new Date().toISOString(),
          routesChecked: ROUTES.length,
          themesChecked: THEMES,
          viewportsChecked: VIEWPORTS.map((v) => v.name),
          axeSeriousCritical: axeViolations.length,
          violations: axeViolations,
          overviewLoadMs: maxOverviewMs,
          maxRouteLoadMs: maxSwitchMs,
        },
        null,
        2,
      ) + '\n',
      'utf8',
    );
  });
});
