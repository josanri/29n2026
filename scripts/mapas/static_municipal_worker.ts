/**
 * Prototype: writes the municipality pages of one past municipal election as static files, for a separate
 * assets-only Worker. It does not deploy.
 *
 *   node scripts/static_municipal_worker.ts [year] [--dist=<folder>] [--out=<folder>] [--force]
 *
 * It reads the built site (`dist/`) and writes the pages with the render functions of the Worker
 * (`worker/municipality.ts`). A hash of the inputs is stored with the pages: with an equal hash, nothing is
 * written. The hash does not include the content hashes of the `/_astro/` file names, so a change of style alone
 * does not rebuild old elections. Their old `/_astro/` files go to `<out>/asset-store/`, for the main site to keep.
 */
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { copyFile, cp, mkdir, rm, writeFile } from 'node:fs/promises';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  findArchiveArea,
  historicalMunicipalMeta,
  renderHistoricalMunicipalityHtml,
  renderHistoricalMunicipalityMarkdown,
  type MunicipalityRow,
} from '../../worker/municipality.ts';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const FREE_PLAN_FILES = 20_000;
const PARALLEL_WRITES = 64;

const args = process.argv.slice(2);
const option = (name: string) => args.find((arg) => arg.startsWith(`--${name}=`))?.slice(name.length + 3);
const year = args.find((arg) => /^\d{4}$/.test(arg)) ?? '2023';
const dist = option('dist') ?? join(ROOT, 'dist');
const out = option('out') ?? join(ROOT, '.cache', 'workers');
const origin = new URL(process.env.SITE_URL || 'http://localhost:4321').origin;

const base = `/${year}/municipales`;
const meta = historicalMunicipalMeta(base);
if (!meta) throw new Error(`No past municipal election for ${year}.`);

const started = performance.now();
const read = (path: string) => readFileSync(join(dist, path), 'utf8');
const template = read(`${base}/municipio/index.html`);
const towns = read('2027/municipales/datos/municipios.json');
const archiveFolder = `archivo/municipales/${meta.ym}/municipios`;
const provinces = new Map(
  readdirSync(join(dist, archiveFolder))
    .sort()
    .map((name) => [basename(name, '.json'), read(`${archiveFolder}/${name}`)]),
);

const ASSET_HASH = /(\/_astro\/[^"'\s()?#]*)\.[A-Za-z0-9_-]{8}(\.[a-z0-9]+)/g;
const hash = createHash('sha256');
for (const input of [
  origin,
  template.replace(ASSET_HASH, '$1$2'),
  towns,
  ...[...provinces].flat(),
  readFileSync(join(ROOT, 'worker', 'municipality.ts'), 'utf8').replace(/\r\n/g, '\n'),
  readFileSync(fileURLToPath(import.meta.url), 'utf8').replace(/\r\n/g, '\n'),
]) {
  // The length keeps two different lists of inputs from giving the same stream.
  hash.update(`${input.length}:`).update(input);
}
const digest = hash.digest('hex');

const folder = join(out, `municipales-${year}`);
const site = join(folder, 'site');
const hashFile = join(site, base, '_inputs-hash.txt');
const seconds = (from: number) => ((performance.now() - from) / 1000).toFixed(2);

if (!args.includes('--force') && existsSync(hashFile) && readFileSync(hashFile, 'utf8').trim() === digest) {
  console.log(`${year}: inputs unchanged, skipped (${seconds(started)} s).`);
  process.exit(0);
}

await rm(folder, { recursive: true, force: true });
// The pages that Astro already builds under this route (index, results and the template).
await cp(join(dist, base), join(site, base), { recursive: true });
let files = readdirSync(join(site, base), { recursive: true, withFileTypes: true }).filter((entry) => entry.isFile()).length;

const rendering = performance.now();
const rows = towns
  .split('\n')
  .filter((line) => line.startsWith('["'))
  .map((line) => JSON.parse(line.replace(/,$/, '')) as MunicipalityRow);
let pages = 0;
let withoutData = 0;
let pending: Promise<void>[] = [];
for (const row of rows) {
  const [slug, code] = row;
  const province = provinces.get(code.slice(0, 2));
  const area = province ? findArchiveArea(province, code) : null;
  if (!area) {
    withoutData += 1;
    continue;
  }
  const target = join(site, base, slug);
  // A page of the site wins over a municipality with the same address, as in the Worker.
  if (existsSync(target)) throw new Error(`The municipality «${slug}» has the address of a page of the site.`);
  const html = renderHistoricalMunicipalityHtml(template, row, area, base);
  const markdown = renderHistoricalMunicipalityMarkdown(row, area, meta, origin, base);
  pending.push(
    mkdir(target, { recursive: true }).then(async () => {
      await Promise.all([writeFile(join(target, 'index.html'), html), writeFile(join(target, 'index.md'), markdown)]);
    }),
  );
  pages += 1;
  files += 2;
  if (pending.length >= PARALLEL_WRITES) {
    await Promise.all(pending);
    pending = [];
  }
}
await Promise.all(pending);

const assets = [...new Set([...template.matchAll(/\/_astro\/[^"'\s()?#]+/g)].map((match) => match[0]))];
await mkdir(join(out, 'asset-store', '_astro'), { recursive: true });
await Promise.all(assets.map((asset) => copyFile(join(dist, asset), join(out, 'asset-store', asset))));

// `_headers` applies to each Worker separately.
if (existsSync(join(dist, '_headers'))) {
  await copyFile(join(dist, '_headers'), join(site, '_headers'));
}
await writeFile(hashFile, `${digest}\n`);
files += 1;
await writeFile(
  join(folder, 'wrangler.jsonc'),
  `${JSON.stringify(
    {
      name: `electosfera-municipales-${year}`,
      compatibility_date: '2026-11-12',
      assets: { directory: './site' },
      routes: [{ pattern: `electosfera.es${base}/*`, zone_name: 'electosfera.es' }],
      workers_dev: false,
      preview_urls: false,
    },
    null,
    2,
  )}\n`,
);

if (files > FREE_PLAN_FILES) throw new Error(`${files} files: more than the ${FREE_PLAN_FILES} of the free plan.`);
console.log(
  `${year}: ${pages} municipalities (${withoutData} without data), ${files} files, ${assets.length} shared assets. ` +
    `Written in ${seconds(rendering)} s, total ${seconds(started)} s.`,
);
