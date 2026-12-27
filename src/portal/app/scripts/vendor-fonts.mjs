import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const appRoot = path.resolve(__dirname, '..');
const nm = path.join(appRoot, 'node_modules', '@fontsource');
const outDir = path.join(appRoot, 'src', 'styles', 'fonts');

const picks = [
  ['ibm-plex-sans', 'ibm-plex-sans-latin-400-normal.woff2'],
  ['ibm-plex-sans', 'ibm-plex-sans-latin-500-normal.woff2'],
  ['ibm-plex-sans', 'ibm-plex-sans-latin-600-normal.woff2'],
  ['ibm-plex-mono', 'ibm-plex-mono-latin-400-normal.woff2'],
  ['ibm-plex-mono', 'ibm-plex-mono-latin-500-normal.woff2'],
  ['source-serif-4', 'source-serif-4-latin-600-normal.woff2'],
];

fs.mkdirSync(outDir, { recursive: true });
let totalBytes = 0;

for (const [pkg, file] of picks) {
  const src = path.join(nm, pkg, 'files', file);
  if (!fs.existsSync(src)) {
    console.error(`[vendor-fonts] Missing font file: ${src}`);
    process.exit(1);
  }
  const dst = path.join(outDir, file);
  fs.copyFileSync(src, dst);
  const sz = fs.statSync(dst).size;
  totalBytes += sz;
  console.log(`[vendor-fonts] ${file}: ${(sz / 1024).toFixed(1)} KB`);
}

for (const pkg of ['ibm-plex-sans', 'ibm-plex-mono', 'source-serif-4']) {
  const lic = path.join(nm, pkg, 'LICENSE');
  if (fs.existsSync(lic)) {
    fs.copyFileSync(lic, path.join(outDir, `${pkg}-OFL.txt`));
  }
}

console.log(`[vendor-fonts] Total WOFF2 size: ${(totalBytes / 1024).toFixed(1)} KB (budget: 250.0 KB)`);
if (totalBytes > 250 * 1024) {
  console.error('[vendor-fonts] Font budget exceeded (> 250 KB)!');
  process.exit(1);
}
