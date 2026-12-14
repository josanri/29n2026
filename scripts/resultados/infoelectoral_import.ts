/**
 * Unified programmatic processor for all official Ministerio del Interior (Infoelectoral) ZIP archives
 * placed in `.cache/interior/descargas/` (97 files, 1976–2024).
 *
 * Processes all six Infoelectoral election families:
 *   - `01` Referéndum (1976, 1978, 1986, 2005)
 *   - `02` Congreso de los Diputados (all 16 general elections, 1977–2023, provincial + municipal)
 *   - `03` Senado (all 16 general elections, 1977–2023, provincial)
 *   - `04` Municipales (10 elections, 1987–2023, streamed municipal + provincial summaries)
 *   - `06` Cabildos Insulares (10 elections, 1987–2023, by Canary Island + municipality)
 *   - `07` Parlamento Europeo (9 elections, 1987–2024, national + provincial + municipal)
 *
 * Outputs:
 *   1. Full Electosfera general-election specials (`src/data/<year>/generales/`, `src/pages/<year>/generales/`,
 *      and `public/<year>/generales/resultados/datos/{espana.json, municipios-<prov>.json}`) for all 12
 *      historical general elections from 1977 to 2015 (preserving existing 2016–2026 specials).
 *   2. Normalized JSON archive under `public/archivo/<kind>/<YYYYMM>/` + master `public/archivo/catalogo.json`.
 *
 * Usage:
 *   node scripts/infoelectoral_import.ts
 *   node scripts/infoelectoral_import.ts --only=generales
 */
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readInfoelectoralXlsxRows, streamInfoelectoralXlsx } from './infoelectoral_xlsx.ts';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const DESCARGAS = join(ROOT, '.cache', 'interior', 'descargas');
const ARCHIVO_OUT = join(ROOT, 'public', 'archivo');

const ONLY_ARG = process.argv.find((a) => a.startsWith('--only='))?.slice('--only='.length) ?? null;

// ---------------------------------------------------------------------------
// Exact metadata for Spanish elections (1976–2024)
// ---------------------------------------------------------------------------

interface GeneralMeta {
  ym: string;
  id: string;
  year: number;
  date: string;
  longDate: string;
  shortName: string;
  label: string;
  /** Whether to generate `src/data/<id>/` and `src/pages/<id>/` (false for 2016–2023 already in repo). */
  generateSpecial: boolean;
}

const GENERAL_ELECTIONS: GeneralMeta[] = [
  { ym: '197706', id: '1977/generales', year: 1977, date: '1977-06-15', longDate: '15 de junio de 1977', shortName: '15J', label: 'junio de 1977', generateSpecial: true },
  { ym: '197903', id: '1979/generales', year: 1979, date: '1979-03-01', longDate: '1 de marzo de 1979', shortName: '1M', label: 'marzo de 1979', generateSpecial: true },
  { ym: '198210', id: '1982/generales', year: 1982, date: '1982-10-28', longDate: '28 de octubre de 1982', shortName: '28O', label: 'octubre de 1982', generateSpecial: true },
  { ym: '198606', id: '1986/generales', year: 1986, date: '1986-06-22', longDate: '22 de junio de 1986', shortName: '22J', label: 'junio de 1986', generateSpecial: true },
  { ym: '198910', id: '1989/generales', year: 1989, date: '1989-10-29', longDate: '29 de octubre de 1989', shortName: '29O', label: 'octubre de 1989', generateSpecial: true },
  { ym: '199306', id: '1993/generales', year: 1993, date: '1993-06-06', longDate: '6 de junio de 1993', shortName: '6J', label: 'junio de 1993', generateSpecial: true },
  { ym: '199603', id: '1996/generales', year: 1996, date: '1996-03-03', longDate: '3 de marzo de 1996', shortName: '3M', label: 'marzo de 1996', generateSpecial: true },
  { ym: '200003', id: '2000/generales', year: 2000, date: '2000-03-12', longDate: '12 de marzo de 2000', shortName: '12M', label: 'marzo de 2000', generateSpecial: true },
  { ym: '200403', id: '2004/generales', year: 2004, date: '2004-03-14', longDate: '14 de marzo de 2004', shortName: '14M', label: 'marzo de 2004', generateSpecial: true },
  { ym: '200803', id: '2008/generales', year: 2008, date: '2008-03-09', longDate: '9 de marzo de 2008', shortName: '9M', label: 'marzo de 2008', generateSpecial: true },
  { ym: '201111', id: '2011/generales', year: 2011, date: '2011-11-20', longDate: '20 de noviembre de 2011', shortName: '20N', label: 'noviembre de 2011', generateSpecial: true },
  { ym: '201512', id: '2015/generales', year: 2015, date: '2015-12-20', longDate: '20 de diciembre de 2015', shortName: '20D', label: 'diciembre de 2015', generateSpecial: true },
  { ym: '201606', id: 'repeticiones/2016/generales', year: 2016, date: '2016-06-26', longDate: '26 de junio de 2016', shortName: '26J', label: 'junio de 2016', generateSpecial: false },
  { ym: '201904', id: '2019/generales', year: 2019, date: '2019-04-28', longDate: '28 de abril de 2019', shortName: '28A', label: 'abril de 2019', generateSpecial: false },
  { ym: '201911', id: 'repeticiones/2019/generales', year: 2019, date: '2019-11-10', longDate: '10 de noviembre de 2019', shortName: '10N', label: 'noviembre de 2019', generateSpecial: false },
  { ym: '202307', id: '2023/generales', year: 2023, date: '2023-07-23', longDate: '23 de julio de 2023', shortName: '23J', label: 'julio de 2023', generateSpecial: false },
];

const REFERENDUM_META: Record<string, { date: string; name: string; shortName: string }> = {
  '197612': { date: '1976-12-15', name: 'Referéndum sobre la Ley para la Reforma Política', shortName: 'Ref. 1976' },
  '197812': { date: '1978-12-06', name: 'Referéndum para la ratificación de la Constitución Española', shortName: 'Constitución 1978' },
  '198603': { date: '1986-03-12', name: 'Referéndum sobre la permanencia de España en la OTAN', shortName: 'OTAN 1986' },
  '200502': { date: '2005-02-20', name: 'Referéndum sobre la Constitución Europea', shortName: 'Const. Europea 2005' },
};

const EUROPEAN_DATES: Record<string, string> = {
  '198706': '1987-06-10', '198906': '1989-06-15', '199406': '1994-06-12', '199906': '1999-06-13',
  '200406': '2004-06-13', '200906': '2009-06-07', '201405': '2014-05-25', '201905': '2019-05-26', '202406': '2024-06-09',
};

const MUNICIPAL_DATES: Record<string, string> = {
  '198706': '1987-06-10', '199105': '1991-05-26', '199505': '1995-05-28', '199906': '1999-06-13',
  '200305': '2003-05-25', '200705': '2007-05-27', '201105': '2011-05-22', '201505': '2015-05-24',
  '201905': '2019-05-26', '202305': '2023-05-28',
};

// ---------------------------------------------------------------------------
// Party families (1977–2024)
// ---------------------------------------------------------------------------

const FAMILIES: Record<string, [string, string, string]> = {
  psoe: ['PSOE', 'Partido Socialista Obrero Español', '#e30613'],
  pp: ['PP', 'Partido Popular', '#1d84ce'],
  ucd: ['UCD', 'Unión de Centro Democrático', '#1a8b5c'],
  cds: ['CDS', 'Centro Democrático y Social', '#2ea44f'],
  pce: ['PCE', 'Partido Comunista de España', '#b91c1c'],
  iu: ['IU', 'Izquierda Unida', '#a91e22'],
  'unidas-podemos': ['Podemos', 'Podemos', '#7a2c85'],
  sumar: ['Sumar', 'Sumar', '#e51c55'],
  vox: ['VOX', 'Vox', '#63be21'],
  cs: ['Cs', 'Ciudadanos', '#f48f1d'],
  upyd: ['UPyD', 'Unión, Progreso y Democracia', '#e91e8c'],
  ciu: ['CiU', 'Convergència i Unió', '#1b4f9c'],
  cdc: ['CDC', 'Convergència Democràtica de Catalunya', '#0a4a9e'],
  junts: ['Junts', 'Junts per Catalunya', '#00a99d'],
  erc: ['ERC', 'Esquerra Republicana de Catalunya', '#ffa51f'],
  pnv: ['EAJ-PNV', 'Partido Nacionalista Vasco', '#2e8b57'],
  bildu: ['EH Bildu', 'Euskal Herria Bildu', '#00c1a2'],
  hb: ['HB', 'Herri Batasuna', '#4a7c2c'],
  ee: ['EE', 'Euskadiko Ezkerra', '#3b9c5c'],
  ea: ['EA', 'Eusko Alkartasuna', '#0f7a3e'],
  bng: ['BNG', 'Bloque Nacionalista Galego', '#5bb5e6'],
  cc: ['CC', 'Coalición Canaria', '#f4d03f'],
  pa: ['PA', 'Partido Andalucista', '#16a34a'],
  par: ['PAR', 'Partido Aragonés', '#eab308'],
  cha: ['CHA', 'Chunta Aragonesista', '#dc2626'],
  uv: ['UV', 'Unió Valenciana', '#2563eb'],
  compromis: ['Compromís', 'Compromís', '#f0861e'],
  'mas-pais': ['Más País', 'Más País', '#00b7a8'],
  cup: ['CUP', "Candidatura d'Unitat Popular", '#fff200'],
  upn: ['UPN', 'Unión del Pueblo Navarro', '#1b4a8a'],
  prc: ['PRC', 'Partido Regionalista de Cantabria', '#b7db57'],
  'teruel-existe': ['Teruel Existe', 'Teruel Existe', '#6b7280'],
  fac: ['FAC', 'Foro Asturias', '#1e40af'],
  gbai: ['Geroa Bai', 'Geroa Bai', '#f97316'],
  pacma: ['PACMA', 'Partido Animalista Contra el Maltrato Animal', '#0BEC52'],
  psp: ['PSP', 'Partido Socialista Popular', '#dc2626'],
  'recortes-cero': ['Recortes Cero', 'Recortes Cero', '#00843d'],
};

const OTHER_COLOR = '#8c8c8c';

const HEMICYCLE_ORDER = [
  'cup', 'hb', 'bildu', 'erc', 'pce', 'iu', 'unidas-podemos', 'sumar', 'mas-pais', 'compromis',
  'cha', 'bng', 'ee', 'psp', 'psoe', 'pa', 'teruel-existe', 'prc', 'gbai', 'ea', 'pnv',
  'ciu', 'cdc', 'junts', 'cc', 'par', 'uv', 'cds', 'ucd', 'cs', 'upyd', 'fac', 'upn', 'pp', 'vox',
];

function asciiUpper(text: string): string {
  return text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toUpperCase().trim();
}

function slug(text: string): string {
  return asciiUpper(text).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'otro';
}

function familyOf(label: string, year: number): string | null {
  const s = asciiUpper(label).replace(/\./g, '');
  if (s === 'PSOE' || s.startsWith('PSOE-') || s.startsWith('PSC') || s.endsWith('-PSOE') || s.startsWith('PSE-EE') || s.startsWith('PSOE ') || s.endsWith('/PSOE') || s === 'PSOE-PROGR') return 'psoe';
  // Before 1989, «PP» is the Partido Proverista, not the Partido Popular.
  if ((s === 'PP' && year >= 1989) || s.startsWith('PP-') || s === 'UPN-PP' || s === 'AP' || s === 'AP-PDP' || s === 'AP-PDP-PL' || s === 'AP-PDP-UL' || s === 'CP' || s === 'CD' || s.startsWith('AP-') || s === 'PP-PAR' || s === 'PP-EU' || s === 'PP-FORO' || s === 'PP-PAR') return 'pp';
  if (s === 'UCD' || s.startsWith('UCD-')) return 'ucd';
  if (s === 'CDS') return 'cds';
  // The regional federations of the PCE run their own Senate lists: PCA-PCE, PCE-PCG, PCG-PCE, PCE-PV, PCPV.
  if (s === 'PCE' || s === 'PCE-PSUC' || s === 'PSUC' || s === 'PCE-EPK' || /^PC[A-Z]+-PCE$/.test(s) || /^PCE-(PCG|PV)$/.test(s) || s === 'PCPV') return year <= 1982 ? 'pce' : 'iu';
  if (s === 'IU' || s.startsWith('IU-') || /^IU[A-Z]+-/.test(s) || s === 'I.U.' || s === 'IU-IC' || s === 'ICV-EUIA' || s === 'EUIA' || s === 'IU-LV' || s === 'IC-V' || s === 'LA IZQUIERDA PLURAL') return year === 2015 ? 'iu' : 'iu';
  // The regional federations of IU run their own Senate lists. The Congress files put them all under «IU».
  const IU_FEDERATIONS = ['IUCL', 'IUC', 'IUCYL', 'IU CYL', 'IZQUIERDA-EZKERRA', 'EUIB', 'EU-PV', 'EU-V', 'EU-UG', 'UG-EU', 'IC'];
  if (year >= 1986 && (IU_FEDERATIONS.includes(s) || s.startsWith('EUPV'))) return 'iu';
  if (s.startsWith('PODEMOS') || s.startsWith('EN COM') || s.startsWith('ECP') || s.startsWith('EN MAREA') || s.startsWith('UNIDAS PODEMOS') || s.startsWith('COMPROMIS-PODEMOS')) return 'unidas-podemos';
  if (s.startsWith('SUMAR')) return 'sumar';
  if (s === 'VOX') return 'vox';
  if (s === 'CS' || s === "C'S" || s.startsWith('CIUDADANOS')) return 'cs';
  if (s === 'UPYD' || s === 'UP Y D' || (s === 'UPD' && year >= 2008)) return 'upyd';
  if (s === 'CIU' || s === 'PDPC' || s === 'PDC' || s === 'UC-DCC') return 'ciu';
  if (s === 'DL' || s === 'CDC') return 'cdc';
  if (s.startsWith('JXCAT') || s.startsWith('JUNTS')) return 'junts';
  if (s === 'ERC' || s.startsWith('ERC-') || s === 'EC-FED') return 'erc';
  if (s === 'EAJ-PNV' || s === 'PNV' || s.startsWith('EAJ-PNV')) return 'pnv';
  if (s === 'HB' || s === 'H.B.') return 'hb';
  if (s === 'AMAIUR' || s.startsWith('EH BILDU') || s === 'EH-BILDU') return 'bildu';
  if (s === 'EE' || s === 'E.E.') return 'ee';
  if (s === 'EA' || s === 'EA-EUE' || s === 'EA-PNV') return 'ea';
  if (s === 'BNG' || s.startsWith('BNG-') || s === 'NOS') return 'bng';
  if (s === 'CC' || s === 'AIC' || s === 'CC-NC' || s === 'CC-PNC' || s.startsWith('CCA-') || s.startsWith('COALICION CANARIA')) return 'cc';
  if (s === 'PA' || s === 'PSA' || s === 'PSA-PA') return 'pa';
  if (s === 'PAR' || s === 'CAIC') return 'par';
  if (s === 'CHA') return 'cha';
  if (s === 'UV') return 'uv';
  if (s.startsWith('COMPROMIS') || s.startsWith('MAS COMPROM') || s.startsWith('MES COMPROM')) return 'compromis';
  if (s.startsWith('MAS PAIS') || s.startsWith('M PAIS')) return 'mas-pais';
  if (s.startsWith('CUP')) return 'cup';
  if (s === 'UPN' || s === 'NA+') return 'upn';
  if (s === 'PRC') return 'prc';
  if (s === 'FAC' || s === 'FORO') return 'fac';
  if (s === 'GBAI' || s === 'GEROA BAI' || s === 'NABAI' || s === 'NA-BAI') return 'gbai';
  if (s === 'PSP' || s === 'PSP-US') return 'psp';
  if (s.includes('TERUEL EXISTE')) return 'teruel-existe';
  if (s === 'PACMA') return 'pacma';
  if (s.startsWith('RECORTES CERO')) return 'recortes-cero';
  return null;
}

function partyInfo(family: string | null, label: string, year: number): { id: string; acronym: string; name: string; color: string } {
  if (family && FAMILIES[family]) {
    let [acronym, name, color] = FAMILIES[family];
    if (family === 'pp' && year < 1989) {
      acronym = year === 1977 ? 'AP' : year === 1979 ? 'CD' : year === 1982 ? 'AP-PDP' : 'CP';
      name = year === 1977 ? 'Alianza Popular' : year === 1979 ? 'Coalición Democrática' : 'Coalición Popular';
    }
    if (family === 'bildu' && year === 2011) {
      acronym = 'Amaiur';
      name = 'Amaiur';
    }
    if (family === 'cdc' && year === 2015) {
      acronym = 'DL';
      name = 'Democràcia i Llibertat';
    }
    return { id: family, acronym, name, color };
  }
  const clean = label.trim();
  return { id: `x-${slug(clean)}`, acronym: clean, name: clean, color: OTHER_COLOR };
}

function hemicycleKey(id: string): number {
  const idx = HEMICYCLE_ORDER.indexOf(id);
  return idx >= 0 ? idx : HEMICYCLE_ORDER.indexOf('pp') - 0.5;
}

function num(v: string | undefined): number {
  if (!v) return 0;
  const n = Number(v);
  return Number.isFinite(n) ? Math.round(n) : 0;
}

function writeJson(filePath: string, data: unknown, pretty = false): void {
  mkdirSync(dirname(filePath), { recursive: true });
  writeFileSync(filePath, pretty ? JSON.stringify(data, null, 1) : JSON.stringify(data), 'utf8');
}

function writeText(filePath: string, content: string): void {
  mkdirSync(dirname(filePath), { recursive: true });
  writeFileSync(filePath, content, 'utf8');
}

// ---------------------------------------------------------------------------
// Header column finder (works across all 1976–2024 Infoelectoral XLSX variants)
// ---------------------------------------------------------------------------

interface ColMap {
  provCode: number;
  provName: number;
  muniCode: number;
  muniName: number;
  census: number;
  voters: number;
  valid: number;
  blank: number;
  nullVotes: number;
  yesVotes: number;
  noVotes: number;
  firstPartyCol: number;
}

function detectColumns(headerRow: Map<number, string>): ColMap {
  const map: ColMap = {
    provCode: 0, provName: 0, muniCode: 0, muniName: 0,
    census: 0, voters: 0, valid: 0, blank: 0, nullVotes: 0,
    yesVotes: 0, noVotes: 0, firstPartyCol: 0,
  };
  const cols = [...headerRow.entries()].sort((a, b) => a[0] - b[0]);
  for (const [c, raw] of cols) {
    const h = asciiUpper(raw);
    if (h.includes('CODIGO DE PROVINCIA')) map.provCode = c;
    else if (h.includes('NOMBRE DE PROVINCIA')) map.provName = c;
    else if (h.includes('CODIGO DE MUNICIPIO')) map.muniCode = c;
    else if (h.includes('NOMBRE DE MUNICIPIO')) map.muniName = c;
    else if (h === 'TOTAL CENSO ELECTORAL') map.census = c;
    else if (h === 'TOTAL VOTANTES') map.voters = c;
    else if (h === 'VOTOS VALIDOS') map.valid = c;
    else if (h === 'VOTOS EN BLANCO') map.blank = c;
    else if (h === 'VOTOS NULOS') map.nullVotes = c;
    else if (h === 'VOTOS AFIRMATIVOS') map.yesVotes = c;
    else if (h === 'VOTOS NEGATIVOS') map.noVotes = c;
  }
  const fixedMax = Math.max(
    map.provCode, map.provName, map.muniCode, map.muniName,
    map.census, map.voters, map.valid, map.blank, map.nullVotes,
    map.yesVotes, map.noVotes,
  );
  map.firstPartyCol = fixedMax + 1;
  return map;
}

function findHeaderRow(rows: Map<number, Map<number, string>>): number {
  for (let r = 1; r <= 12; r++) {
    const row = rows.get(r);
    if (!row) continue;
    for (const val of row.values()) {
      if (asciiUpper(val).includes('CODIGO DE PROVINCIA')) return r;
    }
  }
  return 6;
}

// ---------------------------------------------------------------------------
// Catalog entry type
// ---------------------------------------------------------------------------

interface CatalogEntry {
  kind: 'referendum' | 'congreso' | 'senado' | 'municipales' | 'cabildos' | 'europeas';
  ym: string;
  date: string;
  name: string;
  shortName: string;
  census: number;
  voters: number;
  turnout: number;
  valid: number;
  summaryUrl: string;
  specialHref?: string;
  top: { label: string; votes: number; seats?: number; share: number }[];
}

const catalog: CatalogEntry[] = [];

// ---------------------------------------------------------------------------
// 1. CONGRESO (PROV_02 + 02): All 16 general elections (1977–2023)
// ---------------------------------------------------------------------------

const COMUNIDAD_POR_PROVINCIA: Record<string, string> = JSON.parse(
  readFileSync(join(ROOT, 'src', 'data', '2019', 'generales', 'presencia.json'), 'utf8'),
).comunidadPorProvincia;

const SENATE_ISLANDS_TS = `const ISLAND_PROVINCES = new Set(['07', '35', '38']);
const ISLANDS: SenateConstituency[] = [
  { code: 'mallorca', name: 'Mallorca', province: '07', seats: 3, aliases: ['Eivissa-Formentera'] },
  { code: 'menorca', name: 'Menorca', province: '07', seats: 1 },
  { code: 'ibiza-formentera', name: 'Ibiza-Formentera', province: '07', seats: 1 },
  { code: 'gran-canaria', name: 'Gran Canaria', province: '35', seats: 3 },
  { code: 'fuerteventura', name: 'Fuerteventura', province: '35', seats: 1 },
  { code: 'lanzarote', name: 'Lanzarote', province: '35', seats: 1 },
  { code: 'tenerife', name: 'Tenerife', province: '38', seats: 3 },
  { code: 'la-palma', name: 'La Palma', province: '38', seats: 1 },
  { code: 'la-gomera', name: 'La Gomera', province: '38', seats: 1 },
  { code: 'el-hierro', name: 'El Hierro', province: '38', seats: 1 },
];`;

function createGeneralPages(meta: GeneralMeta): void {
  const dir = join(ROOT, 'src', 'pages', ...meta.id.split('/'));
  writeText(join(dir, 'index.astro'), `---\nreturn Astro.redirect('/${meta.id}/resultados/');\n---\n`);
  writeText(
    join(dir, 'resultados', 'index.astro'),
    `---\nimport GeneralResultsPage from '@/components/generales/GeneralResultsPage.astro';\n---\n\n<GeneralResultsPage electionId="${meta.id}" />\n`,
  );
  writeText(
    join(dir, 'simulador', 'index.astro'),
    `---\nimport GeneralSimulatorPage from '@/components/generales/GeneralSimulatorPage.astro';\n---\n\n<GeneralSimulatorPage electionId="${meta.id}" />\n`,
  );
  writeText(
    join(dir, 'calendario', 'index.astro'),
    `---\nimport CalendarPage from '@/components/calendar/CalendarPage.astro';\nimport { calendarEvents, ELECTION_DATE } from '@/data/${meta.id}/calendario';\nimport { election } from '@/data/${meta.id}/eleccion';\n---\n\n<CalendarPage\n  election={election}\n  calendarEvents={calendarEvents}\n  electionDate={ELECTION_DATE}\n/>\n`,
  );
  writeText(
    join(dir, 'halftone-sphere.svg.ts'),
    `import type { APIRoute } from 'astro';\nimport { sphereDots } from '@/lib/sphere';\nimport { renderSphereSvg } from '@/lib/sphere-svg';\n\nexport const GET: APIRoute = () => renderSphereSvg(sphereDots);\n`,
  );
}

async function processGeneralElections(): Promise<void> {
  console.log('\n[1/6] Processing Congreso de los Diputados (1977–2023)...');
  let prevState: {
    shortName: string;
    label: string;
    seats: Record<string, Record<string, number>>;
    shares: Record<string, Record<string, number>>;
    spainShares: Record<string, number>;
    partySeats: Record<string, number>;
  } | null = null;

  for (const meta of GENERAL_ELECTIONS) {
    const provZip = join(DESCARGAS, `PROV_02_${meta.ym}_1.zip`);
    if (!existsSync(provZip)) continue;

    const rows = await readInfoelectoralXlsxRows(provZip);
    const hdrRowNum = findHeaderRow(rows);
    const hdr = rows.get(hdrRowNum)!;
    const cols = detectColumns(hdr);
    const labelRow = rows.get(hdrRowNum - 1) ?? new Map<number, string>();

    // Party columns come in pairs: (Votos, Diputados)
    const partyCols: { col: number; label: string }[] = [];
    for (const [c, h] of [...hdr.entries()].sort((a, b) => a[0] - b[0])) {
      if (c < cols.firstPartyCol) continue;
      if (asciiUpper(h) === 'VOTOS') {
        const label = (labelRow.get(c) ?? labelRow.get(c + 1) ?? '').trim();
        if (label) partyCols.push({ col: c, label });
      }
    }

    const areas: {
      code: string;
      name: string;
      seats: number;
      counted: number;
      census: number;
      voters: number;
      null: number;
      blank: number;
      parties: { id: string; acronym: string; name: string; votes: number; seats: number; color: string }[];
    }[] = [];

    const spainVotes = new Map<string, number>();
    const spainSeats = new Map<string, number>();
    const spainMeta = new Map<string, { id: string; acronym: string; name: string; color: string }>();
    const seatsByProv: Record<string, Record<string, number>> = {};
    const sharesByProv: Record<string, Record<string, number>> = {};
    let totalCensus = 0;
    let totalVoters = 0;
    let totalValid = 0;

    for (const [r, row] of [...rows.entries()].sort((a, b) => a[0] - b[0])) {
      if (r <= hdrRowNum) continue;
      const rawProv = (row.get(cols.provCode) ?? '').trim();
      if (!/^\d+$/.test(rawProv)) continue;
      const code = rawProv.padStart(2, '0');
      const name = (row.get(cols.provName) ?? code).trim();
      const census = num(row.get(cols.census));
      const voters = num(row.get(cols.voters));
      const valid = num(row.get(cols.valid));
      const blank = num(row.get(cols.blank));
      const nullVotes = num(row.get(cols.nullVotes));

      const merged = new Map<string, { id: string; acronym: string; name: string; votes: number; seats: number; color: string }>();
      for (const pc of partyCols) {
        const v = num(row.get(pc.col));
        const s = num(row.get(pc.col + 1));
        if (v === 0 && s === 0) continue;
        const info = partyInfo(familyOf(pc.label, meta.year), pc.label, meta.year);
        const cur = merged.get(info.id) ?? { ...info, votes: 0, seats: 0 };
        cur.votes += v;
        cur.seats += s;
        merged.set(info.id, cur);
        if (!spainMeta.has(info.id)) spainMeta.set(info.id, info);
      }

      const parties = [...merged.values()].sort((a, b) => b.votes - a.votes);
      const areaSeats = parties.reduce((sum, p) => sum + p.seats, 0);
      areas.push({ code, name, seats: areaSeats, counted: 100, census, voters, null: nullVotes, blank, parties });

      totalCensus += census;
      totalVoters += voters;
      totalValid += valid;

      const pSeats: Record<string, number> = {};
      const pShares: Record<string, number> = {};
      for (const p of parties) {
        spainVotes.set(p.id, (spainVotes.get(p.id) ?? 0) + p.votes);
        spainSeats.set(p.id, (spainSeats.get(p.id) ?? 0) + p.seats);
        if (p.seats > 0) pSeats[p.id] = p.seats;
        if (valid > 0) pShares[p.id] = Math.round((p.votes / valid) * 10000) / 100;
      }
      seatsByProv[code] = pSeats;
      sharesByProv[code] = pShares;
    }

    const spainShares: Record<string, number> = {};
    const partySeatsObj: Record<string, number> = {};
    for (const [id, votes] of spainVotes) {
      if (totalValid > 0) spainShares[id] = Math.round((votes / totalValid) * 10000) / 100;
      const s = spainSeats.get(id) ?? 0;
      if (s > 0) partySeatsObj[id] = s;
    }

    const topParties = [...spainVotes.entries()]
      .map(([id, votes]) => ({
        id,
        acronym: spainMeta.get(id)!.acronym,
        name: spainMeta.get(id)!.name,
        color: spainMeta.get(id)!.color,
        votes,
        seats: spainSeats.get(id) ?? 0,
        share: totalValid > 0 ? Math.round((votes / totalValid) * 10000) / 100 : 0,
      }))
      .sort((a, b) => b.seats - a.seats || b.votes - a.votes);

    const espanaFeed = {
      format: 'electosfera-resultados/1',
      kind: 'definitivo',
      updatedAt: `${meta.date}T00:00:00.000Z`,
      counted: 100,
      areas,
    };

    // Always write normalized summary to `public/archivo/congreso/<ym>/resumen.json`
    const summaryUrl = `/archivo/congreso/${meta.ym}/resumen.json`;
    writeJson(join(ARCHIVO_OUT, 'congreso', meta.ym, 'resumen.json'), {
      ym: meta.ym,
      date: meta.date,
      shortName: meta.shortName,
      census: totalCensus,
      voters: totalVoters,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      valid: totalValid,
      parties: topParties.slice(0, 30),
      areas,
    });

    // Generate Electosfera special for 1977–2015
    if (meta.generateSpecial) {
      const dataDir = join(ROOT, 'src', 'data', ...meta.id.split('/'));
      const pubDatos = join(ROOT, 'public', ...meta.id.split('/'), 'resultados', 'datos');
      writeJson(join(pubDatos, 'espana.json'), espanaFeed, true);

      const withSeats = topParties.filter((p) => p.seats > 0).sort((a, b) => hemicycleKey(a.id) - hemicycleKey(b.id));
      const prevSeatsMap = prevState?.partySeats ?? {};

      writeText(
        join(dataDir, 'eleccion.ts'),
        `import type { ElectionInfo } from '@/lib/election-data';\n\nexport const election = {\n  id: '${meta.id}',\n  year: ${meta.year},\n  kind: 'generales',\n  place: 'España',\n  shortName: '${meta.shortName}',\n  name: 'Elecciones generales',\n  date: '${meta.date}',\n  longDate: '${meta.longDate}',\n  sections: ['generales'],\n} as const satisfies ElectionInfo;\n\nexport const electionLabel = \`\${election.name} · \${election.longDate}\`;\n`,
      );

      const congressLines = withSeats.map(
        (p) => `  { id: ${JSON.stringify(p.id)}, acronym: ${JSON.stringify(p.acronym)}, name: ${JSON.stringify(p.name)}, seatsNow: ${p.seats}, seats2023: ${p.seats}, color: ${JSON.stringify(p.color)} },`,
      );
      writeText(
        join(dataDir, 'congreso.ts'),
        `import type { CongressGroup } from '@/lib/election-data';\n\nexport const CONGRESS_SEATS = 350;\nexport const ABSOLUTE_MAJORITY = 176;\n\nexport const congressGroups: CongressGroup[] = [\n${congressLines.join('\n')}\n];\n`,
      );

      writeText(
        join(dataDir, 'senado.ts'),
        `import type { SenateGroup } from '@/lib/election-data';\n\nexport const SENATE_SEATS = 266;\nexport const SENATE_ELECTED_SEATS = 208;\nexport const SENATE_AUTONOMOUS_SEATS = 58;\nexport const SENATE_ABSOLUTE_MAJORITY = 134;\nexport const SENATE_THREE_FIFTHS = 160;\nexport const SENATE_TWO_THIRDS = 178;\n\nexport const senateGroups: SenateGroup[] = [];\n`,
      );

      writeText(
        join(dataDir, 'calendario.ts'),
        `import type { CalendarEvent, ScheduleItem } from '@/lib/election-data';\n\nexport const OFFICIAL_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';\nexport const OFFICIAL_RESULTS_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';\nexport const ELECTION_DAY_SCHEDULE: ScheduleItem[] = [];\nexport const OFFICIAL_EMAIL = 'infoelectoral@interior.es';\nexport const ELECTION_DATE = '${meta.date}';\nexport const calendarEvents: CalendarEvent[] = [];\n`,
      );

      writeJson(
        join(dataDir, 'resultados-previos.json'),
        {
          seats: prevState?.seats ?? {},
          shares: prevState?.shares ?? {},
          spainShares: prevState?.spainShares ?? {},
        },
        true,
      );

      // Keep the parties of an earlier run: the `presencia` step fills them from the results.
      const presencePath = join(dataDir, 'presencia.json');
      const previousPresence = existsSync(presencePath) ? JSON.parse(readFileSync(presencePath, 'utf8').replace(/^\uFEFF/, '')).partidos : {};
      writeJson(presencePath, { comunidadPorProvincia: COMUNIDAD_POR_PROVINCIA, partidos: previousPresence ?? {} }, true);

      const constituencySeats: Record<string, number> = {};
      for (const a of areas) constituencySeats[a.code] = a.seats;

      const resultsPartiesLines = withSeats.map((p) => {
        const ps = prevSeatsMap[p.id] ?? 0;
        return `  {\n    id: ${JSON.stringify(p.id)},\n    acronym: ${JSON.stringify(p.acronym)},\n    name: ${JSON.stringify(p.name)},\n    color: ${JSON.stringify(p.color)},\n    seats2023: ${ps},\n    seatsPrevious: ${ps},\n    aliases: [],\n  },`;
      });

      writeText(
        join(dataDir, 'resultados.ts'),
        `import previous from './resultados-previos.json';\nimport { OFFICIAL_RESULTS_SITE } from './calendario.ts';\nimport type { ResultsStatus, ResultsParty, SenateConstituency } from '@/lib/election-data';\n\nexport const resultsConfig = {\n  status: 'definitivo' as ResultsStatus,\n  opensAt: '${meta.date}T20:00:00+02:00',\n  feedUrl: '/resultados/datos/espana.json',\n  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',\n  municipalMapUrl: '/mapas/municipios/{provincia}.json',\n  refreshSeconds: 60,\n  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },\n} as const;\n\nexport const constituencySeats: Record<string, number> = ${JSON.stringify(constituencySeats)};\nexport const regionalAcronyms: Record<string, Record<string, string>> = {};\nexport const previousElection = { year: ${JSON.stringify(prevState?.shortName ?? '')}, label: ${JSON.stringify(prevState?.label ?? '')} } as const;\nexport const constituencySeatsPrevious: Record<string, Record<string, number>> = previous.seats;\nexport const constituencySharesPrevious: Record<string, Record<string, number>> = previous.shares;\nexport const spainSharesPrevious: Record<string, number> = previous.spainShares;\n\n${SENATE_ISLANDS_TS}\n\nexport const senateConstituencies: SenateConstituency[] = [\n  ...Object.keys(constituencySeats)\n    .filter((code) => !ISLAND_PROVINCES.has(code))\n    .map((code) => ({ code, name: code, province: code, seats: code === '51' || code === '52' ? 2 : 4 })),\n  ...ISLANDS,\n];\n\nexport const senateElectedSeats = senateConstituencies.reduce((sum, constituency) => sum + constituency.seats, 0);\n\nexport const resultsParties: ResultsParty[] = [\n${resultsPartiesLines.join('\n')}\n];\n\nexport const OTHER_PARTY_COLOR = '${OTHER_COLOR}';\n`,
      );

      createGeneralPages(meta);
    }

    // Process municipal Congress file (`02_<ym>_1.zip`) into `public/<id>/resultados/datos/municipios-<prov>.json` (for 1977–2015)
    // and `public/archivo/congreso/<ym>/municipios/<prov>.json` (for all 16)
    const muniZip = join(DESCARGAS, `02_${meta.ym}_1.zip`);
    if (existsSync(muniZip)) {
      const byProv = new Map<string, unknown[]>();
      let mHdrRow = 0;
      let mCols: ColMap | null = null;
      const partyLabels = new Map<number, string>();

      await streamInfoelectoralXlsx(muniZip, (rowNum, cells) => {
        if (mHdrRow === 0) {
          for (const val of cells.values()) {
            if (asciiUpper(val).includes('CODIGO DE PROVINCIA')) {
              mHdrRow = rowNum;
              mCols = detectColumns(cells);
              for (const [c, lbl] of cells.entries()) {
                if (c >= mCols.firstPartyCol && lbl.trim()) partyLabels.set(c, lbl.trim());
              }
              return;
            }
          }
          return;
        }
        if (!mCols || rowNum <= mHdrRow) return;
        const rawProv = (cells.get(mCols.provCode) ?? '').trim();
        const rawMuni = (cells.get(mCols.muniCode) ?? '').trim();
        if (!/^\d+$/.test(rawProv) || !/^\d+$/.test(rawMuni)) return;

        const prov = rawProv.padStart(2, '0');
        const ine = `${prov}${rawMuni.padStart(3, '0')}`;
        const name = (cells.get(mCols.muniName) ?? ine).trim();
        const merged = new Map<string, { id: string; acronym: string; name: string; votes: number; color: string }>();

        for (const [c, lbl] of partyLabels) {
          const v = num(cells.get(c));
          if (v === 0) continue;
          const info = partyInfo(familyOf(lbl, meta.year), lbl, meta.year);
          const cur = merged.get(info.id) ?? { ...info, votes: 0 };
          cur.votes += v;
          merged.set(info.id, cur);
        }

        const list = byProv.get(prov) ?? [];
        list.push({
          code: ine,
          name,
          seats: 0,
          counted: 100,
          census: num(cells.get(mCols.census)),
          voters: num(cells.get(mCols.voters)),
          null: num(cells.get(mCols.nullVotes)),
          blank: num(cells.get(mCols.blank)),
          parties: [...merged.values()].sort((a, b) => b.votes - a.votes),
        });
        byProv.set(prov, list);
      });

      for (const [prov, muniAreas] of byProv) {
        const feed = {
          format: 'electosfera-resultados/1',
          kind: 'definitivo',
          updatedAt: `${meta.date}T00:00:00.000Z`,
          province: prov,
          areas: muniAreas,
        };
        writeJson(join(ARCHIVO_OUT, 'congreso', meta.ym, 'municipios', `${prov}.json`), feed);
        if (meta.generateSpecial) {
          writeJson(join(ROOT, 'public', ...meta.id.split('/'), 'resultados', 'datos', `municipios-${prov}.json`), feed);
        }
      }
    }

    catalog.push({
      kind: 'congreso',
      ym: meta.ym,
      date: meta.date,
      name: `Elecciones generales ${meta.shortName}`,
      shortName: meta.shortName,
      census: totalCensus,
      voters: totalVoters,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      valid: totalValid,
      summaryUrl,
      specialHref: `/${meta.id}/`,
      top: topParties.slice(0, 5).map((p) => ({ label: p.acronym, votes: p.votes, seats: p.seats, share: p.share })),
    });

    prevState = {
      shortName: meta.shortName,
      label: meta.label,
      seats: seatsByProv,
      shares: sharesByProv,
      spainShares,
      partySeats: partySeatsObj,
    };

    const winner = topParties[0];
    console.log(`  ${meta.ym} (${meta.shortName}): ${winner.acronym} ${winner.seats} seats (${winner.share}%) · ${areas.length} provinces`);
  }
}

// ---------------------------------------------------------------------------
// 2. REFERÉNDUMS (`PROV_01_*` and `01_*`)
// ---------------------------------------------------------------------------

async function processReferendums(): Promise<void> {
  console.log('\n[2/6] Processing Referéndums (1976–2005)...');
  for (const [ym, meta] of Object.entries(REFERENDUM_META)) {
    const provZip = join(DESCARGAS, `PROV_01_${ym}_1.zip`);
    const muniZip = join(DESCARGAS, `01_${ym}_1.zip`);
    const srcZip = existsSync(muniZip) ? muniZip : provZip;
    if (!existsSync(srcZip)) continue;
    const isMuni = srcZip === muniZip;

    const byProv = new Map<string, { code: string; name: string; census: number; voters: number; valid: number; yes: number; no: number; blank: number; null: number }>();
    const muniByProv = new Map<string, unknown[]>();
    let hdrRow = 0;
    let cols: ColMap | null = null;

    await streamInfoelectoralXlsx(srcZip, (rowNum, cells) => {
      if (hdrRow === 0) {
        for (const val of cells.values()) {
          if (asciiUpper(val).includes('CODIGO DE PROVINCIA')) {
            hdrRow = rowNum;
            cols = detectColumns(cells);
            return;
          }
        }
        return;
      }
      if (!cols || rowNum <= hdrRow) return;
      const rawProv = (cells.get(cols.provCode) ?? '').trim();
      if (!/^\d+$/.test(rawProv)) return;
      const prov = rawProv.padStart(2, '0');
      const provName = (cells.get(cols.provName) ?? prov).trim();
      const census = num(cells.get(cols.census));
      const voters = num(cells.get(cols.voters));
      const valid = num(cells.get(cols.valid));
      const blank = num(cells.get(cols.blank));
      const nullVotes = num(cells.get(cols.nullVotes));
      const yes = num(cells.get(cols.yesVotes));
      const no = num(cells.get(cols.noVotes));

      const agg = byProv.get(prov) ?? { code: prov, name: provName, census: 0, voters: 0, valid: 0, yes: 0, no: 0, blank: 0, null: 0 };
      agg.census += census;
      agg.voters += voters;
      agg.valid += valid;
      agg.yes += yes;
      agg.no += no;
      agg.blank += blank;
      agg.null += nullVotes;
      byProv.set(prov, agg);

      if (isMuni && cols.muniCode > 0) {
        const rawMuni = (cells.get(cols.muniCode) ?? '').trim();
        if (/^\d+$/.test(rawMuni)) {
          const list = muniByProv.get(prov) ?? [];
          list.push({
            code: `${prov}${rawMuni.padStart(3, '0')}`,
            name: (cells.get(cols.muniName) ?? '').trim(),
            census, voters, valid, yes, no, blank, null: nullVotes,
          });
          muniByProv.set(prov, list);
        }
      }
    });

    const provinces = [...byProv.values()].sort((a, b) => a.code.localeCompare(b.code));
    const totals = provinces.reduce(
      (acc, p) => ({
        census: acc.census + p.census,
        voters: acc.voters + p.voters,
        valid: acc.valid + p.valid,
        yes: acc.yes + p.yes,
        no: acc.no + p.no,
        blank: acc.blank + p.blank,
        null: acc.null + p.null,
      }),
      { census: 0, voters: 0, valid: 0, yes: 0, no: 0, blank: 0, null: 0 },
    );

    const summaryUrl = `/archivo/referendum/${ym}/resumen.json`;
    writeJson(join(ARCHIVO_OUT, 'referendum', ym, 'resumen.json'), {
      ym,
      date: meta.date,
      name: meta.name,
      shortName: meta.shortName,
      ...totals,
      turnout: totals.census > 0 ? Math.round((totals.voters / totals.census) * 10000) / 100 : 0,
      yesShare: totals.valid > 0 ? Math.round((totals.yes / totals.valid) * 10000) / 100 : 0,
      noShare: totals.valid > 0 ? Math.round((totals.no / totals.valid) * 10000) / 100 : 0,
      provinces,
    });

    for (const [prov, munis] of muniByProv) {
      writeJson(join(ARCHIVO_OUT, 'referendum', ym, 'municipios', `${prov}.json`), { ym, province: prov, areas: munis });
    }

    catalog.push({
      kind: 'referendum',
      ym,
      date: meta.date,
      name: meta.name,
      shortName: meta.shortName,
      census: totals.census,
      voters: totals.voters,
      turnout: totals.census > 0 ? Math.round((totals.voters / totals.census) * 10000) / 100 : 0,
      valid: totals.valid,
      summaryUrl,
      top: [
        { label: 'SÍ', votes: totals.yes, share: totals.valid > 0 ? Math.round((totals.yes / totals.valid) * 10000) / 100 : 0 },
        { label: 'NO', votes: totals.no, share: totals.valid > 0 ? Math.round((totals.no / totals.valid) * 10000) / 100 : 0 },
      ],
    });
    console.log(`  ${ym} (${meta.shortName}): SÍ ${(totals.yes / totals.valid * 100).toFixed(1)}% · NO ${(totals.no / totals.valid * 100).toFixed(1)}%`);
  }
}

// ---------------------------------------------------------------------------
// 3. PARLAMENTO EUROPEO (`07_*` + `PROV_07_*`, 1987–2024)
// ---------------------------------------------------------------------------

async function processEuropean(): Promise<void> {
  console.log('\n[3/6] Processing Parlamento Europeo (1987–2024)...');
  const files = readdirSync(DESCARGAS).filter((f) => /^07_\d{6}_1\.zip$/.test(f)).sort();

  for (const file of files) {
    const ym = file.slice(3, 9);
    const year = Number(ym.slice(0, 4));
    const date = EUROPEAN_DATES[ym] ?? `${year}-${ym.slice(4, 6)}-01`;
    const zipPath = join(DESCARGAS, file);

    let hdrRow = 0;
    let cols: ColMap | null = null;
    const partyLabels = new Map<number, string>();
    const spainVotes = new Map<string, { label: string; votes: number }>();
    const provAgg = new Map<string, { code: string; name: string; census: number; voters: number; valid: number; blank: number; null: number; votes: Map<string, number> }>();
    const muniByProv = new Map<string, unknown[]>();
    let totalCensus = 0;
    let totalVoters = 0;
    let totalValid = 0;

    await streamInfoelectoralXlsx(zipPath, (rowNum, cells) => {
      if (hdrRow === 0) {
        for (const val of cells.values()) {
          if (asciiUpper(val).includes('CODIGO DE PROVINCIA')) {
            hdrRow = rowNum;
            cols = detectColumns(cells);
            for (const [c, lbl] of cells.entries()) {
              if (c >= cols.firstPartyCol && lbl.trim()) partyLabels.set(c, lbl.trim());
            }
            return;
          }
        }
        return;
      }
      if (!cols || rowNum <= hdrRow) return;
      const rawProv = (cells.get(cols.provCode) ?? '').trim();
      const rawMuni = (cells.get(cols.muniCode) ?? '').trim();
      if (!/^\d+$/.test(rawProv) || !/^\d+$/.test(rawMuni)) return;

      const prov = rawProv.padStart(2, '0');
      const provName = (cells.get(cols.provName) ?? prov).trim();
      const census = num(cells.get(cols.census));
      const voters = num(cells.get(cols.voters));
      const valid = num(cells.get(cols.valid));
      const blank = num(cells.get(cols.blank));
      const nullVotes = num(cells.get(cols.nullVotes));

      totalCensus += census;
      totalVoters += voters;
      totalValid += valid;

      const pAgg = provAgg.get(prov) ?? { code: prov, name: provName, census: 0, voters: 0, valid: 0, blank: 0, null: 0, votes: new Map() };
      pAgg.census += census;
      pAgg.voters += voters;
      pAgg.valid += valid;
      pAgg.blank += blank;
      pAgg.null += nullVotes;
      provAgg.set(prov, pAgg);

      const muniParties: [string, number][] = [];
      for (const [c, lbl] of partyLabels) {
        const v = num(cells.get(c));
        if (v === 0) continue;
        muniParties.push([lbl, v]);
        pAgg.votes.set(lbl, (pAgg.votes.get(lbl) ?? 0) + v);
        const cur = spainVotes.get(lbl) ?? { label: lbl, votes: 0 };
        cur.votes += v;
        spainVotes.set(lbl, cur);
      }
      muniParties.sort((a, b) => b[1] - a[1]);

      const mList = muniByProv.get(prov) ?? [];
      mList.push({
        code: `${prov}${rawMuni.padStart(3, '0')}`,
        name: (cells.get(cols.muniName) ?? '').trim(),
        census, voters, valid, blank, null: nullVotes,
        parties: muniParties.slice(0, 12),
      });
      muniByProv.set(prov, mList);
    });

    const ranked = [...spainVotes.values()]
      .sort((a, b) => b.votes - a.votes)
      .map((p) => ({
        label: p.label,
        votes: p.votes,
        share: totalValid > 0 ? Math.round((p.votes / totalValid) * 10000) / 100 : 0,
      }));

    const provinces = [...provAgg.values()]
      .sort((a, b) => a.code.localeCompare(b.code))
      .map((p) => ({
        code: p.code,
        name: p.name,
        census: p.census,
        voters: p.voters,
        valid: p.valid,
        blank: p.blank,
        null: p.null,
        parties: [...p.votes.entries()].sort((a, b) => b[1] - a[1]).slice(0, 15).map(([label, votes]) => ({ label, votes })),
      }));

    const summaryUrl = `/archivo/europeas/${ym}/resumen.json`;
    writeJson(join(ARCHIVO_OUT, 'europeas', ym, 'resumen.json'), {
      ym, date, year,
      census: totalCensus, voters: totalVoters, valid: totalValid,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      parties: ranked.slice(0, 30),
      provinces,
    });

    for (const [prov, munis] of muniByProv) {
      writeJson(join(ARCHIVO_OUT, 'europeas', ym, 'municipios', `${prov}.json`), { ym, province: prov, areas: munis });
    }

    catalog.push({
      kind: 'europeas',
      ym,
      date,
      name: `Elecciones al Parlamento Europeo ${year}`,
      shortName: `PE ${year}`,
      census: totalCensus,
      voters: totalVoters,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      valid: totalValid,
      summaryUrl,
      top: ranked.slice(0, 5),
    });
    console.log(`  ${ym} (PE ${year}): ${ranked[0]?.label} ${ranked[0]?.share}% · ${provinces.length} provinces`);
  }
}

// ---------------------------------------------------------------------------
// 4. CABILDOS INSULARES (`06_*`, 1987–2023)
// ---------------------------------------------------------------------------

const ISLANDS: Record<string, string[]> = {
  Lanzarote: ['Arrecife', 'Haría', 'San Bartolomé', 'Teguise', 'Tinajo', 'Tías', 'Yaiza'],
  Fuerteventura: ['Antigua', 'Betancuria', 'La Oliva', 'Pájara', 'Puerto del Rosario', 'Tuineje'],
  'Gran Canaria': [
    'Agaete', 'Agüimes', 'Artenara', 'Arucas', 'Firgas', 'Gáldar', 'Ingenio', 'Mogán', 'Moya',
    'Las Palmas de Gran Canaria', 'San Bartolomé de Tirajana', 'La Aldea de San Nicolás', 'San Nicolás de Tolentino',
    'Santa Brígida', 'Santa Lucía de Tirajana', 'Santa María de Guía de Gran Canaria', 'Tejeda', 'Telde', 'Teror',
    'Valsequillo de Gran Canaria', 'Valleseco', 'Vega de San Mateo',
  ],
  Tenerife: [
    'Adeje', 'Arafo', 'Arico', 'Arona', 'Buenavista del Norte', 'Candelaria', 'Fasnia', 'Garachico',
    'La Guancha', 'Guía de Isora', 'Güímar', 'Icod de los Vinos', 'San Cristóbal de La Laguna',
    'La Matanza de Acentejo', 'La Orotava', 'Puerto de la Cruz', 'Los Realejos', 'El Rosario',
    'San Juan de la Rambla', 'San Miguel de Abona', 'Santa Cruz de Tenerife', 'Santa Úrsula',
    'Santiago del Teide', 'El Sauzal', 'Los Silos', 'Tacoronte', 'El Tanque', 'Tegueste', 'La Victoria de Acentejo',
    'Vilaflor de Chasna', 'Vilaflor', 'Granadilla de Abona',
  ],
  'La Palma': [
    'Barlovento', 'Breña Alta', 'Breña Baja', 'Fuencaliente de la Palma', 'Garafía', 'Los Llanos de Aridane',
    'El Paso', 'Puntagorda', 'Puntallana', 'San Andrés y Sauces', 'Santa Cruz de la Palma', 'Tazacorte',
    'Tijarafe', 'Villa de Mazo',
  ],
  'La Gomera': ['Agulo', 'Alajeró', 'Hermigua', 'San Sebastián de la Gomera', 'Valle Gran Rey', 'Vallehermoso'],
  'El Hierro': ['Frontera', 'Valverde', 'El Pinar de El Hierro'],
};

const MUNI_TO_ISLAND = new Map<string, string>();
for (const [island, names] of Object.entries(ISLANDS)) {
  for (const n of names) MUNI_TO_ISLAND.set(asciiUpper(n), island);
}

async function processCabildos(): Promise<void> {
  console.log('\n[4/6] Processing Cabildos Insulares (1987–2023)...');
  const files = readdirSync(DESCARGAS).filter((f) => /^06_\d{6}_1\.zip$/.test(f)).sort();

  for (const file of files) {
    const ym = file.slice(3, 9);
    const year = Number(ym.slice(0, 4));
    const date = MUNICIPAL_DATES[ym] ?? `${year}-${ym.slice(4, 6)}-01`;
    const rows = await readInfoelectoralXlsxRows(join(DESCARGAS, file));
    const hdrRow = findHeaderRow(rows);
    const hdr = rows.get(hdrRow)!;
    const cols = detectColumns(hdr);

    const partyLabels = new Map<number, string>();
    for (const [c, lbl] of hdr.entries()) {
      if (c >= cols.firstPartyCol && lbl.trim()) partyLabels.set(c, lbl.trim());
    }

    const islands = new Map<string, { island: string; municipalities: number; census: number; voters: number; valid: number; votes: Map<string, number> }>();
    const municipalities: unknown[] = [];
    const totalVotes = new Map<string, number>();
    let totalCensus = 0;
    let totalVoters = 0;
    let totalValid = 0;

    for (const [r, row] of [...rows.entries()].sort((a, b) => a[0] - b[0])) {
      if (r <= hdrRow) continue;
      const rawProv = (row.get(cols.provCode) ?? '').trim();
      const rawMuni = (row.get(cols.muniCode) ?? '').trim();
      if (!/^\d+$/.test(rawProv) || !/^\d+$/.test(rawMuni)) continue;

      const name = (row.get(cols.muniName) ?? '').trim();
      const island = MUNI_TO_ISLAND.get(asciiUpper(name)) ?? (rawProv === '35' ? 'Las Palmas' : 'Santa Cruz de Tenerife');
      const census = num(row.get(cols.census));
      const voters = num(row.get(cols.voters));
      const valid = num(row.get(cols.valid));

      totalCensus += census;
      totalVoters += voters;
      totalValid += valid;

      const isl = islands.get(island) ?? { island, municipalities: 0, census: 0, voters: 0, valid: 0, votes: new Map() };
      isl.municipalities += 1;
      isl.census += census;
      isl.voters += voters;
      isl.valid += valid;
      islands.set(island, isl);

      const cand: Record<string, number> = {};
      for (const [c, lbl] of partyLabels) {
        const v = num(row.get(c));
        if (v === 0) continue;
        cand[lbl] = v;
        isl.votes.set(lbl, (isl.votes.get(lbl) ?? 0) + v);
        totalVotes.set(lbl, (totalVotes.get(lbl) ?? 0) + v);
      }

      municipalities.push({
        code: `${rawProv.padStart(2, '0')}${rawMuni.padStart(3, '0')}`,
        name, island, census, voters, valid, candidaturas: cand,
      });
    }

    const ranked = [...totalVotes.entries()]
      .sort((a, b) => b[1] - a[1])
      .map(([label, votes]) => ({ label, votes, share: totalValid > 0 ? Math.round((votes / totalValid) * 10000) / 100 : 0 }));

    const summaryUrl = `/archivo/cabildos/${ym}/resumen.json`;
    writeJson(join(ARCHIVO_OUT, 'cabildos', ym, 'resumen.json'), {
      ym, date, year,
      census: totalCensus, voters: totalVoters, valid: totalValid,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      islands: [...islands.values()].map((i) => ({
        island: i.island,
        municipalities: i.municipalities,
        census: i.census,
        voters: i.voters,
        valid: i.valid,
        parties: [...i.votes.entries()].sort((a, b) => b[1] - a[1]).slice(0, 12).map(([label, votes]) => ({ label, votes })),
      })),
      municipalities,
    });

    catalog.push({
      kind: 'cabildos',
      ym, date,
      name: `Cabildos Insulares ${year}`,
      shortName: `Cabildos ${year}`,
      census: totalCensus, voters: totalVoters, valid: totalValid,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      summaryUrl,
      top: ranked.slice(0, 5),
    });
    console.log(`  ${ym} (Cabildos ${year}): ${ranked[0]?.label} ${ranked[0]?.share}% · ${municipalities.length} municipalities`);
  }
}

// ---------------------------------------------------------------------------
// 4b. PRESENCIA (1977–2011): where each party with a program page ran, from the official results
// ---------------------------------------------------------------------------

/** Elections without an official list of candidacies: from 2015 on, `presencia.json` comes from the proclamations. */
const PRESENCE_FROM_RESULTS = GENERAL_ELECTIONS.filter((meta) => meta.year <= 2011);

/** Province codes where each results party got votes in one chamber, read from the Infoelectoral files. */
async function provincesWithVotes(ym: string, year: number, senate: boolean): Promise<Map<string, Set<string>>> {
  const byParty = new Map<string, Set<string>>();
  const zipPath = join(DESCARGAS, `PROV_${senate ? '03' : '02'}_${ym}_1.zip`);
  if (!existsSync(zipPath)) return byParty;
  const add = (label: string, code: string) => {
    const { id } = partyInfo(familyOf(label, year), label, year);
    if (!byParty.has(id)) byParty.set(id, new Set());
    byParty.get(id)!.add(code);
  };
  const rows = await readInfoelectoralXlsxRows(zipPath);
  const hdrRow = findHeaderRow(rows);
  const hdr = rows.get(hdrRow)!;
  const cols = detectColumns(hdr);
  const labelRow = rows.get(hdrRow - 1) ?? new Map<number, string>();
  // Congress: one (Votos, Diputados) pair per party, with the label on the row above.
  // Senate: one column per candidate, with the party acronym in the header row.
  const partyCols: { col: number; label: string }[] = [];
  for (const [c, h] of [...hdr.entries()].sort((a, b) => a[0] - b[0])) {
    if (c < cols.firstPartyCol) continue;
    if (senate) {
      if (h.trim()) partyCols.push({ col: c, label: h.trim() });
    } else if (asciiUpper(h) === 'VOTOS') {
      const label = (labelRow.get(c) ?? labelRow.get(c + 1) ?? '').trim();
      if (label) partyCols.push({ col: c, label });
    }
  }
  for (const [r, row] of rows) {
    if (r <= hdrRow) continue;
    const rawProv = (row.get(cols.provCode) ?? '').trim();
    if (!/^\d+$/.test(rawProv)) continue;
    const code = rawProv.padStart(2, '0');
    for (const pc of partyCols) {
      if (num(row.get(pc.col)) > 0) add(pc.label, code);
    }
  }
  // From 1986 on, the provincial Senate file has only totals: the candidates are in the municipal file.
  const municipalZip = join(DESCARGAS, `03_${ym}_1.zip`);
  if (senate && partyCols.length === 0 && existsSync(municipalZip)) {
    let mHdrRow = 0;
    let mCols: ColMap | null = null;
    const labels = new Map<number, string>();
    await streamInfoelectoralXlsx(municipalZip, (rowNum, cells) => {
      if (mHdrRow === 0) {
        if ([...cells.values()].some((val) => asciiUpper(val).includes('CODIGO DE PROVINCIA'))) {
          mHdrRow = rowNum;
          mCols = detectColumns(cells);
          for (const [c, label] of cells) if (c >= mCols.firstPartyCol && label.trim()) labels.set(c, label.trim());
        }
        return;
      }
      const rawProv = (cells.get(mCols!.provCode) ?? '').trim();
      if (!/^\d+$/.test(rawProv)) return;
      const code = rawProv.padStart(2, '0');
      for (const [c, label] of labels) if (num(cells.get(c)) > 0) add(label, code);
    });
  }
  return byParty;
}

async function processPresence(): Promise<void> {
  console.log('\n[4b] Filling presencia.json of 1977–2011 from the provincial results...');
  for (const meta of PRESENCE_FROM_RESULTS) {
    const dataDir = join(ROOT, 'src', 'data', ...meta.id.split('/'));
    const presencePath = join(dataDir, 'presencia.json');
    const programsDir = join(dataDir, 'programas');
    if (!existsSync(presencePath) || !existsSync(programsDir)) continue;

    const congress = await provincesWithVotes(meta.ym, meta.year, false);
    const senate = await provincesWithVotes(meta.ym, meta.year, true);
    if (congress.size === 0) {
      console.warn(`  ${meta.id}: no Congress results file, skipped`);
      continue;
    }

    const presence = JSON.parse(readFileSync(presencePath, 'utf8').replace(/^\uFEFF/, '')) as {
      comunidadPorProvincia: Record<string, string>;
      partidos: Record<string, unknown>;
    };
    const partidos: Record<string, { ambito: 'estatal' | 'autonomico'; comunidades: string[]; congreso: string[]; senado: string[] }> = {};
    const programFiles = readdirSync(programsDir).filter((name) => name.endsWith('.json')).sort();
    for (const name of programFiles) {
      const program = JSON.parse(readFileSync(join(programsDir, name), 'utf8').replace(/^\uFEFF/, '')) as {
        id: string;
        comunidad?: string;
        resultados?: string[];
      };
      const resultsIds = program.resultados ?? [program.id];
      const union = (source: Map<string, Set<string>>) =>
        [...new Set(resultsIds.flatMap((id) => [...(source.get(id) ?? [])]))].sort();
      const congreso = union(congress);
      const senado = union(senate);
      if (congreso.length === 0 && senado.length === 0) {
        console.warn(`  ${meta.id}: ${program.id} got no votes in any province`);
        continue;
      }
      const comunidades = [...new Set([...congreso, ...senado].map((code) => presence.comunidadPorProvincia[code]).filter(Boolean))];
      partidos[program.id] = { ambito: program.comunidad ? 'autonomico' : 'estatal', comunidades, congreso, senado };
    }

    writeJson(presencePath, { comunidadPorProvincia: presence.comunidadPorProvincia, partidos }, true);
    const summary = Object.entries(partidos).map(([id, p]) => `${id} ${p.congreso.length}/${p.senado.length}`).join(' · ');
    console.log(`  ${meta.id}: ${summary}`);
  }
}

// ---------------------------------------------------------------------------
// 5. SENADO (`PROV_03_*`, 1977–2023)
// ---------------------------------------------------------------------------

async function processSenate(): Promise<void> {
  console.log('\n[5/6] Processing Senado provincial summaries (1977–2023)...');
  const files = readdirSync(DESCARGAS).filter((f) => /^PROV_03_\d{6}_1\.zip$/.test(f)).sort();

  for (const file of files) {
    const ym = file.slice(8, 14);
    const meta = GENERAL_ELECTIONS.find((g) => g.ym === ym);
    const date = meta?.date ?? `${ym.slice(0, 4)}-${ym.slice(4, 6)}-01`;
    const shortName = meta?.shortName ?? ym;

    const rows = await readInfoelectoralXlsxRows(join(DESCARGAS, file));
    const hdrRow = findHeaderRow(rows);
    const hdr = rows.get(hdrRow)!;
    const cols = detectColumns(hdr);

    let totalCensus = 0;
    let totalVoters = 0;
    let totalValid = 0;
    const areas: { code: string; name: string; census: number; voters: number; valid: number; blank: number; null: number }[] = [];

    for (const [r, row] of [...rows.entries()].sort((a, b) => a[0] - b[0])) {
      if (r <= hdrRow) continue;
      const rawProv = (row.get(cols.provCode) ?? '').trim();
      if (!/^\d+$/.test(rawProv)) continue;
      const code = rawProv.padStart(2, '0');
      const name = (row.get(cols.provName) ?? code).trim();
      const census = num(row.get(cols.census));
      const voters = num(row.get(cols.voters));
      const valid = num(row.get(cols.valid));
      const blank = num(row.get(cols.blank));
      const nullVotes = num(row.get(cols.nullVotes));
      totalCensus += census;
      totalVoters += voters;
      totalValid += valid;
      areas.push({ code, name, census, voters, valid, blank, null: nullVotes });
    }

    const summaryUrl = `/archivo/senado/${ym}/resumen.json`;
    writeJson(join(ARCHIVO_OUT, 'senado', ym, 'resumen.json'), {
      ym, date, shortName,
      census: totalCensus, voters: totalVoters, valid: totalValid,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      areas,
    });

    catalog.push({
      kind: 'senado',
      ym, date,
      name: `Senado ${shortName}`,
      shortName: `Senado ${shortName}`,
      census: totalCensus, voters: totalVoters, valid: totalValid,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      summaryUrl,
      top: [],
    });
    console.log(`  ${ym} (Senado ${shortName}): ${areas.length} constituencies · turnout ${totalCensus > 0 ? ((totalVoters / totalCensus) * 100).toFixed(1) : '0.0'}%`);
  }
}

// ---------------------------------------------------------------------------
// 6. MUNICIPALES (`04_*`, 1987–2023, streamed!)
// ---------------------------------------------------------------------------

async function processMunicipal(): Promise<void> {
  console.log('\n[6/6] Processing Municipales (1987–2023, streaming)...');
  const files = readdirSync(DESCARGAS).filter((f) => /^04_\d{6}_1\.zip$/.test(f)).sort();

  for (const file of files) {
    const t0 = Date.now();
    const ym = file.slice(3, 9);
    const year = Number(ym.slice(0, 4));
    const date = MUNICIPAL_DATES[ym] ?? `${year}-${ym.slice(4, 6)}-01`;
    const zipPath = join(DESCARGAS, file);

    let hdrRow = 0;
    let cols: ColMap | null = null;
    const partyCols = new Map<number, { label: string; isSeats: boolean }>();
    const partyNames = new Map<number, string>();
    const spainVotes = new Map<string, number>();
    const spainSeats = new Map<string, number>();
    const provAgg = new Map<string, { code: string; name: string; municipalities: number; census: number; voters: number; valid: number }>();
    const muniByProv = new Map<string, unknown[]>();
    let totalCensus = 0;
    let totalVoters = 0;
    let totalValid = 0;
    let muniCount = 0;

    let prevRowCells: Map<number, string> | null = null;

    await streamInfoelectoralXlsx(zipPath, (rowNum, cells) => {
      if (hdrRow === 0) {
        let isHdr = false;
        for (const val of cells.values()) {
          if (asciiUpper(val).includes('CODIGO DE PROVINCIA')) {
            isHdr = true;
            break;
          }
        }
        if (!isHdr) {
          prevRowCells = cells;
          return;
        }
        hdrRow = rowNum;
        cols = detectColumns(cells);
        // Detect whether columns alternate (Votos, Concejales) or are single vote columns
        for (const [c, raw] of cells.entries()) {
          if (c < cols.firstPartyCol) continue;
          const up = asciiUpper(raw);
          if (up === 'VOTOS' || up === 'CONCEJALES' || up === 'DIPUTADOS') {
            const lbl = (prevRowCells?.get(c) ?? prevRowCells?.get(c - 1) ?? '').trim();
            if (lbl) {
              partyCols.set(c, { label: lbl, isSeats: up !== 'VOTOS' });
              if (up === 'VOTOS') partyNames.set(c, lbl);
            }
          } else if (raw.trim()) {
            partyCols.set(c, { label: raw.trim(), isSeats: false });
            partyNames.set(c, raw.trim());
          }
        }
        return;
      }

      if (!cols || rowNum <= hdrRow) return;
      const rawProv = (cells.get(cols.provCode) ?? '').trim();
      const rawMuni = (cells.get(cols.muniCode) ?? '').trim();
      if (!/^\d+$/.test(rawProv) || !/^\d+$/.test(rawMuni)) return;

      const prov = rawProv.padStart(2, '0');
      const provName = (cells.get(cols.provName) ?? prov).trim();
      const census = num(cells.get(cols.census));
      const voters = num(cells.get(cols.voters));
      const valid = num(cells.get(cols.valid));

      muniCount += 1;
      totalCensus += census;
      totalVoters += voters;
      totalValid += valid;

      const pAgg = provAgg.get(prov) ?? { code: prov, name: provName, municipalities: 0, census: 0, voters: 0, valid: 0 };
      pAgg.municipalities += 1;
      pAgg.census += census;
      pAgg.voters += voters;
      pAgg.valid += valid;
      provAgg.set(prov, pAgg);

      const muniParties = new Map<string, { votes: number; seats: number }>();
      for (const [c, val] of cells.entries()) {
        if (c < cols.firstPartyCol) continue;
        const n = num(val);
        if (n === 0) continue;
        const meta = partyCols.get(c);
        if (!meta) continue;
        const cur = muniParties.get(meta.label) ?? { votes: 0, seats: 0 };
        if (meta.isSeats) {
          cur.seats += n;
          spainSeats.set(meta.label, (spainSeats.get(meta.label) ?? 0) + n);
        } else {
          cur.votes += n;
          spainVotes.set(meta.label, (spainVotes.get(meta.label) ?? 0) + n);
        }
        muniParties.set(meta.label, cur);
      }

      const topMuni = [...muniParties.entries()]
        .sort((a, b) => b[1].seats - a[1].seats || b[1].votes - a[1].votes)
        .slice(0, 10)
        .map(([label, d]) => (d.seats > 0 ? [label, d.votes, d.seats] : [label, d.votes]));

      const list = muniByProv.get(prov) ?? [];
      list.push({
        code: `${prov}${rawMuni.padStart(3, '0')}`,
        name: (cells.get(cols.muniName) ?? '').trim(),
        census, voters, valid,
        parties: topMuni,
      });
      muniByProv.set(prov, list);
    });

    const ranked = [...spainVotes.entries()]
      .sort((a, b) => b[1] - a[1])
      .slice(0, 40)
      .map(([label, votes]) => ({
        label,
        votes,
        seats: spainSeats.get(label) ?? undefined,
        share: totalValid > 0 ? Math.round((votes / totalValid) * 10000) / 100 : 0,
      }));

    const summaryUrl = `/archivo/municipales/${ym}/resumen.json`;
    writeJson(join(ARCHIVO_OUT, 'municipales', ym, 'resumen.json'), {
      ym, date, year, municipalities: muniCount,
      census: totalCensus, voters: totalVoters, valid: totalValid,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      parties: ranked,
      provinces: [...provAgg.values()].sort((a, b) => a.code.localeCompare(b.code)),
    });

    for (const [prov, munis] of muniByProv) {
      writeJson(join(ARCHIVO_OUT, 'municipales', ym, 'municipios', `${prov}.json`), { ym, province: prov, areas: munis });
    }

    catalog.push({
      kind: 'municipales',
      ym, date,
      name: `Elecciones municipales ${year}`,
      shortName: `Mun. ${year}`,
      census: totalCensus, voters: totalVoters, valid: totalValid,
      turnout: totalCensus > 0 ? Math.round((totalVoters / totalCensus) * 10000) / 100 : 0,
      summaryUrl,
      top: ranked.slice(0, 5),
    });
    console.log(`  ${ym} (Mun. ${year}): ${muniCount} municipalities in ${((Date.now() - t0) / 1000).toFixed(1)}s · top: ${ranked[0]?.label ?? '-'}`);
  }
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------

async function main(): Promise<void> {
  if (!existsSync(DESCARGAS)) {
    throw new Error(`Missing directory: ${DESCARGAS}`);
  }
  const t0 = Date.now();
  if (!ONLY_ARG || ONLY_ARG === 'generales') await processGeneralElections();
  if (!ONLY_ARG || ONLY_ARG === 'referendum') await processReferendums();
  if (!ONLY_ARG || ONLY_ARG === 'europeas') await processEuropean();
  if (!ONLY_ARG || ONLY_ARG === 'cabildos') await processCabildos();
  if (!ONLY_ARG || ONLY_ARG === 'senado') await processSenate();
  if (!ONLY_ARG || ONLY_ARG === 'generales' || ONLY_ARG === 'presencia') await processPresence();
  if (!ONLY_ARG || ONLY_ARG === 'municipales') await processMunicipal();

  if (ONLY_ARG === 'presencia') return;
  const catalogPath = join(ARCHIVO_OUT, 'catalogo.json');
  let merged = catalog;
  if (ONLY_ARG && existsSync(catalogPath)) {
    const existing: CatalogEntry[] = JSON.parse(readFileSync(catalogPath, 'utf8')).elections ?? [];
    const updatedKeys = new Set(catalog.map((e) => `${e.kind}:${e.ym}`));
    merged = [...existing.filter((e) => !updatedKeys.has(`${e.kind}:${e.ym}`)), ...catalog];
  }
  merged.sort((a, b) => b.date.localeCompare(a.date) || a.kind.localeCompare(b.kind));
  writeJson(catalogPath, {
    generatedAt: new Date().toISOString(),
    source: 'Ministerio del Interior (Infoelectoral)',
    license: {
      name: 'CC BY 4.0',
      url: 'https://publications.europa.eu/resource/authority/licence/CC_BY_4_0',
    },
    count: merged.length,
    elections: merged,
  }, true);

  console.log(`\nDone: ${catalog.length} elections processed (${merged.length} total in catalog) in ${((Date.now() - t0) / 1000).toFixed(1)}s -> public/archivo/catalogo.json`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
