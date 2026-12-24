import type { APIRoute } from 'astro';
import { routes } from '@/lib/routes';

// Crawlers that used most of the daily quota of the Worker. Meta and Amazon lose mainly the addresses that run the Worker
// (one measure, one municipality, the preview cards): the pages with their lists and results stay open.
const CRAWLER_RULES = [
  'User-agent: ElevenlabsCrawler',
  'User-agent: MJ12bot',
  'User-agent: SemrushBot',
  'Disallow: /',
  '',
  'User-agent: meta-webindexer',
  'User-agent: Amzn-SearchBot',
  'User-agent: MirendilBot',
  'User-agent: ShapBot',
  'Disallow: /*/municipales/',
  'Allow: /*/municipales/$',
  'Allow: /*/municipales/index.md',
  'Allow: /*/municipales/resultados/',
  'Allow: /*/municipales/calendario',
  'Allow: /*/municipales/municipios/',
  'Disallow: /*/medidas/*/',
  'Disallow: /*/og/tarjetas/',
  '',
];

// robots.txt is generated at build time: it points to the sitemap using the `site` URL and the base path.
export const GET: APIRoute = ({ site }) => {
  const sitemapUrl = new URL(routes.rootAsset('/sitemap-index.xml'), site).href;
  const body = [...CRAWLER_RULES, 'User-agent: *', 'Allow: /', '', `Sitemap: ${sitemapUrl}`, ''].join('\n');
  return new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
