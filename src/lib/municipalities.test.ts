import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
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
} from '../../worker/municipality';
import { municipalSource } from './municipalities';

type Row = [code: string, name: string, slug: string, population: number, councillors: number];
const file = JSON.parse(readFileSync('src/data/2027/municipales/municipios.json', 'utf8')) as {
  fuente: { nombre: string; url: string; fecha: string };
  municipios: Row[];
};
const towns = file.municipios;

/** LOREG, art. 179.1: the same rule as `scripts/municipios_ine.py`. */
const councillors = (population: number) => {
  const steps: [number, number][] = [[100, 3], [250, 5], [1000, 7], [2000, 9], [5000, 11], [10000, 13], [20000, 17], [50000, 21], [100000, 25]];
  for (const [limit, seats] of steps) if (population <= limit) return seats;
  const seats = 25 + Math.ceil((population - 100000) / 100000);
  return seats % 2 === 0 ? seats + 1 : seats;
};

describe('municipios.json', () => {
  it('uses the official population source dated 1 January 2026', () => {
    expect(file.fuente).toEqual({
      nombre: 'INE, Cifras oficiales de población de los municipios españoles (tabla 29005)',
      url: 'https://www.ine.es/jaxiT3/Tabla.htm?t=29005',
      fecha: '2026-01-01',
    });
    expect(municipalSource).toEqual(file.fuente);
  });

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
    const pages = new Set(['_astro', 'resultados', ...readdirSync('src/pages/2027/municipales').map((name) => name.replace(/\..*$/, ''))]);
    expect(towns.filter((town) => pages.has(town[2])).map((town) => town[2])).toEqual([]);
  });
});

describe('plenos-actuales.json', () => {
  type Groups = [string, number, string][];
  const read = (path: string) => JSON.parse(readFileSync(path, 'utf8'));
  const current: Record<string, { fecha: string; fuente: { url: string }; grupos: Groups }> = read('src/data/2027/municipales/plenos-actuales.json');
  const elected: Record<string, Groups> = read('src/data/2027/municipales/concejales-2023.json').municipios;
  const sum = (groups: Groups) => groups.reduce((total, [, seats]) => total + seats, 0);

  it('keeps the size of the council of 2023 and gives a date and a source', () => {
    for (const [code, council] of Object.entries(current)) {
      expect([code, sum(council.grupos)]).toEqual([code, sum(elected[code])]);
      expect(council.fecha).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      expect(council.fuente.url).toMatch(/^https:/);
    }
  });
});

describe('the plans of the rooms', () => {
  type Groups = [string, number, string][];
  type Room = { fuente: string; presidencia: number | null; asientos: number[][]; elegido: string[]; actual?: string[] };
  const read = (path: string) => JSON.parse(readFileSync(path, 'utf8'));
  const councilRooms: Record<string, Room> = read('src/data/2027/municipales/salones.json');
  const regionalRooms: Record<string, Room> = read('src/data/2027/autonomicas/salones.json');
  const elected: Record<string, Groups> = read('src/data/2027/municipales/concejales-2023.json').municipios;
  const current: Record<string, { grupos: Groups }> = read('src/data/2027/municipales/plenos-actuales.json');

  /** The seats of the chamber after the election of 2023, by acronym: `seats2023` of the file of the region. */
  const regional = (slug: string) => {
    const source = readFileSync(`src/data/2027/autonomicas/${slug}/congreso.ts`, 'utf8');
    return Object.fromEntries([...source.matchAll(/acronym: '([^']+)'.*?seats2023: (\d+)/g)].map((match) => [match[1], Number(match[2])]));
  };
  const count = (parties: string[]) => {
    const total: Record<string, number> = {};
    for (const party of parties.filter(Boolean)) total[party] = (total[party] ?? 0) + 1;
    return total;
  };
  const sums = (groups: Groups) => Object.fromEntries(groups.map(([acronym, seats]) => [acronym, seats]));

  it('seats each group of a council with as many councillors as it has', () => {
    for (const [code, room] of Object.entries(councilRooms)) {
      expect([code, count(room.elegido)]).toEqual([code, sums(elected[code])]);
      if (room.actual) expect([code, count(room.actual)]).toEqual([code, sums(current[code].grupos)]);
    }
  });

  it('seats each party of a parliament with as many members as it won in 2023', () => {
    for (const [slug, room] of Object.entries(regionalRooms)) expect([slug, count(room.elegido)]).toEqual([slug, regional(slug)]);
  });

  it('gives every seat a place, and a chair that is a seat', () => {
    for (const room of [...Object.values(councilRooms), ...Object.values(regionalRooms)]) {
      expect(room.asientos.every(([x, y]) => Number.isFinite(x) && Number.isFinite(y))).toBe(true);
      expect(room.elegido).toHaveLength(room.asientos.length);
      if (room.actual) expect(room.actual).toHaveLength(room.asientos.length);
      if (room.presidencia !== null) expect(room.asientos[room.presidencia]).toBeDefined();
      expect(room.fuente).toMatch(/^https:/);
    }
  });

  it('gives the Assembly of Ceuta and Melilla the same groups and colors as the council', () => {
    for (const [slug, code] of [['ceuta', '51001'], ['melilla', '52001']]) {
      const groups = [...readFileSync(`src/data/2027/autonomicas/${slug}/congreso.ts`, 'utf8').matchAll(/acronym/g)];
      // The file takes its groups from the council: it has no acronym written by hand.
      expect(groups).toHaveLength(0);
      expect(elected[code].length).toBeGreaterThan(0);
      expect(Object.keys(regionalRooms)).not.toContain(slug);
    }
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

  it('gives the current council only to a municipality that has one', () => {
    const row = findMunicipality(data, 'moya-las-palmas')!;
    const page = '<p>%%TITULO_PLENO%%</p><p>%%FECHA_HOY%%</p><div data-council="%%CONCEJALES_HOY%%"></div>';
    expect(renderMunicipalityHtml(page, row, '/2027/municipales')).toBe(
      '<p>Pleno elegido en mayo de 2023 (13 concejales)</p><p></p><div data-council="[]"></div>',
    );
    const withCurrent = [...row.slice(0, 8)] as typeof row;
    withCurrent[8] = { fecha: '2026-11-18', fuente: { nombre: 'EFE', url: 'https://example.org/' }, grupos: [['No adscritos', 6, '#757575']] };
    expect(renderMunicipalityHtml(page, withCurrent, '/2027/municipales')).toContain('<p>18 de noviembre de 2026</p>');
    expect(renderMunicipalityMarkdown(withCurrent, 'https://electosfera.es', '/2027/municipales')).toContain('- No adscritos: 6 concejales');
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

  it('resolves historical municipal elections and renders HTML and Markdown for a past municipality', () => {
    expect(historicalMunicipalMeta('/2011/municipales')).toEqual({
      year: '2011',
      ym: '201105',
      date: '2011-05-22',
      name: 'Elecciones municipales 2011',
    });
    expect(historicalMunicipalMeta('/2027/municipales')).toBeNull();

    const archiveJson =
      '{"ym":"201105","province":"28","areas":[{"code":"28078","name":"Madarcos","census":40,"voters":34,"valid":33,"parties":[["P.P.",21]]},{"code":"28079","name":"Madrid","census":2308360,"voters":1551613,"valid":1523374,"parties":[["P.P.",756952],["P.S.O.E.",364600]]}]}';
    const area = findArchiveArea(archiveJson, '28079');
    expect(area?.name).toBe('Madrid');
    expect(area?.parties?.[0]).toEqual(['P.P.', 756952]);
    expect(findArchiveArea(archiveJson, '28999')).toBeNull();

    const row = ['madrid', '28079', 'Madrid', 'Madrid', 'madrid', 3332035, 57] as [string, string, string, string, string, number, number];
    const histTemplate =
      '<link rel="canonical" href="https://electosfera.es/2011/municipales/municipio/"><meta name="robots" content="noindex, follow">' +
      '<h1>%%NOMBRE%%</h1><p>%%PARTICIPACION%% %</p><p>%%PRIMERA_FUERZA%%</p>' +
      '<div class="bar">%%BARRA_HTML%%</div><ul>%%LEYENDA_HTML%%</ul><table><tbody>%%TABLA_HTML%%</tbody></table>' +
      '<ul>%%OTRAS_ELECCIONES_HTML%%</ul><a href="/archivo/municipales/201105/municipios/%%PROVINCIA_CODE%%.json">JSON</a>';
    const html = renderHistoricalMunicipalityHtml(histTemplate, row, area!, '/2011/municipales');
    expect(html).toContain('<h1>Madrid</h1>');
    expect(html).toContain('https://electosfera.es/2011/municipales/madrid/');
    expect(html).toContain('<link rel="alternate" type="text/markdown" href="/2011/municipales/madrid/index.md">');
    expect(html).toContain('P.P. · 49,7 %');
    expect(html).toContain('href="/2027/municipales/madrid/"');
    expect(html).toContain('/archivo/municipales/201105/municipios/28.json');
    expect(html).not.toContain('noindex');
    expect(html).not.toContain('%%');

    const md = renderHistoricalMunicipalityMarkdown(
      row,
      area!,
      historicalMunicipalMeta('/2011/municipales')!,
      'https://electosfera.es',
      '/2011/municipales',
    );
    expect(md).toContain('# Madrid');
    expect(md).toContain('url: https://electosfera.es/2011/municipales/madrid/');
    expect(md).toContain('[Elecciones municipales 2011](https://electosfera.es/2011/municipales/resultados/)');
    expect(md).toContain('- P.P.: 756.952 votos (49,7 %)');
  });
});
