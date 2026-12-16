/**
 * Structured data (JSON-LD) of the site, for search engines.
 *
 * Google reads `WebSite.name` to choose the site name in the results, and `Organization` to know that
 * «Electosfera» is a brand and not a typo of «electrosfera». `sameAs` joins the site to its accounts on social
 * networks, which are also sources of the AI Overviews.
 *
 * Both `WebSite.url` and `Organization.url` use the root of the domain (`https://electosfera.es/`), even when an
 * election lives under a base path (`/2026/generales/`): Google Search only supports site names at the domain level,
 * and the organization represents the brand across all elections.
 * See https://developers.google.com/search/docs/appearance/site-names and
 * https://developers.google.com/search/docs/appearance/structured-data/organization
 */
import { DEFAULT_DESCRIPTION, SITE_ALTERNATE_NAMES, SITE_NAME, SOCIAL_ACCOUNTS } from '@/lib/site';
import { routes, routesFor } from '@/lib/routes';

export interface BreadcrumbItem {
  name: string;
  path?: string;
}

/** The graph of the home page: the site and the organization that publishes it. */
export function siteStructuredData(site: URL): Record<string, unknown> {
  const rootUrl = new URL('/', site).href;
  const organizationId = `${rootUrl}#organization`;
  return {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'WebSite',
        '@id': `${rootUrl}#website`,
        name: SITE_NAME,
        alternateName: SITE_ALTERNATE_NAMES,
        url: rootUrl,
        description: DEFAULT_DESCRIPTION,
        inLanguage: 'es-ES',
        publisher: { '@id': organizationId },
      },
      {
        '@type': 'Organization',
        '@id': organizationId,
        name: SITE_NAME,
        alternateName: SITE_ALTERNATE_NAMES,
        url: rootUrl,
        // A square picture of at least 112 × 112 px that Google can index (not an SVG).
        logo: {
          '@type': 'ImageObject',
          url: new URL(routes.rootAsset('/favicon-192.png'), site).href,
          width: 192,
          height: 192,
        },
        sameAs: SOCIAL_ACCOUNTS.map((account) => account.url),
      },
    ],
  };
}

/** Breadcrumb trail (`BreadcrumbList`) for interior pages. The last item can omit `path` (the current page). */
export function breadcrumbStructuredData(site: URL, items: readonly BreadcrumbItem[]): Record<string, unknown> {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((item, index) => ({
      '@type': 'ListItem',
      position: index + 1,
      name: item.name,
      ...(item.path ? { item: new URL(item.path, site).href } : {}),
    })),
  };
}

/**
 * The breadcrumb trail of a page of an election: «Electosfera › Elecciones generales 2026 › Debates › …». On a
 * computer, Google shows it above the title instead of the folders of the address («› generales › debates»), which
 * do not say the year. `items` are the steps after the home page of the election.
 */
export function electionBreadcrumbs(
  site: URL,
  election: { id: string; name: string; year: number },
  items: readonly BreadcrumbItem[],
): Record<string, unknown> {
  const electionName = election.name.includes(String(election.year)) ? election.name : `${election.name} ${election.year}`;
  return breadcrumbStructuredData(site, [
    { name: SITE_NAME, path: routes.rootAsset('/') },
    { name: electionName, path: routesFor(election.id).home() },
    ...items,
  ]);
}

/** The JSON for a `<script type="application/ld+json">`. `<` is escaped so the text cannot close the script. */
export function jsonLdText(data: Record<string, unknown>): string {
  return JSON.stringify(data).replace(/</g, '\\u003c');
}

/** The license of the data of the Ministerio del Interior (Infoelectoral), as its legal notice says. */
export const INFOELECTORAL_LICENSE = 'https://creativecommons.org/licenses/by/4.0/';

/** The Congreso de los Diputados has no standard license: its legal notice states its own conditions of reuse. */
export const CONGRESO_LICENSE = 'https://www.congreso.es/es/cem/aviso-legal';

/** The conditions of reuse of the documents of the BOE, in its legal notice. They are not a Creative Commons license. */
export const BOE_LICENSE = 'https://www.boe.es/informacion/aviso_legal';

export interface ResultsDatasetInput {
  /** «Resultados de las elecciones generales del 23 de julio de 2023». */
  name: string;
  description: string;
  /** The path of the page. */
  path: string;
  /** Day of the vote, ISO format. */
  date: string;
  /** The territory: «España», «Andalucía». */
  place: string;
  source: { name: string; url?: string };
  /**
   * The license of the data, only when the source states one (`INFOELECTORAL_LICENSE` for the data of the
   * Ministerio del Interior). Without it the page gives no license.
   */
  license?: string;
  /** The last change of the data (ISO). */
  updatedAt?: string;
  /** The files with the data, from the site. */
  files?: readonly { path: string; format: string }[];
}

/**
 * A `Dataset` for a results page: Google Dataset Search and the AI assistants read in it the source, the license and
 * the date of the data. https://developers.google.com/search/docs/appearance/structured-data/dataset
 */
export function resultsDatasetStructuredData(site: URL, input: ResultsDatasetInput): Record<string, unknown> {
  return {
    '@context': 'https://schema.org',
    '@type': 'Dataset',
    name: input.name,
    description: input.description,
    url: new URL(input.path, site).href,
    inLanguage: 'es-ES',
    isAccessibleForFree: true,
    ...(input.license ? { license: input.license } : {}),
    temporalCoverage: input.date,
    spatialCoverage: { '@type': 'Place', name: input.place },
    creator: { '@type': 'Organization', name: input.source.name, ...(input.source.url ? { url: input.source.url } : {}) },
    publisher: { '@type': 'Organization', name: SITE_NAME, url: new URL('/', site).href },
    ...(input.updatedAt ? { dateModified: input.updatedAt } : {}),
    ...(input.files?.length
      ? {
          distribution: input.files.map((file) => ({
            '@type': 'DataDownload',
            encodingFormat: file.format,
            contentUrl: new URL(file.path, site).href,
          })),
        }
      : {}),
  };
}

/** Several JSON-LD objects in one script: a `@graph`. */
export function structuredDataGraph(...items: readonly Record<string, unknown>[]): Record<string, unknown> {
  return { '@context': 'https://schema.org', '@graph': items.map(({ '@context': _context, ...item }) => item) };
}
