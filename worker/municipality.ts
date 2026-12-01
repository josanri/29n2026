/**
 * On-demand renderer for `/<…>/municipales/<slug>/`, the page of one municipality.
 *
 * Reads one line of `/datos/municipios.json` (the line that starts with the slug) and fills the template that Astro
 * builds at `/municipio/` (`src/secciones/municipios/municipio/index.astro`). So the 8,000 municipalities are 2 files
 * in `dist/`, not 8,000 pages.
 */

/** The groups of a council after the changes of the term. Only the municipalities with a source have it. */
export interface CurrentCouncil {
  fecha: string;
  fuente: { nombre: string; url: string };
  grupos: [acronym: string, seats: number, color: string][];
}

/** The plan of the room of a council. Only the municipalities with a source have it: the others show a semicircle. */
export interface CouncilRoom {
  fuente: string;
  ancho: number;
  alto: number;
  radio: number;
  centro?: [x: number, y: number];
  presidencia: number | null;
  asientos: [x: number, y: number][];
  elegido: string[];
  actual?: string[];
}

export type MunicipalityRow = [
  slug: string,
  code: string,
  name: string,
  province: string,
  provinceSlug: string,
  population: number,
  councillors: number,
  council2023?: [acronym: string, seats: number, color: string][],
  current?: CurrentCouncil | null,
  room?: CouncilRoom,
];

/** The route of a municipality: the base path of a municipal election and one slug. */
export const MUNICIPALITY_PAGE = /^(.*\/municipales)\/([a-z0-9-]+)(\/?)$/;
/** The Markdown route of one municipality: `/<…>/municipales/<slug>/index.md`. */
export const MUNICIPALITY_MD = /^(.*\/municipales)\/([a-z0-9-]+)\/index\.md$/;

const escapeHtml = (text: string) =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const formatNumber = (value: number) => value.toLocaleString('es-ES', { useGrouping: 'always' });

const formatDate = (iso: string) =>
  new Date(`${iso}T00:00:00Z`).toLocaleDateString('es-ES', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });

const councilLines = (groups: CurrentCouncil['grupos']) =>
  groups.map(([acronym, seats]) => `- ${acronym}: ${seats} ${seats === 1 ? 'concejal' : 'concejales'}`);

/** The line of one municipality, or `null`. Only that line is parsed. */
export function findMunicipality(data: string, slug: string): MunicipalityRow | null {
  const start = data.indexOf(`\n["${slug}",`);
  if (start < 0) return null;
  const end = data.indexOf('\n', start + 1);
  const line = data.slice(start + 1, end < 0 ? undefined : end).replace(/,$/, '');
  return JSON.parse(line) as MunicipalityRow;
}

/** The page of one municipality: the template with its data, its own address and no `noindex`. */
export function renderMunicipalityHtml(template: string, row: MunicipalityRow, base: string): string {
  const [slug, code, name, province, provinceSlug, population, councillors, council2023, current, room] = row;
  const roomOf = (parties?: string[]) =>
    room && parties
      ? JSON.stringify({
          w: room.ancho,
          h: room.alto,
          r: room.radio,
          c: room.centro ?? null,
          chair: room.presidencia,
          seats: room.asientos.map(([x, y], index) => [x, y, parties[index] ?? '']),
        })
      : '';
  // The size of the council of 2023 can be different from the size of the next election.
  const seats2023 = (council2023 ?? []).reduce((sum, [, seats]) => sum + seats, 0);
  const fields: Record<string, string> = {
    NOMBRE: name,
    INE: code,
    PROVINCIA: province,
    PROVINCIA_SLUG: provinceSlug,
    POBLACION: formatNumber(population),
    CONCEJALES: String(councillors),
    MAYORIA: String(Math.floor(councillors / 2) + 1),
    CONCEJALES_2023: JSON.stringify(council2023 ?? []),
    TITULO_PLENO: seats2023
      ? `Pleno elegido en mayo de 2023 (${seats2023} concejales)`
      : `Pleno municipal (${councillors} concejales)`,
    CONCEJALES_HOY: JSON.stringify(current?.grupos ?? []),
    FECHA_HOY: current ? formatDate(current.fecha) : '',
    FUENTE_HOY: current?.fuente.nombre ?? '',
    FUENTE_HOY_URL: current?.fuente.url ?? '',
    SALON_2023: roomOf(room?.elegido),
    SALON_HOY: roomOf(room?.actual),
    FUENTE_SALON_URL: room?.fuente ?? '',
  };
  const escapedBase = base.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const markdownLink = `<link rel="alternate" type="text/markdown" href="${base}/${slug}/index.md">`;
  return template
    .replace(/%%([A-Z0-9_]+)%%/g, (token, field: string) => (field in fields ? escapeHtml(fields[field]) : token))
    .replace(new RegExp(`(?<!/src/pages)${escapedBase}/municipio/`, 'g'), `${base}/${slug}/`)
    .replace('<meta name="robots" content="noindex, follow">', `<meta name="robots" content="max-image-preview:large">${markdownLink}`);
}

/** Render `/<…>/municipales/<slug>/index.md`, the Markdown version of one municipality for AI agents. */
export function renderMunicipalityMarkdown(row: MunicipalityRow, origin: string, base: string): string {
  const [slug, code, name, province, provinceSlug, population, councillors, council2023, current] = row;
  const majority = Math.floor(councillors / 2) + 1;
  const canonicalUrl = `${origin}${base}/${slug}/`;
  const provinceUrl = `${origin}${base}/municipios/${provinceSlug}/`;
  const lines = [
    '---',
    `title: ${JSON.stringify(`${name} · Elecciones municipales`)}`,
    `url: ${canonicalUrl}`,
    `description: ${JSON.stringify(`${name} (${province}) elige ${councillors} concejales en las elecciones municipales del 23 de mayo de 2027.`)}`,
    '---',
    '',
    `# ${name}`,
    '',
    `- Provincia: [${province}](${provinceUrl})`,
    `- Código INE: ${code}`,
    `- Población: ${formatNumber(population)} habitantes`,
    `- Concejales: ${councillors} (mayoría absoluta: ${majority})`,
    '',
  ];
  if (council2023 && council2023.length > 0) {
    lines.push('## Pleno municipal de 2023', '', ...councilLines(council2023), '');
  }
  if (current) {
    lines.push(`## Pleno municipal a ${formatDate(current.fecha)}`, '', ...councilLines(current.grupos), '');
    lines.push(`Fuente: [${current.fuente.nombre}](${current.fuente.url})`, '');
  }
  return `${lines.join('\n').trimEnd()}\n`;
}
