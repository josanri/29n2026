/**
 * Titles and descriptions of the built site (`dist/`), as a search engine reads them.
 *
 * - The title of a page of an election names the year of the election: «Debates electorales · 29N 2026». Without
 *   it, the pages of 2015, 2023 and 2026 have the same title, and a search for «debates 2026» does not find them.
 * - No two pages that a search engine indexes have the same title or the same description: they compete.
 * - The title fits in the result (`TITLE_MAX`) and the description too (`DESCRIPTION_MAX`).
 *
 * It reads the last build: run `npm run build` first. Without `dist/` it is skipped. `SEO_DIST` names another
 * folder (a build with `--outDir`).
 */
import { closeSync, existsSync, openSync, readdirSync, readSync } from 'node:fs';
import { join, sep } from 'node:path';
import { describe, expect, it } from 'vitest';
import { DESCRIPTION_MAX } from './seo';
import { TITLE_MAX } from './site';

const DIST = join(process.cwd(), process.env.SEO_DIST ?? 'dist');
const built = existsSync(join(DIST, 'index.html'));

/** The head of a page: the title, the description and the canonical address are in the first bytes. */
const HEAD_BYTES = 16_384;

const readHead = (file: string) => {
  const fd = openSync(file, 'r');
  try {
    const buffer = Buffer.alloc(HEAD_BYTES);
    const length = readSync(fd, buffer, 0, HEAD_BYTES, 0);
    const text = buffer.subarray(0, length).toString('utf8');
    const end = text.indexOf('</head>');
    return end === -1 ? text : text.slice(0, end);
  } finally {
    closeSync(fd);
  }
};

const decode = (text: string) =>
  text
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&');

interface BuiltPage {
  /** «/2026/generales/debates/». */
  path: string;
  title: string;
  description: string;
}

/** The pages that a search engine indexes: no `noindex`, no redirect, and the canonical address is the page. */
const indexablePages = (): BuiltPage[] => {
  const pages: BuiltPage[] = [];
  const walk = (dir: string) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const path = join(dir, entry.name);
      if (entry.isDirectory()) walk(path);
      else if (entry.name === 'index.html') {
        const head = readHead(path);
        if (/<meta name="robots" content="noindex/.test(head) || head.includes('http-equiv="refresh"')) continue;
        const pagePath = `${path.slice(DIST.length, -'index.html'.length).split(sep).join('/')}`;
        const canonical = /<link rel="canonical" href="([^"]+)"/.exec(head)?.[1];
        if (canonical && decodeURIComponent(new URL(canonical).pathname) !== pagePath) continue;
        pages.push({
          path: pagePath,
          title: decode(/<title>([^<]*)<\/title>/.exec(head)?.[1] ?? ''),
          description: decode(/<meta name="description" content="([^"]*)"/.exec(head)?.[1] ?? ''),
        });
      }
    }
  };
  walk(DIST);
  return pages;
};

/** The year of the election of a page, from its folder: «/2026/generales/…», «/repeticiones/2019/generales/…». */
const electionYear = (path: string) => /^\/(?:repeticiones\/)?(\d{4})\//.exec(path)?.[1];

/** The values that more than one page has, with the first pages that have them. */
const repeated = (pages: readonly BuiltPage[], key: 'title' | 'description') => {
  const byValue = new Map<string, string[]>();
  for (const page of pages) byValue.set(page[key], [...(byValue.get(page[key]) ?? []), page.path]);
  return [...byValue].filter(([, paths]) => paths.length > 1).map(([value, paths]) => `${value} (${paths.length}): ${paths.slice(0, 3).join(' ')}`);
};

describe.skipIf(!built)('titles and descriptions of the build', () => {
  const pages = built ? indexablePages() : [];

  it('reads the pages of the build', () => {
    expect(pages.length).toBeGreaterThan(100);
  });

  it('names the year of the election in the title of each page of an election', () => {
    const missing = pages
      .filter((page) => {
        const year = electionYear(page.path);
        return year !== undefined && !page.title.includes(year);
      })
      .map((page) => `${page.path}: ${page.title}`);
    expect(missing).toEqual([]);
  });

  it('gives each page its own title', () => {
    expect(repeated(pages, 'title')).toEqual([]);
  });

  it('gives each page its own description', () => {
    expect(repeated(pages, 'description')).toEqual([]);
  });

  it('keeps titles and descriptions short enough to show whole', () => {
    const long = pages
      .filter((page) => page.title.length > TITLE_MAX || page.description.length > DESCRIPTION_MAX)
      .map((page) => `${page.path}: ${page.title.length} / ${page.description.length}`);
    expect(long).toEqual([]);
  });

  it('gives each page a title and a description', () => {
    expect(pages.filter((page) => !page.title || !page.description).map((page) => page.path)).toEqual([]);
  });
});
