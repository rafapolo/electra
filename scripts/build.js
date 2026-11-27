#!/usr/bin/env bun
// Build, no molde do ../cantography: minifica o index.html (CSS e JS embutidos) para dist/,
// junto com o service worker (cache com o nome do commit), o manifest e os ícones.
// O index.html da raiz continua sendo o produto que abre por file://; o dist/ é o que vai ao ar.
// Os dados já chegam aqui em gzip (zopfli) + base64, dentro de <script type="text/plain">: o
// minificador não toca neles, só no <style> e no <script> da página.

import { minify } from "html-minifier-terser";
import { minify as terser } from "terser";
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from "fs";
import { join } from "path";

const ROOT = new URL("..", import.meta.url).pathname;
const DIST = join(ROOT, "dist");
rmSync(DIST, { recursive: true, force: true });
mkdirSync(DIST, { recursive: true });

const src = readFileSync(join(ROOT, "index.html"), "utf-8");

// O blob de dados é texto base64 de vários MB: tirá-lo antes do minificador poupa tempo e
// garante que nenhum byte dele mude. Volta no fim, no mesmo lugar.
const blobs = [];
const semBlobs = src.replace(/(<script id="[^"]+" type="text\/plain">)([\s\S]*?)(<\/script>)/g, (_, a, corpo, c) => {
    blobs.push(corpo);
    return `${a}__BLOB_${blobs.length - 1}__${c}`;
});
// a fonte embutida no @font-face também é base64 grande
const fonte = semBlobs.match(/url\(data:font\/woff2;base64,([^)]+)\)/);
const semFonte = fonte ? semBlobs.replace(fonte[1], "__FONTE__") : semBlobs;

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
html = html.replace(/__BLOB_(\d+)__/g, (_, i) => blobs[+i]);
if (fonte) html = html.replace("__FONTE__", fonte[1]);
if (blobs.some(b => !html.includes(b))) throw new Error("um blob de dados não voltou inteiro");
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
const semDados = s => s.replace(/<script id="[^"]+" type="text\/plain">[\s\S]*?<\/script>/g, "").replace(/base64,[^)]+\)/, ")");
console.log(`index.html: ${kb(a)} → ${kb(b)}  (−${((1 - b / a) * 100).toFixed(1)}%)`);
console.log(`  código (sem dados): ${kb(semDados(src).length)} → ${kb(semDados(html).length)}`);
console.log(`  ${kb(Bun.gzipSync(readFileSync(join(DIST, "index.html"))).length)} em gzip, como o Pages serve`);
console.log(`sw.js: ${kb(statSync(join(DIST, "sw.js")).size)} (cache electra-${sha})`);
console.log(`dist/ pronto em ${DIST}`);
