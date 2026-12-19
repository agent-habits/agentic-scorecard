/**
 * Zero-Dependency Pure-Node YAML 1.2 Subset Codec & Linter for Commented Rubric Files.
 */

const BOOL_TRUE = new Set(['true', 'True', 'TRUE']);
const BOOL_FALSE = new Set(['false', 'False', 'FALSE']);
const NULL_WORDS = new Set(['null', 'Null', 'NULL', '~']);
const INT_RE = /^-?(?:0|[1-9][0-9]*)$/;
const FLOAT_RE = /^-?(?:0|[1-9][0-9]*)\.[0-9]+(?:[eE][+-]?[0-9]+)?$|^-?(?:0|[1-9][0-9]*)[eE][+-]?[0-9]+$/;
const SAFE_KEY_RE = /^[A-Za-z0-9_.-]+$/;
const NEED_QUOTE_RE = /[:#[\]{}&*!|>'\"%@`]|^\s|\s$|^[-?]\s|^$/;

function stripComment(line) {
  let inSq = false;
  let inDq = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === "'" && !inDq) {
      if (inSq && line[i + 1] === "'") { i++; continue; }
      inSq = !inSq;
    } else if (ch === '"' && !inSq && (i === 0 || line[i - 1] !== '\\')) {
      inDq = !inDq;
    } else if (ch === '#' && !inSq && !inDq && (i === 0 || /\s/.test(line[i - 1]))) {
      return line.slice(0, i).trimEnd();
    }
  }
  return line.trimEnd();
}

function parseFlowList(inner) {
  const items = [];
  let cur = '';
  let inSq = false;
  let inDq = false;
  for (let i = 0; i < inner.length; i++) {
    const ch = inner[i];
    if (ch === "'" && !inDq) inSq = !inSq;
    else if (ch === '"' && !inSq && (i === 0 || inner[i - 1] !== '\\')) inDq = !inDq;
    else if (ch === ',' && !inSq && !inDq) { items.push(cur); cur = ''; continue; }
    cur += ch;
  }
  if (cur.trim()) items.push(cur);
  return items.map((it) => parseScalar(it));
}

function parseScalar(raw) {
  const s = String(raw || '').trim();
  if (s === '' || NULL_WORDS.has(s)) return null;
  if (BOOL_TRUE.has(s)) return true;
  if (BOOL_FALSE.has(s)) return false;
  if (s === '[]') return [];
  if (s === '{}') return {};
  if (s.startsWith('"') && s.endsWith('"') && s.length >= 2) return JSON.parse(s);
  if (s.startsWith("'") && s.endsWith("'") && s.length >= 2) return s.slice(1, -1).replace(/''/g, "'");
  if (s.startsWith('[') && s.endsWith(']')) return parseFlowList(s.slice(1, -1));
  if (s.startsWith('{') && s.endsWith('}')) return JSON.parse(s);
  if (INT_RE.test(s)) return Number.parseInt(s, 10);
  if (FLOAT_RE.test(s)) return Number.parseFloat(s);
  return s;
}

function splitMappingKv(text) {
  let inSq = false;
  let inDq = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (ch === "'" && !inDq) {
      if (inSq && text[i + 1] === "'") { i++; continue; }
      inSq = !inSq;
    } else if (ch === '"' && !inSq && (i === 0 || text[i - 1] !== '\\')) {
      inDq = !inDq;
    } else if (ch === ':' && !inSq && !inDq && (i + 1 === text.length || /\s/.test(text[i + 1]))) {
      const kRaw = text.slice(0, i).trim();
      const vRaw = text.slice(i + 1).trim();
      const key = (kRaw.startsWith('"') || kRaw.startsWith("'")) ? String(parseScalar(kRaw)): kRaw;
      return [key, vRaw];
    }
  }
  return null;
}

function leadingSpaces(str) {
  let i = 0;
  while (i < str.length && str[i] === ' ') i++;
  return i;
}

function parseBlockScalar(lines, idx, parentIndent, style) {
  const collected = [];
  let blockIndent = null;
  let j = idx;
  while (j < lines.length) {
    const raw = lines[j][1];
    if (raw.trim() === '') { collected.push(''); j++; continue; }
    const ind = leadingSpaces(raw);
    if (ind <= parentIndent) break;
    if (blockIndent === null) blockIndent = ind;
    collected.push(raw.length >= blockIndent ? raw.slice(blockIndent): '');
    j++;
  }
  while (collected.length && collected[collected.length - 1] === '' && style.endsWith('-')) collected.pop();
  let res;
  if (style.startsWith('>')) {
    const paras = [];
    let buf = [];
    for (const ln of collected) {
      if (ln === '') {
        if (buf.length) { paras.push(buf.join(' ')); buf = []; }
        paras.push('');
      } else buf.push(ln.trim());
    }
    if (buf.length) paras.push(buf.join(' '));
    res = paras.join('\n');
  } else res = collected.join('\n');
  if (!style.endsWith('-') && collected.length) res += '\n';
  return [res, j];
}

function parseNode(lines, idx, indent) {
  while (idx < lines.length && stripComment(lines[idx][1]).trim() === '') idx++;
  if (idx >= lines.length) return [null, idx];
  const stripped = stripComment(lines[idx][1]).trimStart();
  if (stripped === '-' || stripped.startsWith('- ')) return parseSeq(lines, idx, indent);
  return parseMap(lines, idx, indent);
}

function parseSeq(lines, idx, indent) {
  const out = [];
  while (idx < lines.length) {
    const clean = stripComment(lines[idx][1]);
    if (clean.trim() === '') { idx++; continue; }
    const curInd = leadingSpaces(clean);
    if (curInd < indent) break;
    if (curInd !== indent) throw new Error(`Line ${lines[idx][0]}: invalid sequence indentation (${curInd} != ${indent})`);
    const text = clean.trimStart();
    if (!(text === '-' || text.startsWith('- '))) break;
    const after = text.length > 1 ? text.slice(1).trimStart(): '';
    if (after === '|' || after === '|-' || after === '>' || after === '>-') {
      const [val, nextIdx] = parseBlockScalar(lines, idx + 1, curInd, after);
      out.push(val); idx = nextIdx;
    } else if (after === '') {
      let nxt = idx + 1;
      while (nxt < lines.length && stripComment(lines[nxt][1]).trim() === '') nxt++;
      if (nxt < lines.length && leadingSpaces(lines[nxt][1]) > curInd) {
        const [val, nextIdx] = parseNode(lines, nxt, leadingSpaces(lines[nxt][1]));
        out.push(val); idx = nextIdx;
      } else { out.push(null); idx = nxt; }
    } else {
      const kv = splitMappingKv(after);
      if (kv && !['{', '[', '"', "'"].includes(after[0])) {
        const itemInd = curInd + 2;
        const merged = [[lines[idx][0], ' '.repeat(itemInd) + after], ...lines.slice(idx + 1)];
        const [val, relIdx] = parseMap(merged, 0, itemInd);
        out.push(val); idx += relIdx;
      } else {
        out.push(parseScalar(after)); idx++;
      }
    }
  }
  return [out, idx];
}

function parseMap(lines, idx, indent) {
  const out = {};
  while (idx < lines.length) {
    const [lnNo, raw] = lines[idx];
    const clean = stripComment(raw);
    if (clean.trim() === '') { idx++; continue; }
    const curInd = leadingSpaces(clean);
    if (curInd < indent) break;
    if (curInd !== indent) throw new Error(`Line ${lnNo}: invalid mapping indentation (${curInd} != ${indent})`);
    const text = clean.trimStart();
    const kv = splitMappingKv(text);
    if (!kv) throw new Error(`Line ${lnNo}: expected mapping entry, got \`${text.slice(0, 60)}\``);
    const [key, valRaw] = kv;
    if (Object.prototype.hasOwnProperty.call(out, key)) throw new Error(`Line ${lnNo}: duplicate mapping key \`${key}\``);
    if (valRaw === '|' || valRaw === '|-' || valRaw === '>' || valRaw === '>-') {
      const [val, nextIdx] = parseBlockScalar(lines, idx + 1, curInd, valRaw);
      out[key] = val; idx = nextIdx;
    } else if (valRaw === '') {
      let nxt = idx + 1;
      while (nxt < lines.length && stripComment(lines[nxt][1]).trim() === '') nxt++;
      if (nxt < lines.length) {
        const nxtClean = stripComment(lines[nxt][1]);
        const nxtInd = leadingSpaces(nxtClean);
        const nxtIsSeq = nxtClean.trimStart() === '-' || nxtClean.trimStart().startsWith('- ');
        if (nxtInd > curInd || (nxtInd === curInd && nxtIsSeq)) {
          const [val, nextIdx] = parseNode(lines, nxt, nxtInd);
          out[key] = val; idx = nextIdx;
        } else { out[key] = null; idx = nxt; }
      } else { out[key] = null; idx = nxt; }
    } else {
      out[key] = parseScalar(valRaw); idx++;
    }
  }
  return [out, idx];
}

export function parseYaml(text) {
  const rawLines = String(text || '').replace(/\r\n/g, '\n').replace(/\r/g, '\n').split('\n');
  const lines = [];
  rawLines.forEach((ln, i) => { if (ln.trim() !== '---') lines.push([i + 1, ln]); });
  const [val] = parseNode(lines, 0, 0);
  return val === null ? {}: val;
}

function fmtScalar(val) {
  if (val === null || val === undefined) return 'null';
  if (typeof val === 'boolean') return val ? 'true': 'false';
  if (typeof val === 'number') return String(val);
  if (Array.isArray(val) && !val.length) return '[]';
  if (val && typeof val === 'object' && !Object.keys(val).length) return '{}';
  const s = String(val);
  if (BOOL_TRUE.has(s) || BOOL_FALSE.has(s) || NULL_WORDS.has(s) || INT_RE.test(s) || FLOAT_RE.test(s) || NEED_QUOTE_RE.test(s) || s.includes('\n')) {
    return JSON.stringify(s);
  }
  return s;
}

function fmtKey(key) {
  const s = String(key);
  return (SAFE_KEY_RE.test(s) && !BOOL_TRUE.has(s) && !BOOL_FALSE.has(s) && !NULL_WORDS.has(s)) ? s: JSON.stringify(s);
}

function dumpNode(data, indent) {
  const pad = ' '.repeat(indent);
  if (Array.isArray(data)) {
    if (!data.length) return [`${pad}[]`];
    const out = [];
    for (const item of data) {
      if (item && typeof item === 'object' && !Array.isArray(item) && Object.keys(item).length) {
        let first = true;
        for (const [k, v] of Object.entries(item)) {
          const fk = fmtKey(k);
          const prefix = first ? `${pad}- `: `${pad}  `;
          first = false;
          if ((Array.isArray(v) && v.length) || (v && typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length)) {
            out.push(`${prefix}${fk}:`);
            out.push(...dumpNode(v, indent + 4));
          } else out.push(`${prefix}${fk}: ${fmtScalar(v)}`);
        }
      } else if (Array.isArray(item) && item.length) {
        out.push(`${pad}-`);
        out.push(...dumpNode(item, indent + 2));
      } else out.push(`${pad}- ${fmtScalar(item)}`);
    }
    return out;
  }
  if (data && typeof data === 'object') {
    const entries = Object.entries(data);
    if (!entries.length) return [`${pad}{}`];
    const out = [];
    for (const [k, v] of entries) {
      const fk = fmtKey(k);
      if ((Array.isArray(v) && v.length) || (v && typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length)) {
        out.push(`${pad}${fk}:`);
        out.push(...dumpNode(v, indent + 2));
      } else out.push(`${pad}${fk}: ${fmtScalar(v)}`);
    }
    return out;
  }
  return [`${pad}${fmtScalar(data)}`];
}

export function stringifyYaml(data, headerComment = '') {
  const lines = [];
  if (headerComment) {
    for (const ln of String(headerComment).trim().split('\n')) lines.push(ln ? `# ${ln}`: '#');
    lines.push('');
  }
  lines.push(...dumpNode(data, 0));
  return lines.join('\n') + '\n';
}

export function lintYamlText(text, relPath = '') {
  const issues = [];
  const raw = String(text || '');
  if (raw.includes('\r')) issues.push({ file: relPath, line: 1, rule: 'yaml-crlf', detail: 'YAML files must use LF line endings.' });
  raw.replace(/\r\n/g, '\n').split('\n').forEach((ln, idx) => {
    if (ln.includes('\t')) issues.push({ file: relPath, line: idx + 1, rule: 'yaml-hard-tab', detail: 'Use spaces, not tabs.' });
    if (ln.endsWith(' ') || ln.endsWith('\t')) issues.push({ file: relPath, line: idx + 1, rule: 'yaml-trailing-whitespace', detail: 'Remove trailing whitespace.' });
  });
  try { parseYaml(raw); } catch (err) { issues.push({ file: relPath, line: 1, rule: 'yaml-parse-error', detail: String(err.message || err) }); }
  return issues;
}
