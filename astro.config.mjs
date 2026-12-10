// @ts-check
import { closeSync, existsSync, openSync, readdirSync, readFileSync, readSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import markdownPages from './integrations/markdown-pages.mjs';
import { parseMeasureData, renderMeasureHtml, renderMeasureMarkdown } from './worker/measure.ts';
import { findMunicipality, MUNICIPALITY_MD, MUNICIPALITY_PAGE, renderMunicipalityHtml, renderMunicipalityMarkdown } from './worker/municipality.ts';

// URL pública del sitio. Se usa en el sitemap, en robots.txt y en las URL canónicas.
// En producción: SITE_URL=https://electosfera.es npm run build (ver «Dominio propio» en el README)
// Se usa `||` y no `??`: una variable vacía (como una variable de GitHub sin definir) no es una URL válida.
const SITE_URL = process.env.SITE_URL || 'http://localhost:4321';
// Ruta base del sitio. En un dominio propio es «/».
const BASE_PATH = process.env.BASE_PATH || '/';

const ELECTION_MODULES_DIR = fileURLToPath(new URL('./src/data/2026/generales/', import.meta.url));
const DEFAULT_MODULES_DIR = fileURLToPath(new URL('./src/data/_por-defecto/', import.meta.url));

/**
 * Resuelve «@eleccion/<módulo>»: primero en `src/data/2026/generales/` y después en `src/data/_por-defecto/`.
 * @type {import('vite').Plugin}
 */
const electionModules = {
  name: 'election-modules',
  enforce: 'pre',
  resolveId(id) {
    if (!id.startsWith('@eleccion/')) return null;
    const name = id.slice('@eleccion/'.length);
    for (const dir of [ELECTION_MODULES_DIR, DEFAULT_MODULES_DIR]) {
      for (const extension of ['', '.ts', '.json']) {
        const file = join(dir, `${name}${extension}`);
        if (existsSync(file) && statSync(file).isFile()) return file;
      }
    }
    return null;
  },
};

const MEASURE_MD_ROUTE = /^(.*)\/partidos\/([a-z0-9-]+)\/medidas\/(\d+)\/index\.md$/;
const MEASURE_PAGE_ROUTE = /^(.*)\/partidos\/([a-z0-9-]+)\/medidas\/(\d+)(\/?)$/;
const LEGACY_PARTY_ROUTE = /^(\/2026\/generales)?\/([a-z0-9-]+)(\/.*)?$/;
const LEGACY_PARTY_IDS = new Set(
  readdirSync(join(ELECTION_MODULES_DIR, 'programas'))
    .filter((name) => name.endsWith('.json'))
    .map((name) => name.slice(0, -'.json'.length)),
);
const HEAD_BUFFER = Buffer.allocUnsafe(8192);
const DIST_DIR = fileURLToPath(new URL('./dist/', import.meta.url));
const BASE_PREFIX_LENGTH = BASE_PATH.replace(/\/$/, '').length;

/** Read only `<head>` of a built HTML file (falling back to full read if `<head>` exceeds 8 KB). */
const readHtmlHead = (/** @type {string} */ file) => {
  const fd = openSync(file, 'r');
  try {
    const bytes = readSync(fd, HEAD_BUFFER, 0, HEAD_BUFFER.length, 0);
    const chunk = HEAD_BUFFER.toString('utf8', 0, bytes);
    const headEnd = chunk.indexOf('</head>');
    if (headEnd !== -1 || bytes < HEAD_BUFFER.length) {
      return headEnd !== -1 ? chunk.slice(0, headEnd + 7) : chunk;
    }
  } finally {
    closeSync(fd);
  }
  return readFileSync(file, 'utf8');
};

/**
 * A built page that the sitemap leaves out, because a search engine must not index it:
 * - it only redirects (`Astro.redirect`): Google reports it as «Página con redirección»;
 * - it says `noindex` (for example, a page with no content yet);
 * - its canonical address is another page (an old id of a party): Google reports it as «Página alternativa».
 */
const isNotIndexablePage = (/** @type {string} */ url) => {
  const pathname = new URL(url).pathname;
  const path = decodeURIComponent(pathname).slice(BASE_PREFIX_LENGTH);
  const file = join(DIST_DIR, path, 'index.html');
  if (!existsSync(file)) return false;
  const html = readHtmlHead(file);
  if (html.includes('http-equiv="refresh"') || /<meta name="robots" content="noindex/.test(html)) return true;
  const canonical = /<link rel="canonical" href="([^"]+)"/.exec(html)?.[1];
  return canonical !== undefined && new URL(canonical, url).pathname !== pathname;
};
const STATIC_MUNICIPAL_SLUGS = new Set(['municipio', 'municipios', 'calendario', 'datos']);

/**
 * Serves `/<election>/<party>/medidas/<n>/`, `/<election>/<party>/medidas/<n>/index.md`,
 * and `/<year>/municipales/<slug>/` during `astro dev`, mirroring the Cloudflare Worker (`worker/index.ts`).
 * @type {import('astro').AstroIntegration}
 */
const workerRoutesDev = {
  name: 'worker-routes-dev',
  hooks: {
    'astro:server:setup': ({ server }) => {
      server.middlewares.use(async (req, res, next) => {
        if ((req.method !== 'GET' && req.method !== 'HEAD') || !req.url) return next();
        try {
          const host = req.headers.host || 'localhost:4321';
          const origin = `http://${host}`;
          const url = new URL(req.url, origin);

          // Redirect legacy party URLs (`/2026/generales/<party>/...` → `/2026/generales/partidos/<party>/...`).
          const legacyPartyMatch = LEGACY_PARTY_ROUTE.exec(url.pathname);
          if (legacyPartyMatch && LEGACY_PARTY_IDS.has(legacyPartyMatch[2])) {
            const [, base = '/2026/generales', party, rest = '/'] = legacyPartyMatch;
            res.statusCode = 301;
            res.setHeader('Location', `${base}/partidos/${party}${rest}${url.search}`);
            res.end();
            return;
          }

          const mdMatch = MEASURE_MD_ROUTE.exec(url.pathname);
          if (mdMatch) {
            const [, base, party, number] = mdMatch;
            const dataRes = await fetch(`${origin}${base}/datos/medidas/${party}.json`);
            if (!dataRes.ok) return next();
            const parsed = parseMeasureData(await dataRes.text(), number);
            if (!parsed) return next();
            const markdown = renderMeasureMarkdown(parsed.header, parsed.row, origin, base);
            res.statusCode = 200;
            res.setHeader('Content-Type', 'text/markdown; charset=utf-8');
            res.end(req.method === 'HEAD' ? undefined : markdown);
            return;
          }

          const pageMatch = MEASURE_PAGE_ROUTE.exec(url.pathname);
          if (pageMatch) {
            const [, base, party, number, slash] = pageMatch;
            if (!slash) {
              res.statusCode = 301;
              res.setHeader('Location', `${url.pathname}/${url.search}`);
              res.end();
              return;
            }
            const [dataRes, templateRes] = await Promise.all([
              fetch(`${origin}${base}/datos/medidas/${party}.json`),
              fetch(`${origin}${base}/datos/medidas/${party}/`),
            ]);
            if (!dataRes.ok || !templateRes.ok) return next();
            const parsed = parseMeasureData(await dataRes.text(), number);
            if (!parsed) return next();
            const html = renderMeasureHtml(await templateRes.text(), parsed.header, parsed.row, origin, base);
            res.statusCode = 200;
            res.setHeader('Content-Type', 'text/html; charset=utf-8');
            res.end(req.method === 'HEAD' ? undefined : html);
            return;
          }

          const townMdMatch = MUNICIPALITY_MD.exec(url.pathname);
          if (townMdMatch) {
            const [, base, slug] = townMdMatch;
            if (!STATIC_MUNICIPAL_SLUGS.has(slug)) {
              const dataRes = await fetch(`${origin}${base}/datos/municipios.json`);
              if (dataRes.ok) {
                const row = findMunicipality(await dataRes.text(), slug);
                if (row) {
                  res.statusCode = 200;
                  res.setHeader('Content-Type', 'text/markdown; charset=utf-8');
                  res.end(req.method === 'HEAD' ? undefined : renderMunicipalityMarkdown(row, origin, base));
                  return;
                }
              }
            }
          }

          // The page of a municipality, after the static pages: the same as the Worker.
          // Skip static routes and check the slug before fetching `/municipio/` to avoid recursive self-fetches.
          const townMatch = MUNICIPALITY_PAGE.exec(url.pathname);
          if (townMatch && townMatch[3]) {
            const [, base, slug] = townMatch;
            if (STATIC_MUNICIPAL_SLUGS.has(slug)) return next();
            const dataRes = await fetch(`${origin}${base}/datos/municipios.json`);
            if (!dataRes.ok) return next();
            const row = findMunicipality(await dataRes.text(), slug);
            if (!row) return next();
            const templateRes = await fetch(`${origin}${base}/municipio/`);
            if (!templateRes.ok) return next();
            res.statusCode = 200;
            res.setHeader('Content-Type', 'text/html; charset=utf-8');
            res.end(req.method === 'HEAD' ? undefined : renderMunicipalityHtml(await templateRes.text(), row, base));
            return;
          }

          return next();
        } catch (error) {
          return next(error);
        }
      });
    },
  },
};

export default defineConfig({
  site: SITE_URL,
  base: BASE_PATH,
  outDir: './dist',
  publicDir: './public',
  trailingSlash: 'ignore',
  redirects: {
    '/2026': '/2026/generales/',
    '/2027': '/',
  },
  vite: {
    // «@eleccion/…»: el módulo de 2026/generales o, si no lo tiene, el de «src/data/_por-defecto/».
    // tsconfig.json repite las dos carpetas para los tipos del editor.
    plugins: [electionModules],
    // «.cache/» guarda las descargas y los resultados intermedios de los scripts: `astro dev` no la vigila.
    server: { watch: { ignored: ['**/.cache/**'] } },
  },
  integrations: [
    workerRoutesDev,
    // Markdown for the AI agents: the pages that are not built from data (see `src/lib/markdown/shared.ts`).
    markdownPages(),
    sitemap({
      // la búsqueda es una herramienta y el sistema de diseño es una página oculta: no se indexan
      // «/sin-siglas/» es la dirección antigua del test: solo redirige a «/tests/sin-siglas/»
      filter: (page) =>
        !page.endsWith('/buscar/') &&
        !page.endsWith('/votacion/') &&
        !page.endsWith('/municipio/') &&
        !page.includes('/design-system') &&
        !page.includes('/datos/medidas/') &&
        // la página de una medida existe para compartirla: duplica el texto de /medidas/ y no se indexa
        !/\/medidas\/\d+\/$/.test(page) &&
        !(page.endsWith('/sin-siglas/') && !page.endsWith('/tests/sin-siglas/')) &&
        !isNotIndexablePage(page),
      changefreq: 'weekly',
      // No `lastmod`: the build date changes on every build, and search engines ignore a date that is always new.
      serialize(item) {
        const base = BASE_PATH.replace(/\/$/, '');
        const ruta = new URL(item.url).pathname.slice(base.length) || '/';
        item.priority =
          ruta === '/' || /^\/\d{4}\/[a-z0-9-]+(?:\/[a-z0-9-]+)?\/$/.test(ruta)
            ? 1
            : /^\/2026\/generales\/partidos\/[^/]+\/$/.test(ruta)
              ? 0.9
              : // Todos los partidos, su historia y las legislaturas del Congreso.
                /^\/(?:partidos|legislaturas)\/(?:[^/]+\/)?$/.test(ruta)
                ? 0.8
                : 0.6;
        return item;
      },
    }),
  ],
});
