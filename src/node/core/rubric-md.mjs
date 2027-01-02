/**
 * Zero-Dependency Markdown + YAML Frontmatter Rubric Parser & Narrative Validator.
 * Exact Node.js ESM mirror of `src/python/agentic_scorecard/rubric_md.py`.
 */

import { parseYaml } from './yaml-codec.mjs';

export const VALID_REFERENCE_KINDS = new Set([
  'book', 'paper', 'rfc', 'standard', 'article', 'talk', 'course', 'guide', 'documentation',
]);

const H1_RE = /^#\s+(.+?)\s*$/;
const H2_RE = /^##\s+(.+?)\s*$/;
const BULLET_RE = /^\s*(?:[-*+]|\d+[.)])\s+(.+?)\s*$/;
const PERSP_RE = /^\*\*([^*]+)\*\*\s*(?::|—|--|-)\s*(.+?)\s*$/;
const REF_LINK_RE = /^\*\*\[([^\]]+)\]\(([^)]+)\)\*\*(?:\s*(?:—|--|-)\s*(.+))?$/;
const REF_PLAIN_RE = /^\*\*([^*]+)\*\*(?:\s*(?:—|--|-)\s*(.+))?$/;
const REF_META_RE = /^(.*?)\s*\(`?([A-Za-z-]+)`?(?:,\s*(.+?))?\)\s*$/;
const SUB_WHY_RE = /^\*Why read:\*\s*(.+?)\s*$/i;
const SUB_HINT_RE = /^\*Agent research hint:\*\s*(.+?)\s*$/i;
const RANK_RE = /^\*\*([1-9]|10)\*\*\s*(?::|—|-)\s*(.+?)\s*$/;
const RANK_BLANK_RE = /^(?:\*\(intentionally blank\)\*|\(intentionally blank\)|""|'')$/i;

const SECTION_PROSE = {
  summary: 'summary',
  'what it means': 'whatItMeans',
  'why it matters': 'whyItMatters',
  justification: 'justification',
  'agent instructions': 'agentInstructions',
};

const SECTION_LIST = {
  'best practices': 'bestPractices',
  considerations: 'considerations',
  'evaluation methods': 'evaluationMethods',
  'improvement playbook': 'improvementPlaybook',
  'action item templates': 'actionItemTemplates',
};

export function splitFrontmatter(text) {
  const norm = String(text ?? '').replace(/\r\n/g, '\n');
  const lines = norm.split('\n');
  if (!lines.length || lines[0].trim() !== '---') {
    throw new Error('Rubric Markdown file must begin with `---` YAML frontmatter.');
  }
  let endIdx = -1;
  for (let i = 1; i < lines.length; i++) {
    if (lines[i].trim() === '---') { endIdx = i; break; }
  }
  if (endIdx === -1) throw new Error('Unclosed YAML frontmatter delimiter `---`.');
  const fmText = lines.slice(1, endIdx).join('\n');
  const data = fmText.trim() ? parseYaml(fmText) : {};
  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    throw new Error('YAML frontmatter must be a key/value mapping.');
  }
  return { frontmatter: data, body: lines.slice(endIdx + 1).join('\n'), bodyStartLine: endIdx + 2 };
}

function splitSections(body) {
  let titleH1 = null;
  const sections = [];
  let curName = null;
  let curLines = [];
  let inFence = false;
  for (const line of body.split('\n')) {
    const trimmed = line.trimStart();
    if (trimmed.startsWith('```') || trimmed.startsWith('~~~')) inFence = !inFence;
    if (!inFence) {
      if (titleH1 === null && curName === null) {
        const hm = H1_RE.exec(line);
        if (hm) { titleH1 = hm[1].trim(); continue; }
      }
      const h2 = H2_RE.exec(line);
      if (h2) {
        if (curName !== null) sections.push([curName, curLines]);
        curName = h2[1].trim();
        curLines = [];
        continue;
      }
    }
    if (curName !== null) curLines.push(line);
  }
  if (curName !== null) sections.push([curName, curLines]);
  return { titleH1, sections };
}

const cleanProse = (lines) => lines.map((ln) => ln.trimEnd()).join('\n').trim();

function parseListItems(lines) {
  const out = [];
  for (const ln of lines) {
    const m = BULLET_RE.exec(ln);
    if (m) out.push(m[1].trim());
  }
  return out;
}

function parsePerspectives(lines) {
  const out = [];
  for (const ln of lines) {
    const bm = BULLET_RE.exec(ln);
    if (!bm) continue;
    const pm = PERSP_RE.exec(bm[1].trim());
    if (pm) out.push({ lens: pm[1].trim(), summary: pm[2].trim() });
  }
  return out;
}

function parseReferences(lines) {
  const out = [];
  let cur = null;
  for (const ln of lines) {
    if (!ln.trim()) continue;
    const indent = ln.length - ln.trimStart().length;
    const bm = BULLET_RE.exec(ln);
    if (!bm) continue;
    const content = bm[1].trim();
    if (indent >= 2 && cur !== null) {
      const wm = SUB_WHY_RE.exec(content);
      const hm = SUB_HINT_RE.exec(content);
      if (wm) cur.whyRead = wm[1].trim();
      else if (hm) cur.agentResearchHint = hm[1].trim();
      continue;
    }
    let url = '';
    let title = '';
    let tail = '';
    const lm = REF_LINK_RE.exec(content);
    if (lm) {
      title = lm[1].trim();
      url = lm[2].trim();
      tail = (lm[3] || '').trim();
    } else {
      const pm = REF_PLAIN_RE.exec(content);
      if (!pm) continue;
      title = pm[1].trim();
      tail = (pm[2] || '').trim();
    }
    let author = '';
    let kind = '';
    let section = '';
    if (tail) {
      const mm = REF_META_RE.exec(tail);
      if (mm) {
        author = mm[1].trim();
        kind = mm[2].trim().toLowerCase();
        section = (mm[3] || '').trim();
      } else {
        author = tail;
      }
    }
    cur = { title, author, kind, section, url, whyRead: '', agentResearchHint: '' };
    out.push(cur);
  }
  return out;
}

function parseRankGuide(lines) {
  const out = {};
  for (const ln of lines) {
    const bm = BULLET_RE.exec(ln);
    if (!bm) continue;
    const rm = RANK_RE.exec(bm[1].trim());
    if (!rm) continue;
    const rank = rm[1];
    const body = rm[2].trim();
    if (RANK_BLANK_RE.test(body)) { out[rank] = ''; continue; }
    const parts = body.split('|').map((p) => p.trim());
    const entry = { summary: parts[0], evidence: '', howTo: '' };
    for (const extra of parts.slice(1)) {
      const lower = extra.toLowerCase();
      if (lower.startsWith('*evidence:*')) entry.evidence = extra.slice(11).trim();
      else if (lower.startsWith('*how-to:*')) entry.howTo = extra.slice(9).trim();
    }
    out[rank] = entry;
  }
  return out;
}

function deriveSlotAnchors(rg) {
  const txt = (keys) => {
    for (const k of keys) {
      const v = rg[k];
      if (v && typeof v === 'object' && String(v.summary || '').trim()) return String(v.summary).trim();
    }
    return '';
  };
  return {
    low: txt(['1', '2', '3']),
    msp: txt(['5', '4', '6']),
    benchmark: txt(['7', '6', '8']),
    high: txt(['8', '9', '7']),
    aaa: txt(['10', '9', '8']),
  };
}

export function parseRubricMarkdown(text, sourcePath = null) {
  const { frontmatter, body } = splitFrontmatter(text);
  const out = { ...frontmatter };
  const { titleH1, sections } = splitSections(body);
  if (!out.title && titleH1) out.title = titleH1;
  for (const [heading, lines] of sections) {
    const key = heading.toLowerCase().replace(/–/g, '-').trim();
    if (Object.prototype.hasOwnProperty.call(SECTION_PROSE, key)) {
      const val = cleanProse(lines);
      if (val) out[SECTION_PROSE[key]] = val;
    } else if (Object.prototype.hasOwnProperty.call(SECTION_LIST, key)) {
      const items = parseListItems(lines);
      if (items.length) out[SECTION_LIST[key]] = items;
    } else if (key === 'perspectives & trade-offs' || key === 'perspectives') {
      const persp = parsePerspectives(lines);
      if (persp.length) out.perspectives = persp;
    } else if (key === 'references & further reading' || key === 'references') {
      const refs = parseReferences(lines);
      if (refs.length) out.references = refs;
    } else if (key === '1-10 enablement guide' || key === 'rank guide') {
      const rg = parseRankGuide(lines);
      if (Object.keys(rg).length) out.rankGuide = rg;
    }
  }
  if (sourcePath && !out.sourceDoc) out.sourceDoc = String(sourcePath).replace(/\\/g, '/');
  if ((!Array.isArray(out.industryStandards) || !out.industryStandards.length) && Array.isArray(out.references)) {
    out.industryStandards = out.references.map((r) => (r.author ? `${r.title} (${r.author})` : r.title));
  }
  if (!out.slotAnchors && out.rankGuide && typeof out.rankGuide === 'object') {
    out.slotAnchors = deriveSlotAnchors(out.rankGuide);
  }
  return out;
}

export function validateNarrativeFields(data, rel) {
  const errs = [];
  if (data.perspectives !== undefined && data.perspectives !== null) {
    if (!Array.isArray(data.perspectives)) {
      errs.push({ file: rel, rule: 'narrative-invalid-perspectives', detail: '`perspectives` must be a list of {lens, summary} items.' });
    } else {
      data.perspectives.forEach((item, idx) => {
        if (!item || typeof item !== 'object' || !String(item.lens || '').trim() || !String(item.summary || '').trim()) {
          errs.push({ file: rel, rule: 'narrative-invalid-perspective-item', detail: `Perspective #${idx + 1} requires non-empty \`lens\` and \`summary\`.` });
        }
      });
    }
  }
  if (data.references !== undefined && data.references !== null) {
    if (!Array.isArray(data.references)) {
      errs.push({ file: rel, rule: 'narrative-invalid-references', detail: '`references` must be a list of reference objects.' });
    } else {
      data.references.forEach((item, idx) => {
        if (!item || typeof item !== 'object' || !String(item.title || '').trim()) {
          errs.push({ file: rel, rule: 'narrative-invalid-reference-item', detail: `Reference #${idx + 1} requires a non-empty \`title\`.` });
          return;
        }
        const url = String(item.url || '').trim();
        if (url && !url.startsWith('http://') && !url.startsWith('https://')) {
          errs.push({ file: rel, rule: 'narrative-invalid-reference-url', detail: `Reference #${idx + 1} URL must start with http:// or https://.` });
        }
        const kind = String(item.kind || '').trim().toLowerCase();
        if (kind && !VALID_REFERENCE_KINDS.has(kind)) {
          errs.push({ file: rel, rule: 'narrative-invalid-reference-kind', detail: `Reference #${idx + 1} kind \`${kind}\` is not supported.` });
        }
      });
    }
  }
  return errs;
}
