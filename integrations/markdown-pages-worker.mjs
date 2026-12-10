// @ts-check
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parentPort, workerData } from 'node:worker_threads';
import { extractMetaRefreshTarget, htmlToMarkdown, makeConverter } from './markdown-pages.mjs';

const { pages, siteHref } = /** @type {{ pages: string[]; siteHref: string }} */ (workerData);
const converter = makeConverter(new URL(siteHref));

/** @type {string[]} */
const written = [];
/** @type {string[]} */
const failed = [];
/** @type {{ page: string; target: string }[]} */
const redirects = [];

for (const page of pages) {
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

parentPort?.postMessage({ written, failed, redirects });
