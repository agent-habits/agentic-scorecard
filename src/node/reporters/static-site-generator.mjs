/**
 * Layered Static Documentation Site Generator Orchestrator.
 * Emits root showcase/concept pages, `guides/*.html`, `rubrics/search-index.json`,
 * and sharded `rubrics/<discipline-id>.html` Public Reading Rooms from canonical `.md` rubrics.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { RubricStore } from '../core/rubric-store.mjs';
import { renderAgentQuickstartPage } from './site-agent-quickstart-page.mjs';
import { renderGuidePages, renderWaysToUsePage } from './site-guides-pages.mjs';
import { renderHabitsPage } from './site-habits-page.mjs';
import { renderIndexPage, renderPhilosophyPage } from './site-home-and-philosophy.mjs';
import { renderDisciplineReadingRoomPage } from './site-rubric-discipline-page.mjs';
import { buildRubricSearchIndex, renderRubricsIndexPage } from './site-rubrics-index-page.mjs';
import { renderStandardSiteStyles } from './site-standard-styles.mjs';

const MODULE_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(MODULE_DIR, '../../..');

function loadCatalogAndTiers(report) {
  try {
    const store = new RubricStore(REPO_ROOT);
    if (store.isHierarchical) {
      const catalogPack = store.loadTierPack('full-catalog');
      const tierStats = ['lite', 'standard', 'comprehensive', 'full-catalog'].map((id) => {
        const pack = id === 'full-catalog' ? catalogPack : store.loadTierPack(id);
        const crits = (pack?.disciplines || []).flatMap((d) =>
          (d.domains || []).flatMap((dm) => (dm.categories || []).flatMap((c) => c.criteria || []))
        );
        const external = crits.filter((c) => c.evidenceSource === 'external-operational').length;
        return { id, total: crits.length, internal: crits.length - external, external };
      });
      return { catalogPack, tierStats };
    }
  } catch {
    // Fall back to report disciplines when invoked in isolated temp fixtures
  }
  return { catalogPack: report || { disciplines: [] }, tierStats: [] };
}

function writeLf(filePath, content) {
  fs.writeFileSync(filePath, String(content).replace(/\r\n/g, '\n'), 'utf8');
}

export function generateStaticDocumentationSite(report, targetSiteDir) {
  const { catalogPack, tierStats } = loadCatalogAndTiers(report);
  const discs = catalogPack?.disciplines || [];
  const schemaVer = report?.versionMetadata?.rubricSchemaVersion || '1.2.0';
  const stylesRoot = renderStandardSiteStyles(0);
  const stylesDepth1 = renderStandardSiteStyles(1);

  fs.mkdirSync(targetSiteDir, { recursive: true });
  const guidesDir = path.join(targetSiteDir, 'guides');
  const rubricsDir = path.join(targetSiteDir, 'rubrics');
  fs.mkdirSync(guidesDir, { recursive: true });
  fs.mkdirSync(rubricsDir, { recursive: true });

  const indexHtml = renderIndexPage({ styles: stylesRoot, schemaVer });
  writeLf(path.join(targetSiteDir, 'index.html'), indexHtml);
  writeLf(path.join(targetSiteDir, 'philosophy.html'), renderPhilosophyPage({ styles: stylesRoot }));
  writeLf(path.join(targetSiteDir, 'habits.html'), renderHabitsPage({ catalogPack, styles: stylesRoot }));
  writeLf(path.join(targetSiteDir, 'ways-to-use.html'), renderWaysToUsePage({ styles: stylesRoot }));
  writeLf(path.join(targetSiteDir, 'agent-quickstart.html'), renderAgentQuickstartPage({ styles: stylesRoot }));
  writeLf(path.join(targetSiteDir, 'rubrics.html'), renderRubricsIndexPage({ catalogPack, tierStats, styles: stylesRoot }));

  const guidePages = renderGuidePages({ stylesDepth1 });
  for (const [name, html] of Object.entries(guidePages)) {
    writeLf(path.join(guidesDir, name), html);
  }

  const activeRubricFiles = new Set();
  discs.forEach((disc, idx) => {
    const fileName = `${disc.id}.html`;
    activeRubricFiles.add(fileName);
    const prevDisc = idx > 0 ? discs[idx - 1] : null;
    const nextDisc = idx < discs.length - 1 ? discs[idx + 1] : null;
    writeLf(
      path.join(rubricsDir, fileName),
      renderDisciplineReadingRoomPage({ disc, prevDisc, nextDisc, stylesDepth1 })
    );
  });
  for (const existing of fs.readdirSync(rubricsDir)) {
    if (existing.endsWith('.html') && !activeRubricFiles.has(existing)) {
      fs.unlinkSync(path.join(rubricsDir, existing));
    }
  }

  const searchIndex = buildRubricSearchIndex(catalogPack);
  writeLf(path.join(rubricsDir, 'search-index.json'), JSON.stringify(searchIndex) + '\n');
  return indexHtml;
}
