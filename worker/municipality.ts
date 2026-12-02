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

export interface HistoricalMunicipalMeta {
  year: string;
  ym: string;
  date: string;
  name: string;
}

export interface ArchiveMunicipalityArea {
  code: string;
  name: string;
  census: number;
  voters: number;
  valid: number;
  parties?: [label: string, votes: number][];
}

const HISTORICAL_MUNICIPALES: Record<string, Omit<HistoricalMunicipalMeta, 'year'>> = {
  '2023': { ym: '202305', date: '2023-05-28', name: 'Elecciones municipales 2023' },
  '2019': { ym: '201905', date: '2019-05-26', name: 'Elecciones municipales 2019' },
  '2015': { ym: '201505', date: '2015-05-24', name: 'Elecciones municipales 2015' },
  '2011': { ym: '201105', date: '2011-05-22', name: 'Elecciones municipales 2011' },
  '2007': { ym: '200705', date: '2007-05-27', name: 'Elecciones municipales 2007' },
  '2003': { ym: '200305', date: '2003-05-25', name: 'Elecciones municipales 2003' },
  '1999': { ym: '199906', date: '1999-06-13', name: 'Elecciones municipales 1999' },
  '1995': { ym: '199505', date: '1995-05-28', name: 'Elecciones municipales 1995' },
  '1991': { ym: '199105', date: '1991-05-26', name: 'Elecciones municipales 1991' },
  '1987': { ym: '198706', date: '1987-06-10', name: 'Elecciones municipales 1987' },
};

const ALL_MUNICIPAL_YEARS = ['2027', ...Object.keys(HISTORICAL_MUNICIPALES)];

const HISTORICAL_BASE = /^\/(\d{4})\/municipales$/;

/** Metadata for a past municipal election base path (e.g. `/2011/municipales`), or `null`. */
export function historicalMunicipalMeta(base: string): HistoricalMunicipalMeta | null {
  const match = HISTORICAL_BASE.exec(base);
  if (!match) return null;
  const entry = HISTORICAL_MUNICIPALES[match[1]];
  return entry ? { year: match[1], ...entry } : null;
}

/** Find and parse one municipality entry inside `public/archivo/municipales/<ym>/municipios/<prov>.json`. */
export function findArchiveArea(data: string, code: string): ArchiveMunicipalityArea | null {
  const needle = `"code":"${code}"`;
  const idx = data.indexOf(needle);
  if (idx < 0) return null;
  const start = data.lastIndexOf('{', idx);
  if (start < 0) return null;
  let depth = 0;
  let inString = false;
  let escaped = false;
  for (let i = start; i < data.length; i += 1) {
    const ch = data[i];
    if (inString) {
      if (escaped) escaped = false;
      else if (ch === '\\') escaped = true;
      else if (ch === '"') inString = false;
      continue;
    }
    if (ch === '"') inString = true;
    else if (ch === '{') depth += 1;
    else if (ch === '}') {
      depth -= 1;
      if (depth === 0) return JSON.parse(data.slice(start, i + 1)) as ArchiveMunicipalityArea;
    }
  }
  return null;
}

const decimal = (value: number) => value.toFixed(1).replace('.', ',');

const textOn = (hex: string) => {
  if (!hex.startsWith('#') || hex.length !== 7) return '#000000';
  const channel = (start: number) => {
    const value = parseInt(hex.slice(start, start + 2), 16) / 255;
    return value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
  };
  const luminance = 0.2126 * channel(1) + 0.7152 * channel(3) + 0.0722 * channel(5);
  return 1.05 / (luminance + 0.05) >= 3 ? '#ffffff' : '#000000';
};

const colorForLabel = (label: string): string => {
  const s = label.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/\./g, '').toUpperCase().trim();
  if (s === 'PSOE' || s.startsWith('PSOE') || s.startsWith('PSC') || s.endsWith('-PSOE')) return '#e30613';
  if (s === 'PP' || s.startsWith('PP-') || s === 'AP' || s.startsWith('AP-')) return '#1d84ce';
  if (s === 'VOX') return '#63be21';
  if (s === 'CS' || s === "C'S" || s.startsWith('CIUDADANOS')) return '#f48f1d';
  if (s.startsWith('PODEMOS') || s.startsWith('UNIDAS') || s.startsWith('UNIDOS')) return '#7a2c85';
  if (s.startsWith('SUMAR')) return '#e51c55';
  if (s === 'IU' || s.startsWith('IU-') || s.startsWith('IZQUIERDA')) return '#a91e22';
  if (s === 'UCD' || s === 'CDS') return '#1a8b5c';
  if (s === 'CIU' || s === 'CDC' || s.startsWith('JUNTS') || s.startsWith('JXCAT')) return '#1b4f9c';
  if (s.startsWith('ERC') || s.startsWith('AHORA REPUBLICAS')) return '#ffa51f';
  if (s.includes('PNV') || s.includes('CEUS')) return '#2e8b57';
  if (s.includes('BILDU')) return '#00c1a2';
  if (s === 'CC' || s.startsWith('CCA') || s.startsWith('CC-') || s.startsWith('COALICION CANARIA') || s === 'AIC') return '#f4d03f';
  if (s.startsWith('NC') || s.startsWith('NUEVA CANARIAS')) return '#5ea630';
  if (s === 'UPYD') return '#e91e8c';
  if (s === 'BNG') return '#5bb5e6';
  if (s === 'SALF' || s.includes('SE ACABO LA FIESTA')) return '#111111';
  return '#525252';
};

/** Render `/<year>/municipales/<slug>/` for a past municipal election (1987–2023). */
export function renderHistoricalMunicipalityHtml(
  template: string,
  row: MunicipalityRow,
  area: ArchiveMunicipalityArea,
  base: string,
): string {
  const [slug, code, name, province] = row;
  const currentYear = HISTORICAL_BASE.exec(base)?.[1] ?? '';
  const turnout = area.census > 0 ? (area.voters / area.census) * 100 : 0;
  const parties = (area.parties ?? []).map(([label, votes]) => ({
    label,
    votes,
    share: area.valid > 0 ? (votes / area.valid) * 100 : 0,
    color: colorForLabel(label),
  }));
  const topBar = parties.slice(0, 6);
  const restShare = Math.max(0, Math.round((100 - topBar.reduce((sum, p) => sum + p.share, 0)) * 10) / 10);
  const othersColor = '#757575';

  const barParts = topBar.map((p) => {
    const labelEsc = escapeHtml(p.label);
    const pctText = p.share >= 9 ? `${Math.round(p.share)}%` : '';
    return `<span class="bar__seg" style="flex:${p.share.toFixed(2)};background:${p.color};color:${textOn(p.color)}" title="${labelEsc}: ${decimal(p.share)} %">${pctText}</span>`;
  });
  if (restShare > 0.5) {
    barParts.push(
      `<span class="bar__seg" style="flex:${restShare.toFixed(2)};background:${othersColor};color:${textOn(othersColor)}">${restShare >= 10 ? `${Math.round(restShare)}%` : ''}</span>`,
    );
  }

  const legendParts = topBar.map(
    (p) =>
      `<li><i style="background:${p.color}" aria-hidden="true"></i><b>${escapeHtml(p.label)}</b><span>${decimal(p.share)} % (${formatNumber(p.votes)})</span></li>`,
  );
  if (restShare > 0.5) {
    legendParts.push(`<li><i style="background:${othersColor}" aria-hidden="true"></i><b>Resto</b><span>${decimal(restShare)} %</span></li>`);
  }

  const tableRows = parties.map(
    (p) =>
      `<tr><td><span class="party-cell"><i style="background:${p.color}" aria-hidden="true"></i><b>${escapeHtml(p.label)}</b></span></td><td class="num">${formatNumber(p.votes)}</td><td class="num">${decimal(p.share)} %</td></tr>`,
  );

  const yearLinks = ALL_MUNICIPAL_YEARS.map((yr) =>
    yr === currentYear
      ? `<li><span class="is-current" aria-current="page">${yr}</span></li>`
      : `<li><a href="/${yr}/municipales/${escapeHtml(slug)}/">${yr}</a></li>`,
  );

  const fields: Record<string, string> = {
    NOMBRE: name,
    INE: code,
    PROVINCIA: province,
    PROVINCIA_CODE: code.slice(0, 2),
    PARTICIPACION: decimal(turnout),
    VOTANTES: formatNumber(area.voters),
    CENSO: formatNumber(area.census),
    VALIDOS: formatNumber(area.valid),
    PRIMERA_FUERZA: parties[0] ? `${parties[0].label} · ${decimal(parties[0].share)} %` : '—',
    BARRA_ARIA: topBar.map((p) => `${p.label} ${decimal(p.share)} %`).join(', '),
  };

  const rawHtml: Record<string, string> = {
    BARRA_HTML: barParts.join(''),
    LEYENDA_HTML: legendParts.join(''),
    TABLA_HTML: tableRows.join(''),
    OTRAS_ELECCIONES_HTML: yearLinks.join(''),
  };

  const escapedBase = base.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const markdownLink = `<link rel="alternate" type="text/markdown" href="${base}/${slug}/index.md">`;
  return template
    .replace(/%%([A-Z0-9_]+)%%/g, (token, field: string) => {
      if (field in rawHtml) return rawHtml[field];
      if (field in fields) return escapeHtml(fields[field]);
      return token;
    })
    .replace(new RegExp(`(?<!/src/pages)${escapedBase}/municipio/`, 'g'), `${base}/${slug}/`)
    .replace('<meta name="robots" content="noindex, follow">', `<meta name="robots" content="max-image-preview:large">${markdownLink}`);
}

/** Render `/<year>/municipales/<slug>/index.md` for a past municipal election (1987–2023). */
export function renderHistoricalMunicipalityMarkdown(
  row: MunicipalityRow,
  area: ArchiveMunicipalityArea,
  meta: HistoricalMunicipalMeta,
  origin: string,
  base: string,
): string {
  const [slug, code, name, province] = row;
  const turnout = area.census > 0 ? (area.voters / area.census) * 100 : 0;
  const canonicalUrl = `${origin}${base}/${slug}/`;
  const resultsUrl = `${origin}${base}/resultados/`;
  const lines = [
    '---',
    `title: ${JSON.stringify(`${name} · ${meta.name}`)}`,
    `url: ${canonicalUrl}`,
    `description: ${JSON.stringify(`Resultados oficiales de ${name} (${province}) en las ${meta.name.toLowerCase()} (${formatDate(meta.date)}).`)}`,
    '---',
    '',
    `# ${name}`,
    '',
    `- Elección: [${meta.name}](${resultsUrl}) (${formatDate(meta.date)})`,
    `- Provincia: ${province}`,
    `- Código INE: ${code}`,
    `- Participación: ${decimal(turnout)} % (${formatNumber(area.voters)} de ${formatNumber(area.census)} electores)`,
    `- Votos válidos: ${formatNumber(area.valid)}`,
    '',
  ];
  const parties = area.parties ?? [];
  if (parties.length > 0) {
    lines.push('## Candidaturas', '');
    for (const [label, votes] of parties) {
      const share = area.valid > 0 ? (votes / area.valid) * 100 : 0;
      lines.push(`- ${label}: ${formatNumber(votes)} votos (${decimal(share)} %)`);
    }
    lines.push('');
  }
  return `${lines.join('\n').trimEnd()}\n`;
}
