// Patch @quartz-community/latex to load KaTeX from local files instead of
// the jsdelivr CDN (unreachable in some networks).
// Idempotent: safe to run any number of times.
// Wired into package.json as both `postinstall` and `prebuild`, so the
// patch survives `npm i` and is always re-applied before a build.
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const root = dirname(fileURLToPath(import.meta.url));
const target = join(root, "node_modules", "@quartz-community", "latex", "dist", "index.js");

const replacements = [
  [
    /var KATEX_CSS = "[^"]*katex\.min\.css"/,
    'var KATEX_CSS = "/static/katex/katex.min.css"',
  ],
  [
    /src: "[^"]*copy-tex\.min\.js"/,
    'src: "/static/katex/copy-tex.min.js"',
  ],
];

if (!existsSync(target)) {
  console.log("[patch-katex] latex plugin not found, skipping");
  process.exit(0);
}

let source = readFileSync(target, "utf8");
let changed = false;

for (const [pattern, replacement] of replacements) {
  const next = source.replace(pattern, replacement);
  if (next !== source) {
    changed = true;
    source = next;
  }
}

if (changed) {
  writeFileSync(target, source, "utf8");
  console.log("[patch-katex] applied local KaTeX paths");
} else {
  console.log("[patch-katex] already patched");
}
