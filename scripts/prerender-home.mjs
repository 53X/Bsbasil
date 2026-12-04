import { copyFileSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

function routeChunkUrls() {
  const assetDir = resolve(clientDir, 'assets');
  const names = new Set();
  const pattern = /import\(\s*["']\.\/([A-Za-z0-9._-]+\.js)["']\s*\)/g;
  for (const file of readdirSync(assetDir)) {
    if (!file.endsWith('.js')) continue;
    const text = readFileSync(resolve(assetDir, file), 'utf8');
    for (const match of text.matchAll(pattern)) {
      if (/^(catalog|product|about|contact|lookbook|cart|faq|privacy-policy|terms-of-use|sign-in|success|cancel)-/.test(match[1])) {
        names.add(`/assets/${match[1]}`);
      }
    }
  }
  return [...names];
}

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const clientDir = resolve(root, 'dist/client');
const indexPath = resolve(clientDir, 'index.html');
const shellPath = resolve(clientDir, 'shell.html');

copyFileSync(indexPath, shellPath);

try {
  const mod = await import(pathToFileURL(resolve(root, 'dist/prerender/prerender.mjs')).href);
  const render = mod.render;
  const result = await render('/', 'https://bsbasil.vercel.app');
  let body = result.html || '';
  const hydration = body.match(/<script[^>]*>\s*window\.__staticRouterHydrationData[\s\S]*?<\/script>/);
  if (hydration) body = body.replace(hydration[0], '');
  // React 19 emits image preloads inside the render container. Hydration
  // expects those in <head>, and leaving them in #app makes React discard
  // the server HTML (error 418) and paint the hero only after JavaScript.
  const hoisted = [];
  body = body.replace(/<link\b[^>]*\brel="preload"[^>]*>/gi, (tag) => {
    hoisted.push(tag);
    return '';
  });

  const hosts = new Set(['https://cdn.shopify.com']);
  for (const match of body.matchAll(/https:\/\/[a-z0-9.-]+\.myshopify\.com/g)) {
    hosts.add(match[0]);
  }
  const preconnects = [...hosts]
    .map((origin) => `<link rel="preconnect" href="${origin}" crossorigin />`)
    .join('\n');

  const template = readFileSync(shellPath, 'utf8');
  const head = [preconnects, ...hoisted, result.head || ''].filter(Boolean).join('\n');
  let page = template
    .replace('<!--app-head-->', () => head)
    .replace('<!--app-html-->', () => body);
  const stylesheet = page.match(/<link rel="stylesheet"[^>]*>/);
  if (stylesheet) {
    page = page.replace(stylesheet[0], '');
    const href = stylesheet[0].match(/href="([^"]+)"/);
    const early = href
      ? `<link rel="preload" href="${href[1]}" as="style" fetchpriority="high" data-async-css="1" onload="this.onload=null;this.rel='stylesheet';requestAnimationFrame(function(){document.documentElement.classList.add('css-ready')})" />\n    <noscript><link rel="stylesheet" href="${href[1]}"><style>#app{visibility:visible!important}</style></noscript>`
      : stylesheet[0];
    page = page.replace('</style>', `</style>\n    ${early}`);
  }
  if (hydration) {
    page = page.replace('</body>', `${hydration[0]}\n  </body>`);
  }
  page = page
    .replaceAll('<link rel="modulepreload"', '<link rel="modulepreload" fetchpriority="low"')
    .replaceAll('<script type="module"', '<script type="module" fetchpriority="low"');
  const chunks = routeChunkUrls();
  if (chunks.length > 0) {
    const list = JSON.stringify(chunks);
    const warm = `<script>(function(){var hrefs=${list};function add(){hrefs.forEach(function(href){var link=document.createElement("link");link.rel="prefetch";link.as="script";link.href=href;document.head.appendChild(link);});}var hero=document.querySelector('img[fetchpriority="high"]');if(hero&&!hero.complete)hero.addEventListener("load",add,{once:true});else add();})();</script>`;
    page = page.replace('</body>', `${warm}\n  </body>`);
    const links = chunks.map((href) => `<link rel="prefetch" as="script" href="${href}" />`).join('\n    ');
    const shell = readFileSync(shellPath, 'utf8').replace('</head>', `    ${links}\n  </head>`);
    writeFileSync(shellPath, shell);
  }
  writeFileSync(indexPath, page);
  console.log(`prerendered homepage (${page.length} bytes)`);
} catch (error) {
  console.error('prerender failed, serving the app shell for /', error);
  copyFileSync(shellPath, indexPath);
  process.exitCode = 1;
}
