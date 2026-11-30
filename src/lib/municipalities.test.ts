import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import {
  findMunicipality,
  MUNICIPALITY_MD,
  MUNICIPALITY_PAGE,
  renderMunicipalityHtml,
  renderMunicipalityMarkdown,
} from '../../worker/municipality';

type Row = [code: string, name: string, slug: string, population: number, councillors: number];
const file = JSON.parse(readFileSync('src/data/2027/municipales/municipios.json', 'utf8')) as { municipios: Row[] };
const towns = file.municipios;

/** LOREG, art. 179.1: the same rule as `scripts/municipios_ine.py`. */
const councillors = (population: number) => {
  const steps: [number, number][] = [[100, 3], [250, 5], [1000, 7], [2000, 9], [5000, 11], [10000, 13], [20000, 17], [50000, 21], [100000, 25]];
  for (const [limit, seats] of steps) if (population <= limit) return seats;
  const seats = 25 + Math.ceil((population - 100000) / 100000);
  return seats % 2 === 0 ? seats + 1 : seats;
};

describe('municipios.json', () => {
  it('has every municipality once, with a unique slug', () => {
    expect(towns.length).toBeGreaterThan(8000);
    expect(new Set(towns.map((town) => town[0])).size).toBe(towns.length);
    expect(new Set(towns.map((town) => town[2])).size).toBe(towns.length);
  });

  it('gives each municipality the councillors of the LOREG', () => {
    for (const [, name, , population, seats] of towns) expect([name, seats]).toEqual([name, councillors(population)]);
  });

  it('gives no municipality the address of a page of the site', () => {
    // The static pages win over the Worker: a municipality with one of these slugs would have no page.
    const pages = new Set(['_astro', ...readdirSync('src/pages/2027/municipales').map((name) => name.replace(/\..*$/, ''))]);
    expect(towns.filter((town) => pages.has(town[2])).map((town) => town[2])).toEqual([]);
  });
});

describe('the page of a municipality', () => {
  const data = '[\n{"fecha":"2025-01-01"},\n["moya-cuenca","16135","Moya","Cuenca","cuenca",133,5],\n["moya-las-palmas","35013","Moya","Las Palmas","las-palmas",8007,13,[["PP",9,"#1d84ce"],["PSOE",4,"#e30613"]]]\n]\n';
  const template =
    '<link rel="canonical" href="https://electosfera.es/2027/municipales/municipio/"><meta name="robots" content="noindex, follow">' +
    '<h1>%%NOMBRE%%</h1><a href="/2027/municipales/municipios/%%PROVINCIA_SLUG%%/">%%PROVINCIA%%</a>' +
    '<dd>%%CONCEJALES%%</dd><dd>%%MAYORIA%%</dd><dd>%%POBLACION%%</dd><div data-council-2023="%%CONCEJALES_2023%%"></div>';

  it('matches only the address of a municipal election', () => {
    expect(MUNICIPALITY_PAGE.exec('/2027/municipales/moya-cuenca/')?.slice(1)).toEqual(['/2027/municipales', 'moya-cuenca', '/']);
    expect(MUNICIPALITY_PAGE.exec('/2026/generales/pp/')).toBeNull();
  });

  it('finds the line of the slug, and not a slug that starts the same', () => {
    expect(findMunicipality(data, 'moya-las-palmas')?.[1]).toBe('35013');
    expect(findMunicipality(data, 'moya')).toBeNull();
  });

  it('fills the template, takes the address of the municipality and removes the noindex', () => {
    const html = renderMunicipalityHtml(template, findMunicipality(data, 'moya-las-palmas')!, '/2027/municipales');
    expect(html).toContain('<h1>Moya</h1>');
    expect(html).toContain('href="/2027/municipales/municipios/las-palmas/">Las Palmas</a>');
    expect(html).toContain('<dd>13</dd><dd>7</dd><dd>8.007</dd>');
    expect(html).toContain('https://electosfera.es/2027/municipales/moya-las-palmas/');
    expect(html).toContain('<link rel="alternate" type="text/markdown" href="/2027/municipales/moya-las-palmas/index.md">');
    expect(html).not.toContain('noindex');
    expect(html).not.toContain('%%');
  });

  it('matches the Markdown address of a municipality and renders its Markdown', () => {
    expect(MUNICIPALITY_MD.exec('/2027/municipales/moya-las-palmas/index.md')?.slice(1)).toEqual([
      '/2027/municipales',
      'moya-las-palmas',
    ]);
    expect(MUNICIPALITY_MD.exec('/2027/municipales/municipios/malaga/index.md')).toBeNull();
    const md = renderMunicipalityMarkdown(
      findMunicipality(data, 'moya-las-palmas')!,
      'https://electosfera.es',
      '/2027/municipales',
    );
    expect(md).toContain('# Moya');
    expect(md).toContain('url: https://electosfera.es/2027/municipales/moya-las-palmas/');
    expect(md).toContain('- PP: 9 concejales');
    expect(md).toContain('- PSOE: 4 concejales');
  });
});
