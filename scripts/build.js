#!/usr/bin/env bun
// Build, no molde do ../cantography: minifica o index.html (CSS e JS embutidos) para dist/,
// junto com o service worker (cache com o nome do commit), o manifest e os ícones.
// Os dados ficam fora da página, em dados/<nome>.<hash>.json.gz (zopfli, monta_pagina.py): o build
// só os copia. O index.html e o dados/ da raiz são o produto versionado; o dist/ é o que vai ao ar.

import { minify } from "html-minifier-terser";
import { minify as terser } from "terser";
import { copyFileSync, cpSync, existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from "fs";
import { join } from "path";

const ROOT = new URL("..", import.meta.url).pathname;
const DIST = join(ROOT, "dist");
rmSync(DIST, { recursive: true, force: true });
mkdirSync(DIST, { recursive: true });

const src = readFileSync(join(ROOT, "index.html"), "utf-8");

// a fonte embutida no @font-face é base64 grande: sai antes do minificador e volta intacta
const fonte = src.match(/url\(data:font\/woff2;base64,([^)]+)\)/);
const semFonte = fonte ? src.replace(fonte[1], "__FONTE__") : src;

const sha = (process.env.GITHUB_SHA || Bun.spawnSync(["git", "rev-parse", "HEAD"], { cwd: ROOT }).stdout.toString().trim() || "dev").slice(0, 8);

let html = await minify(semFonte, {
    collapseWhitespace: true,
    conservativeCollapse: false,
    removeComments: true,
    removeRedundantAttributes: true,
    removeScriptTypeAttributes: true,
    removeStyleLinkTypeAttributes: true,
    useShortDoctype: true,
    minifyCSS: true,
    minifyJS: { compress: { passes: 2 }, mangle: true, format: { comments: false } },
    sortAttributes: true,
});
if (fonte) html = html.replace("__FONTE__", fonte[1]);
const dados = JSON.parse(src.match(/<script id="dados" type="application\/json">([^<]+)<\/script>/)[1]);
for (const p of Object.values(dados)) if (!existsSync(join(ROOT, p))) throw new Error(`${p} não existe: rode o monta_pagina.py`);
cpSync(join(ROOT, "dados"), join(DIST, "dados"), { recursive: true, filter: f => !f.endsWith(".md") });
// o service worker só existe no ar; a página registra ./sw.js quando não é file://
html = html.replace("'electra-dev'", `'electra-${sha}'`);
writeFileSync(join(DIST, "index.html"), html);

const sw = readFileSync(join(ROOT, "sw.js"), "utf-8").replace(/^const V = '[^']*';/m, `const V = 'electra-${sha}';`);
if (!sw.includes(`electra-${sha}`)) throw new Error("sw.js: nome do cache não encontrado");
writeFileSync(join(DIST, "sw.js"), (await terser(sw, { toplevel: true, compress: { passes: 2 }, mangle: true, format: { comments: false } })).code);

for (const f of ["favicon.svg", "apple-touch-icon.png", "icon-512.png", "manifest.webmanifest", "og.jpg"]) {
    if (existsSync(join(ROOT, f))) copyFileSync(join(ROOT, f), join(DIST, f));
}

const kb = n => (n / 1024).toFixed(1) + " KB";
const a = statSync(join(ROOT, "index.html")).size, b = statSync(join(DIST, "index.html")).size;
console.log(`index.html: ${kb(a)} → ${kb(b)}  (−${((1 - b / a) * 100).toFixed(1)}%), ${kb(Bun.gzipSync(readFileSync(join(DIST, "index.html"))).length)} em gzip, como o Pages serve`);
for (const [k, p] of Object.entries(dados)) {
    const n = statSync(join(DIST, p)).size, gz = p.endsWith(".gz") ? n : Bun.gzipSync(readFileSync(join(DIST, p))).length;
    console.log(`  ${k.padEnd(12)} ${kb(gz).padStart(10)} na rede  ${p}`);
}
console.log(`sw.js: ${kb(statSync(join(DIST, "sw.js")).size)} (cache electra-${sha})`);
console.log(`dist/ pronto em ${DIST}`);
