// @ts-check
/**
 * Markdown for the AI agents (see `src/lib/markdown/shared.ts`).
 * The pages made from data (party, measures, blocks, categories, home) write their own `index.md` with an endpoint.
 * This integration writes the `index.md` of every other page, converting the `<main>` of its built HTML:
 * the information pages, the calendar, the polls, the tests and the tools.
 *
 * A page gets a Markdown file when its HTML has `<link rel="alternate" type="text/markdown">` (`BaseLayout.astro`
 * adds it, unless the page sets `markdown={false}`). So a new page is covered with no other change, and a page that
 * says it has a Markdown version always has the file: the build stops if it does not.
 */
import { existsSync, readFileSync, readdirSync, statSync, unlinkSync, writeFileSync } from 'node:fs';
import { availableParallelism } from 'node:os';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Worker } from 'node:worker_threads';
import TurndownService from 'turndown';
import { gfm } from 'turndown-plugin-gfm';

const ALTERNATE = /<link rel="alternate" type="text\/markdown"/;
const META_REFRESH = /<meta\s+http-equiv=["']refresh["']\s+content=["'][^"']*url=([^"'\s>]+)/i;
/** Internal HTML templates fetched by the Cloudflare Worker; they are not public pages. */
const INTERNAL_TEMPLATES = [/(?:^|\/)datos\/medidas\/[^/]+\/index\.html$/, /(?:^|\/)municipales\/municipio\/index\.html$/];

/**
 * True when a built HTML file is an internal Worker template rather than a public URL.
 * @param {string} relPath Path relative to `dist/`, using `/` separators.
 */
export const isInternalTemplate = (relPath) => INTERNAL_TEMPLATES.some((pattern) => pattern.test(relPath));

/**
 * Extract the target URL from a `<meta http-equiv="refresh" content="0;url=...">` redirect page.
 * @param {string} html
 */
export const extractMetaRefreshTarget = (html) => {
  const match = html.match(META_REFRESH);
  return match ? decode(match[1]) : null;
};

/**
 * The pages of a folder: every `index.html`, at any depth.
 * @param {string} folder
 * @returns {Generator<string>}
 */
function* pagesIn(folder) {
  for (const entry of readdirSync(folder, { withFileTypes: true })) {
    const path = join(folder, entry.name);
    if (entry.isDirectory()) yield* pagesIn(path);
    else if (entry.name === 'index.html') yield path;
  }
}

/** @type {Record<string, string>} */
const ENTITIES = { '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&#x27;': "'", '&nbsp;': ' ' };
/** @param {string} text */
const decode = (text) => text.replace(/&(?:amp|lt|gt|quot|#39|#x27|nbsp);/g, (entity) => ENTITIES[entity]);

/**
 * The `content` of a `<meta>` or the `href` of a `<link>` of the head.
 * @param {string} html
 * @param {RegExp} pattern
 */
const headValue = (html, pattern) => {
  const match = html.match(pattern);
  return match ? decode(match[1]) : '';
};

/**
 * A value in the front matter, quoted: a colon or a quote in the text does not break the YAML.
 * @param {string} value
 */
const yaml = (value) => JSON.stringify(value);

/** @param {URL} site */
export function makeConverter(site) {
  const converter = new TurndownService({ headingStyle: 'atx', bulletListMarker: '-', codeBlockStyle: 'fenced', emDelimiter: '*' });
  converter.use(gfm);
  // A table with no rows (a script fills it in the browser) says nothing, and the GFM table rule fails on it:
  // it reads the first row. A rule added later is tried first, so this one runs before the GFM one.
  converter.addRule('empty-table', {
    filter: (node) => node.nodeName === 'TABLE' && /** @type {HTMLTableElement} */ (node).rows.length === 0,
    replacement: () => '',
  });
  // What an agent cannot read or use: pictures, scripts, controls, dialogs and what the page hides.
  // Keep button text inside table cells (e.g. province drill-down buttons or sortable headers) so table labels stay intact.
  const insideTableCell = (/** @type {Node} */ node) => {
    for (let parent = node.parentNode; parent; parent = parent.parentNode) {
      if (parent.nodeName === 'TD' || parent.nodeName === 'TH') return true;
      if (parent.nodeName === 'TABLE') return false;
    }
    return false;
  };
  converter.remove(/** @type {any} */ (['script', 'style', 'svg', 'canvas', 'iframe', 'noscript', 'template', 'dialog', 'input', 'select', 'textarea', 'img']));
  converter.remove((node) => node.nodeName === 'BUTTON' && !insideTableCell(node));
  // Links are absolute: an agent reads the file out of the site. A link to the page itself keeps only its text.
  converter.addRule('absolute-links', {
    filter: 'a',
    replacement: (content, node) => {
      const href = /** @type {HTMLElement} */ (node).getAttribute('href') ?? '';
      const text = content.replace(/\s+/g, ' ').trim();
      if (!text) return '';
      if (!href || href.startsWith('#') || href.startsWith('javascript:')) return text;
      return `[${text}](${new URL(href, site).href})`;
    },
  });
  // Added last via `addRule` so it unshifts to the front and beats built-in rules like `<p>`, `<li>`, `<a>`, and `<h1>`–`<h6>`.
  converter.addRule('omit-hidden', {
    filter: (node) =>
      node.hasAttribute('hidden') ||
      node.getAttribute('aria-hidden') === 'true' ||
      node.hasAttribute('data-md-omit') ||
      (node.nodeName === 'LI' && !node.textContent?.trim()),
    replacement: () => '',
  });
  return converter;
}

/**
 * Convert an HTML page that advertises `<link rel="alternate" type="text/markdown">` into Markdown.
 * Returns `null` when the page does not advertise Markdown, or `'missing-main'` when `<main>` is absent.
 * @param {string} html
 * @param {TurndownService} converter
 */
export function htmlToMarkdown(html, converter) {
  if (!ALTERNATE.test(html)) return null;
  const main = html.match(/<main[^>]*>([\s\S]*)<\/main>/);
  if (!main) return 'missing-main';
  const title = headValue(html, /<title>([^<]*)<\/title>/);
  const description = headValue(html, /<meta name="description" content="([^"]*)"/);
  const url = headValue(html, /<link rel="canonical" href="([^"]*)"/);
  // The CSS puts a block between two tags that touch (`<a>CIS</a><span>El País</span>`); in text they need a space.
  const spaced = main[1].replace(/(<\/(?:a|span|small|strong|em|b|abbr)>)(<(?:a|span|small|strong|em|b|abbr)[\s>])/g, '$1 $2');
  const body = converter.turndown(spaced).replace(/\n{3,}/g, '\n\n').trim();
  const front = ['---', `title: ${yaml(title)}`, `url: ${url}`, `description: ${yaml(description)}`, '---', ''];
  return `${front.join('\n')}\n${body}\n`;
}

const BLOCK_PAGE_HTML = /^(.*\/partidos\/[a-z0-9-]+)\/bloque\/(\d+)\/index\.html$/;

/**
 * Pack every `<election>/partidos/<party>/bloque/<n>/index.md` into one line-indexed
 * `<election>/partidos/<party>/bloques.json` per party and remove the individual `.md` files.
 * The Cloudflare Worker (`worker/block.ts`) serves each block's exact Markdown on demand.
 * @param {string} folder Path to `dist/`.
 */
export function packBlockMarkdown(folder) {
  /** @type {Map<string, { id: string; mdPath: string; md: string }[]>} */
  const groups = new Map();
  for (const page of pagesIn(folder)) {
    const rel = relative(folder, page).replace(/\\/g, '/');
    const match = BLOCK_PAGE_HTML.exec(rel);
    if (!match) continue;
    const mdPath = join(page, '..', 'index.md');
    if (!existsSync(mdPath)) continue;
    const [, partyRel, id] = match;
    let list = groups.get(partyRel);
    if (!list) {
      list = [];
      groups.set(partyRel, list);
    }
    list.push({ id, mdPath, md: readFileSync(mdPath, 'utf8') });
  }
  let packed = 0;
  for (const [partyRel, entries] of groups) {
    entries.sort((a, b) => Number(a.id) - Number(b.id));
    const lines = entries.map((entry) => `${JSON.stringify(entry.id)}:${JSON.stringify(entry.md)}`);
    writeFileSync(join(folder, partyRel, 'bloques.json'), `{\n${lines.join(',\n')}\n}\n`, 'utf8');
    for (const entry of entries) {
      unlinkSync(entry.mdPath);
      packed++;
    }
  }
  return { bundles: groups.size, packed };
}

/** @returns {import('astro').AstroIntegration} */
export default function markdownPages() {
  /** @type {URL} */
  let site = new URL('http://localhost:4321');
  return {
    name: 'markdown-pages',
    hooks: {
      'astro:config:done': ({ config }) => {
        if (config.site) site = new URL(config.site);
      },
      'astro:server:setup': ({ server }) => {
        server.middlewares.use(async (req, res, next) => {
          if (req.method !== 'GET' && req.method !== 'HEAD') return next();
          if (req.headers['x-markdown-pages-skip']) return next();
          const rawUrl = req.url ?? '/';
          const pathname = rawUrl.split('?')[0];
          if (!pathname.endsWith('/index.md')) return next();

          const origin = `http://${req.headers.host ?? 'localhost:4321'}`;
          try {
            // Let dedicated `.md.ts` endpoints win when one exists for this path.
            const direct = await fetch(`${origin}${pathname}`, {
              headers: { 'x-markdown-pages-skip': '1' },
            });
            if (direct.ok) {
              const body = await direct.text();
              res.statusCode = direct.status;
              res.setHeader('Content-Type', direct.headers.get('content-type') ?? 'text/markdown; charset=utf-8');
              res.end(req.method === 'HEAD' ? '' : body);
              return;
            }

            const htmlPath = pathname.slice(0, -'index.md'.length) || '/';
            const pageRes = await fetch(`${origin}${htmlPath}`);
            if (!pageRes.ok) return next();
            const html = await pageRes.text();
            const md = htmlToMarkdown(html, makeConverter(new URL(origin)));
            if (!md) {
              const target = extractMetaRefreshTarget(html);
              if (target) {
                const targetPath = new URL(target, origin).pathname.replace(/\/$/, '');
                const targetRes = await fetch(`${origin}${targetPath}/index.md`);
                if (targetRes.ok) {
                  const body = await targetRes.text();
                  res.statusCode = 200;
                  res.setHeader('Content-Type', 'text/markdown; charset=utf-8');
                  res.end(req.method === 'HEAD' ? '' : body);
                  return;
                }
              }
              return next();
            }
            if (md === 'missing-main') return next();

            res.statusCode = 200;
            res.setHeader('Content-Type', 'text/markdown; charset=utf-8');
            res.end(req.method === 'HEAD' ? '' : md);
            return;
          } catch {
            return next();
          }
        });
      },
      'astro:build:done': async ({ dir }) => {
        const folder = fileURLToPath(dir);
        const allPages = [...pagesIn(folder)];
        const pending = allPages.filter((page) => !existsSync(join(page, '..', 'index.md')));
        /** @type {string[]} */
        const written = [];
        /** @type {string[]} */
        const failed = [];
        /** @type {{ page: string; target: string }[]} */
        const redirects = [];

        const workerCount = Math.min(Math.max(1, availableParallelism()), pending.length);
        if (workerCount <= 1) {
          const converter = makeConverter(site);
          for (const page of pending) {
            const target = join(page, '..', 'index.md');
            const html = readFileSync(page, 'utf8');
            const md = htmlToMarkdown(html, converter);
            if (!md) {
              const redirectTarget = extractMetaRefreshTarget(html);
              if (redirectTarget) redirects.push({ page, target: redirectTarget });
              continue;
            }
            if (md === 'missing-main') {
              failed.push(page);
              continue;
            }
            // UTF-8 without BOM: the host adds the charset in its headers (`public/comun/_headers`).
            writeFileSync(target, md, 'utf8');
            written.push(page);
          }
        } else {
          // Sort largest files first and assign round-robin so no single worker stalls on multi-MB pages.
          const sized = pending.map((page) => ({ page, size: statSync(page).size })).sort((a, b) => b.size - a.size);
          /** @type {string[][]} */
          const buckets = Array.from({ length: workerCount }, () => []);
          for (let i = 0; i < sized.length; i++) {
            buckets[i % workerCount].push(sized[i].page);
          }
          const workerUrl = new URL('./markdown-pages-worker.mjs', import.meta.url);
          const results = await Promise.all(
            buckets.map(
              (pages) =>
                new Promise((resolve, reject) => {
                  const worker = new Worker(workerUrl, { workerData: { pages, siteHref: site.href } });
                  worker.once('message', resolve);
                  worker.once('error', reject);
                  worker.once('exit', (code) => {
                    if (code !== 0) reject(new Error(`markdown-pages worker exited with code ${code}`));
                  });
                }),
            ),
          );
          for (const result of /** @type {{ written: string[]; failed: string[]; redirects: { page: string; target: string }[] }[]} */ (results)) {
            written.push(...result.written);
            failed.push(...result.failed);
            redirects.push(...result.redirects);
          }
        }

        // Redirect pages (`Astro.redirect`, `astro.config.mjs` redirects, meta-refresh aliases) copy their target's Markdown.
        for (const { page, target: redirectTarget } of redirects) {
          const outFile = join(page, '..', 'index.md');
          if (existsSync(outFile)) continue;
          const targetPath = new URL(redirectTarget, site).pathname.replace(/^\/|\/$/g, '');
          const sourceMd = targetPath ? join(folder, ...targetPath.split('/'), 'index.md') : join(folder, 'index.md');
          if (existsSync(sourceMd)) {
            writeFileSync(outFile, readFileSync(sourceMd, 'utf8'), 'utf8');
            written.push(page);
          }
        }

        if (failed.length) {
          throw new Error(`markdown-pages: estas páginas anuncian Markdown pero no tienen <main>:\n${failed.join('\n')}`);
        }

        const missing = allPages
          .filter((page) => !isInternalTemplate(relative(folder, page).replace(/\\/g, '/')))
          .filter((page) => !existsSync(join(page, '..', 'index.md')));
        if (missing.length) {
          throw new Error(`markdown-pages: estas páginas no tienen archivo index.md:\n${missing.join('\n')}`);
        }

        console.log(`[markdown-pages] ${written.length} páginas convertidas desde el HTML.`);
        const { bundles, packed } = packBlockMarkdown(folder);
        if (packed) {
          console.log(`[markdown-pages] ${packed} bloques empaquetados en ${bundles} archivos bloques.json.`);
        }
      },
    },
  };
}
