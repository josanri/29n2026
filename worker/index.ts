/**
 * The Worker of the site. Cloudflare serves the static site (`dist/`) first; this script runs only for the
 * addresses that are not static files:
 *   /og/tarjetas/<party>.png            the link-preview card of a party
 *   /og/tarjetas/<party>/<n>.png        the link-preview card of one measure
 *   /<party>/medidas/<n>/               the share page of one measure (HTML)
 *   /<party>/medidas/<n>/index.md       the Markdown version of one measure, for AI agents
 *   /<…>/municipales/<slug>/            the page of one municipality (HTML)
 * Any other address goes back to the static files (and their 404 page).
 *
 * WhatsApp shows a small square cut from the middle of a wide image, which cuts the text. Its app downloads the image
 * with its own User-Agent («WhatsApp/2.24…»), so for WhatsApp the same address gives a square card (`drawSquareCard`).
 * `?formato=cuadrada` gives the square card to any browser, to look at it.
 *
 * The free plan gives 10 ms of CPU per request. A card takes 1 to 3 ms and a measure page takes under 1 ms:
 * - the letters come already drawn (`og/atlas.bin`, made by `scripts/og_atlas.py`);
 * - the PNG has a palette and its own compressor for runs of one color (`og/png.ts`);
 * - the data is one line of `/og/datos/<party>.json` or `/datos/medidas/<party>.json`, read from the static files
 *   (waiting is not CPU time);
 * - the code is compiled when the isolate starts (`warmUp`), which is startup time (limit 1 s), not request time;
 * - each response is kept in the cache of Cloudflare, so most requests compute nothing.
 * `node scripts/og_card_bench.ts --all` measures the time of every card.
 */
import atlasData from './og/atlas.bin';
import { loadAtlas } from './og/atlas.ts';
import { measureCardPng, partyCardPng, squareMeasureCardPng, squarePartyCardPng, warmUp, type PartyCard } from './og/card.ts';
import { BLOCK_MD, parseBlockMarkdown } from './block.ts';
import { parseMeasureData, renderMeasureHtml, renderMeasureMarkdown } from './measure.ts';
import {
  findArchiveArea,
  findMunicipality,
  historicalMunicipalMeta,
  MUNICIPALITY_MD,
  MUNICIPALITY_PAGE,
  renderHistoricalMunicipalityHtml,
  renderHistoricalMunicipalityMarkdown,
  renderMunicipalityHtml,
  renderMunicipalityMarkdown,
} from './municipality.ts';

interface Env {
  ASSETS: { fetch: (request: Request | string) => Promise<Response> };
}
interface Context {
  waitUntil: (promise: Promise<unknown>) => void;
}

const atlas = loadAtlas(atlasData);
warmUp(atlas);

const CARD = /^(.*)\/og\/tarjetas\/([a-z0-9-]+)(?:\/(\d+))?\.png$/;
const STATIC_SQUARE_OG: Record<string, string> = {
  '/og/portada.png': '/og/portada-cuadrada.png',
  '/og/23m-2027.png': '/og/23m-2027-cuadrada.png',
};
const MEASURE_MD = /^(.*)\/partidos\/([a-z0-9-]+)\/medidas\/(\d+)\/index\.md$/;
const MEASURE_PAGE = /^(.*)\/partidos\/([a-z0-9-]+)\/medidas\/(\d+)(\/?)$/;
const LEGACY_PARTY = /^(\/2026\/generales)?\/([a-z0-9-]+)(\/.*)?$/;

const notFound = () => new Response('No existe esa tarjeta.', { status: 404, headers: { 'Cache-Control': 'public, max-age=300' } });

async function drawCard(request: Request, env: Env, base: string, party: string, number: string | undefined, square: boolean) {
  const data = await env.ASSETS.fetch(new URL(`${base}/og/datos/${party}.json`, request.url).href);
  if (!data.ok) return notFound();
  const text = await data.text();
  // «[», then one value per line, each but the last followed by a comma: the party first, then the measures.
  const line = (start: number) => text.slice(start, text.indexOf('\n', start)).replace(/,$/, '');
  const card = JSON.parse(line(2)) as PartyCard;
  let png: Uint8Array;
  if (number === undefined) {
    png = (square ? squarePartyCardPng : partyCardPng)(atlas, card);
  } else {
    // Only the line of this measure is parsed.
    const start = text.indexOf(`\n[${number},`);
    if (start < 0) return notFound();
    const [n, title, excerpt, page] = JSON.parse(line(start + 1)) as [number, string, string, number];
    png = (square ? squareMeasureCardPng : measureCardPng)(atlas, { ...card, number: n, title, excerpt, page: page || undefined });
  }
  return new Response(png as Uint8Array<ArrayBuffer>, {
    headers: {
      'Content-Type': 'image/png',
      // The address carries the version of the data (`?v=`): a new card always has a new address.
      'Cache-Control': new URL(request.url).searchParams.has('v') ? 'public, max-age=31536000, immutable' : 'public, max-age=3600',
      'X-Content-Type-Options': 'nosniff',
    },
  });
}

async function serveBlockMarkdown(request: Request, env: Env, partyBase: string, blockId: string): Promise<Response> {
  const dataRes = await env.ASSETS.fetch(new URL(`${partyBase}/bloques.json`, request.url).href);
  if (!dataRes.ok) return env.ASSETS.fetch(request);
  const markdown = parseBlockMarkdown(await dataRes.text(), blockId);
  if (markdown === null) return env.ASSETS.fetch(request);
  return new Response(markdown, {
    headers: {
      'Content-Type': 'text/markdown; charset=utf-8',
      'Cache-Control': 'public, max-age=3600',
      'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'strict-origin-when-cross-origin',
    },
  });
}

async function serveMeasureMarkdown(request: Request, env: Env, base: string, party: string, number: string): Promise<Response> {
  const dataRes = await env.ASSETS.fetch(new URL(`${base}/datos/medidas/${party}.json`, request.url).href);
  if (!dataRes.ok) return env.ASSETS.fetch(request);
  const parsed = parseMeasureData(await dataRes.text(), number);
  if (!parsed) return env.ASSETS.fetch(request);
  const markdown = renderMeasureMarkdown(parsed.header, parsed.row, new URL(request.url).origin, base);
  return new Response(markdown, {
    headers: {
      'Content-Type': 'text/markdown; charset=utf-8',
      'Cache-Control': 'public, max-age=3600',
      'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'strict-origin-when-cross-origin',
    },
  });
}

async function serveMeasureHtml(request: Request, env: Env, base: string, party: string, number: string): Promise<Response> {
  const [dataRes, templateRes] = await Promise.all([
    env.ASSETS.fetch(new URL(`${base}/datos/medidas/${party}.json`, request.url).href),
    env.ASSETS.fetch(new URL(`${base}/datos/medidas/${party}/`, request.url).href),
  ]);
  if (!dataRes.ok || !templateRes.ok) return env.ASSETS.fetch(request);
  const parsed = parseMeasureData(await dataRes.text(), number);
  if (!parsed) return env.ASSETS.fetch(request);
  const html = renderMeasureHtml(
    await templateRes.text(),
    parsed.header,
    parsed.row,
    new URL(request.url).origin,
    base,
    `${base}:${party}`,
  );
  return new Response(html, {
    headers: {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': 'public, max-age=3600',
      'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'strict-origin-when-cross-origin',
    },
  });
}

async function serveMunicipality(request: Request, env: Env, base: string, slug: string): Promise<Response> {
  const historical = historicalMunicipalMeta(base);
  if (historical) {
    const [dataRes, templateRes] = await Promise.all([
      env.ASSETS.fetch(new URL('/2027/municipales/datos/municipios.json', request.url).href),
      env.ASSETS.fetch(new URL(`${base}/municipio/`, request.url).href),
    ]);
    if (!dataRes.ok || !templateRes.ok) return env.ASSETS.fetch(request);
    const row = findMunicipality(await dataRes.text(), slug);
    if (!row) return env.ASSETS.fetch(request);
    const provCode = row[1].slice(0, 2);
    const provRes = await env.ASSETS.fetch(new URL(`/archivo/municipales/${historical.ym}/municipios/${provCode}.json`, request.url).href);
    if (!provRes.ok) return env.ASSETS.fetch(request);
    const area = findArchiveArea(await provRes.text(), row[1]);
    if (!area) return env.ASSETS.fetch(request);
    return new Response(renderHistoricalMunicipalityHtml(await templateRes.text(), row, area, base), {
      headers: {
        'Content-Type': 'text/html; charset=utf-8',
        'Cache-Control': 'public, max-age=3600',
        'X-Content-Type-Options': 'nosniff',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
      },
    });
  }
  const [dataRes, templateRes] = await Promise.all([
    env.ASSETS.fetch(new URL(`${base}/datos/municipios.json`, request.url).href),
    env.ASSETS.fetch(new URL(`${base}/municipio/`, request.url).href),
  ]);
  if (!dataRes.ok || !templateRes.ok) return env.ASSETS.fetch(request);
  const row = findMunicipality(await dataRes.text(), slug);
  if (!row) return env.ASSETS.fetch(request);
  return new Response(renderMunicipalityHtml(await templateRes.text(), row, base), {
    headers: {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': 'public, max-age=3600',
      'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'strict-origin-when-cross-origin',
    },
  });
}

async function serveMunicipalityMarkdown(request: Request, env: Env, base: string, slug: string): Promise<Response> {
  const historical = historicalMunicipalMeta(base);
  if (historical) {
    const dataRes = await env.ASSETS.fetch(new URL('/2027/municipales/datos/municipios.json', request.url).href);
    if (!dataRes.ok) return env.ASSETS.fetch(request);
    const row = findMunicipality(await dataRes.text(), slug);
    if (!row) return env.ASSETS.fetch(request);
    const provCode = row[1].slice(0, 2);
    const provRes = await env.ASSETS.fetch(new URL(`/archivo/municipales/${historical.ym}/municipios/${provCode}.json`, request.url).href);
    if (!provRes.ok) return env.ASSETS.fetch(request);
    const area = findArchiveArea(await provRes.text(), row[1]);
    if (!area) return env.ASSETS.fetch(request);
    return new Response(renderHistoricalMunicipalityMarkdown(row, area, historical, new URL(request.url).origin, base), {
      headers: {
        'Content-Type': 'text/markdown; charset=utf-8',
        'Cache-Control': 'public, max-age=3600',
        'X-Content-Type-Options': 'nosniff',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
      },
    });
  }
  const dataRes = await env.ASSETS.fetch(new URL(`${base}/datos/municipios.json`, request.url).href);
  if (!dataRes.ok) return env.ASSETS.fetch(request);
  const row = findMunicipality(await dataRes.text(), slug);
  if (!row) return env.ASSETS.fetch(request);
  return new Response(renderMunicipalityMarkdown(row, new URL(request.url).origin, base), {
    headers: {
      'Content-Type': 'text/markdown; charset=utf-8',
      'Cache-Control': 'public, max-age=3600',
      'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'strict-origin-when-cross-origin',
    },
  });
}

async function cachedResponse(
  cacheKey: Request,
  context: Context,
  produce: () => Promise<Response>,
): Promise<Response> {
  const cache = (caches as unknown as { default: Cache }).default;
  let response = await cache.match(cacheKey);
  if (!response) {
    response = await produce();
    if (response.ok) context.waitUntil(cache.put(cacheKey, response.clone()));
  }
  return response;
}

/**
 * A page that does not exist gets the 404 page of the site (`src/pages/404.astro`), with links to the elections and
 * the parties, and the status 404. Without it, Cloudflare gives an empty 404.
 * `assets.not_found_handling: "404-page"` in wrangler.jsonc would do the same, but then a browser that opens a page
 * that is not a file does not run this Worker (compatibility date after 2025-04-01): the pages of the measures and
 * of the municipalities, and the redirects, stop.
 */
async function withNotFoundPage(request: Request, env: Env, response: Response): Promise<Response> {
  if (response.status !== 404 || !(request.headers.get('Accept') ?? '').includes('text/html')) return response;
  const page = await env.ASSETS.fetch(new URL('/404.html', request.url).href);
  if (!page.ok) return response;
  return new Response(request.method === 'HEAD' ? null : page.body, {
    status: 404,
    headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'public, max-age=300' },
  });
}

export default {
  async fetch(request: Request, env: Env, context: Context): Promise<Response> {
    if (request.method !== 'GET' && request.method !== 'HEAD') return env.ASSETS.fetch(request);
    return withNotFoundPage(request, env, await route(request, env, context));
  },
};

async function route(request: Request, env: Env, context: Context): Promise<Response> {
  const url = new URL(request.url);

  const squareAsset = STATIC_SQUARE_OG[url.pathname];
  if (squareAsset) {
    const square = url.searchParams.get('formato') === 'cuadrada' || /WhatsApp/i.test(request.headers.get('User-Agent') ?? '');
    const target = square ? new URL(squareAsset, url.origin).href : request;
    const asset = await env.ASSETS.fetch(target);
    const response = new Response(asset.body, asset);
    response.headers.set('Vary', 'User-Agent');
    return response;
  }

  const cardMatch = CARD.exec(url.pathname);
  if (cardMatch) {
    const [, base, party, number] = cardMatch;
    const square = url.searchParams.get('formato') === 'cuadrada' || /WhatsApp/i.test(request.headers.get('User-Agent') ?? '');

    // One cache entry per card, version and shape; any other query is ignored.
    const version = (url.searchParams.get('v') ?? '').replace(/[^a-z0-9]/g, '').slice(0, 16);
    const query = [version && `v=${version}`, square && 'formato=cuadrada'].filter(Boolean).join('&');
    const key = new Request(`${url.origin}${url.pathname}${query ? `?${query}` : ''}`);
    const cached = await cachedResponse(key, context, () => drawCard(request, env, base, party, number, square));
    // The same address gives another image to WhatsApp: a cache between the two must keep them apart.
    const response = new Response(cached.body, cached);
    response.headers.set('Vary', 'User-Agent');
    return response;
  }

  const blockMdMatch = BLOCK_MD.exec(url.pathname);
  if (blockMdMatch) {
    const [, partyBase, blockId] = blockMdMatch;
    const key = new Request(`${url.origin}${url.pathname}`);
    return cachedResponse(key, context, () => serveBlockMarkdown(request, env, partyBase, blockId));
  }

  const mdMatch = MEASURE_MD.exec(url.pathname);
  if (mdMatch) {
    const [, base, party, number] = mdMatch;
    const key = new Request(`${url.origin}${url.pathname}`);
    return cachedResponse(key, context, () => serveMeasureMarkdown(request, env, base, party, number));
  }

  const pageMatch = MEASURE_PAGE.exec(url.pathname);
  if (pageMatch) {
    const [, base, party, number, slash] = pageMatch;
    if (!slash) {
      return Response.redirect(`${url.origin}${url.pathname}/${url.search}`, 301);
    }
    const key = new Request(`${url.origin}${url.pathname}`);
    return cachedResponse(key, context, () => serveMeasureHtml(request, env, base, party, number));
  }

  const townMdMatch = MUNICIPALITY_MD.exec(url.pathname);
  if (townMdMatch) {
    const [, base, slug] = townMdMatch;
    const key = new Request(`${url.origin}${url.pathname}`);
    return cachedResponse(key, context, () => serveMunicipalityMarkdown(request, env, base, slug));
  }

  // Last: a static file (a page of the site) has the same form, and the Worker runs only when no file matches.
  const townMatch = MUNICIPALITY_PAGE.exec(url.pathname);
  if (townMatch) {
    const [, base, slug, slash] = townMatch;
    if (!slash) return Response.redirect(`${url.origin}${url.pathname}/${url.search}`, 301);
    const key = new Request(`${url.origin}${url.pathname}`);
    return cachedResponse(key, context, () => serveMunicipality(request, env, base, slug));
  }

  // Legacy party URLs (`/<party>/...` and `/2026/generales/<party>/...` → `/2026/generales/partidos/<party>/...`, 301).
  const legacyMatch = LEGACY_PARTY.exec(url.pathname);
  if (legacyMatch && legacyMatch[2] !== 'partidos') {
    const [, base = '/2026/generales', party, rest = '/'] = legacyMatch;
    const probe = await env.ASSETS.fetch(new URL(`${base}/partidos/${party}/`, request.url).href);
    if (probe.ok) {
      return Response.redirect(`${url.origin}${base}/partidos/${party}${rest}${url.search}`, 301);
    }
  }

  return env.ASSETS.fetch(request);
}
