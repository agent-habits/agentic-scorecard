import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const distDir = path.resolve(__dirname, '../../dist');

const MAX_JS_GZ = 120 * 1024;
const MAX_CSS_GZ = 30 * 1024;
const MAX_FONTS = 250 * 1024;

function walk(dir) {
  const out = [];
  for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, ent.name);
    if (ent.isDirectory()) out.push(...walk(full));
    else out.push(full);
  }
  return out;
}

if (!fs.existsSync(distDir)) {
  console.error(`[check-budget] Missing build output: ${distDir}`);
  process.exit(1);
}

let jsGz = 0;
let cssGz = 0;
let fontsRaw = 0;
const cdnHits = [];

for (const fp of walk(distDir)) {
  if (/\.(?:html|css|js|json|txt)$/i.test(fp)) {
    const raw = fs.readFileSync(fp, 'utf8');
    if (raw.includes('\r\n')) fs.writeFileSync(fp, raw.replace(/\r\n/g, '\n'), 'utf8');
  }
  const buf = fs.readFileSync(fp);
  const rel = path.relative(distDir, fp).replace(/\\/g, '/');
  if (fp.endsWith('.js')) {
    jsGz += zlib.gzipSync(buf).length;
    const txt = buf.toString('utf8');
    if (/https?:\/\/(?:fonts\.googleapis|cdn\.jsdelivr|unpkg\.com|cdnjs\.cloudflare)/i.test(txt)) {
      cdnHits.push(rel);
    }
  } else if (fp.endsWith('.css')) {
    cssGz += zlib.gzipSync(buf).length;
    const txt = buf.toString('utf8');
    if (/https?:\/\//i.test(txt)) cdnHits.push(rel);
  } else if (fp.endsWith('.html')) {
    const txt = buf.toString('utf8');
    if (/(?:src|href)=["']https?:\/\//i.test(txt)) cdnHits.push(rel);
  } else if (fp.endsWith('.woff2')) {
    fontsRaw += buf.length;
  }
}

const kb = (n) => `${(n / 1024).toFixed(1)} KB`;
console.log(`[check-budget] JS gzip: ${kb(jsGz)} / 120.0 KB | CSS gzip: ${kb(cssGz)} / 30.0 KB | Fonts: ${kb(fontsRaw)} / 250.0 KB | CDN hits: ${cdnHits.length}`);

const fails = [];
if (jsGz > MAX_JS_GZ) fails.push(`JS gzip ${kb(jsGz)} exceeds 120.0 KB`);
if (cssGz > MAX_CSS_GZ) fails.push(`CSS gzip ${kb(cssGz)} exceeds 30.0 KB`);
if (fontsRaw > MAX_FONTS) fails.push(`Fonts ${kb(fontsRaw)} exceed 250.0 KB`);
if (cdnHits.length > 0) fails.push(`External CDN references found in: ${cdnHits.join(', ')}`);

if (fails.length > 0) {
  console.error('[check-budget] FAILED:\n  - ' + fails.join('\n  - '));
  process.exit(1);
}
console.log('[check-budget] PASS');
