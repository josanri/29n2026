/**
 * On-demand renderer for `/<…>/municipales/<slug>/`, the page of one municipality.
 *
 * Reads one line of `/datos/municipios.json` (the line that starts with the slug) and fills the template that Astro
 * builds at `/municipio/` (`src/secciones/municipios/municipio/index.astro`). So the 8,000 municipalities are 2 files
 * in `dist/`, not 8,000 pages.
 */

export type MunicipalityRow = [
  slug: string,
  code: string,
  name: string,
  province: string,
  provinceSlug: string,
  population: number,
  councillors: number,
  council2023?: [acronym: string, seats: number, color: string][],
];

/** The route of a municipality: the base path of a municipal election and one slug. */
export const MUNICIPALITY_PAGE = /^(.*\/municipales)\/([a-z0-9-]+)(\/?)$/;
/** The Markdown route of one municipality: `/<…>/municipales/<slug>/index.md`. */
export const MUNICIPALITY_MD = /^(.*\/municipales)\/([a-z0-9-]+)\/index\.md$/;

const escapeHtml = (text: string) =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const formatNumber = (value: number) => value.toLocaleString('es-ES', { useGrouping: 'always' });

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
  const [slug, code, name, province, provinceSlug, population, councillors, council2023] = row;
  const fields: Record<string, string> = {
    NOMBRE: name,
    INE: code,
    PROVINCIA: province,
    PROVINCIA_SLUG: provinceSlug,
    POBLACION: formatNumber(population),
    CONCEJALES: String(councillors),
    MAYORIA: String(Math.floor(councillors / 2) + 1),
    CONCEJALES_2023: JSON.stringify(council2023 ?? []),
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
  const [slug, code, name, province, provinceSlug, population, councillors, council2023] = row;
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
    lines.push('## Pleno municipal de 2023', '');
    for (const [acronym, seats] of council2023) {
      lines.push(`- ${acronym}: ${seats} ${seats === 1 ? 'concejal' : 'concejales'}`);
    }
    lines.push('');
  }
  return `${lines.join('\n').trimEnd()}\n`;
}
