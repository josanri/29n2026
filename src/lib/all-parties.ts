/**
 * Unified directory of political parties across all elections in Electosfera (1977–2026):
 *   - General elections 2015–2026 from `partyHistories()` (with program links, measures, Congress & Senate seats).
 *   - Historical general elections 1977–2015 from `public/archivo/congreso/<ym>/resumen.json`.
 *   - European Parliament (1987–2024, with exact D'Hondt MEP seats), Municipal (1987–2023), and Cabildos Insulares (1987–2023)
 *     from `public/archivo/<kind>/<ym>/resumen.json`.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { compareText } from './format';
import { partyHistories, type PartyElectionEntry } from './party-history';
import {
  EUROPEAN_PROGRAM_ELECTIONS,
  MUNICIPAL_PROGRAM_ELECTIONS,
  municipalPrograms,
  type EuropeanProgramElectionId,
  type MunicipalProgramElectionId,
} from './program-election';
import { announcedMeasures } from './programs';
import { routesFor } from './routes';

export type ArchivePartyKind = 'generales' | 'europeas' | 'municipales' | 'cabildos';

export interface PartyAppearance {
  kind: ArchivePartyKind;
  ym: string;
  year: number;
  date: string;
  shortLabel: string;
  href: string;
  votes: number;
  seats: number;
  senateSeats: number;
  share: number;
  measureCount: number;
  hasProgram: boolean;
  /** Rich Electosfera entry when available (2015–2026 general elections). */
  historyEntry?: PartyElectionEntry;
  /** The program of a municipal election, when the site has analysed it (`src/lib/program-election.ts`). */
  municipalProgram?: { acronym: string; partyName: string; name: string; href: string; measuresHref: string };
}

export interface UnifiedParty {
  id: string;
  /** Original `PartyHistory` ids that map to this canonical party (so legacy `/partidos/<id>/` routes still work). */
  aliases: string[];
  acronym: string;
  name: string;
  color: string;
  lightColor?: string;
  region?: string;
  profileHref: string;
  hasProfile: boolean;
  appearances: PartyAppearance[];
  kinds: ArchivePartyKind[];
  years: number[];
  hasSeats: boolean;
  hasProgram: boolean;
  peakCongressSeats: number;
  peakSeatsYear: number | null;
  peakShare: number;
}

const SPAIN_MEPS_BY_YEAR: Record<number, number> = {
  1987: 60, 1989: 60, 1994: 64, 1999: 64, 2004: 54, 2009: 50, 2014: 54, 2019: 54, 2024: 61,
};

function allocateDhondt(parties: { label: string; votes: number }[], totalSeats: number): Map<string, number> {
  const seats = new Map<string, number>();
  const quotients: { label: string; q: number; votes: number }[] = [];
  for (const p of parties) {
    if (p.votes <= 0) continue;
    for (let d = 1; d <= totalSeats; d += 1) {
      quotients.push({ label: p.label, q: p.votes / d, votes: p.votes });
    }
  }
  quotients.sort((a, b) => b.q - a.q || b.votes - a.votes);
  for (let i = 0; i < Math.min(totalSeats, quotients.length); i += 1) {
    const lbl = quotients[i].label;
    seats.set(lbl, (seats.get(lbl) ?? 0) + 1);
  }
  return seats;
}

const CANONICAL_META: Record<string, { acronym: string; name: string; color: string }> = {
  psoe: { acronym: 'PSOE', name: 'Partido Socialista Obrero Español', color: '#e30613' },
  pp: { acronym: 'PP', name: 'Partido Popular', color: '#1d84ce' },
  vox: { acronym: 'VOX', name: 'Vox', color: '#63be21' },
  sumar: { acronym: 'Sumar', name: 'Sumar', color: '#e51c55' },
  podemos: { acronym: 'Podemos', name: 'Podemos / Unidas Podemos', color: '#7a2c85' },
  cs: { acronym: 'Cs', name: 'Ciudadanos', color: '#f48f1d' },
  ucd: { acronym: 'UCD', name: 'Unión de Centro Democrático', color: '#1a8b5c' },
  cds: { acronym: 'CDS', name: 'Centro Democrático y Social', color: '#2ea44f' },
  iu: { acronym: 'IU', name: 'Izquierda Unida', color: '#a91e22' },
  pce: { acronym: 'PCE', name: 'Partido Comunista de España', color: '#b91c1c' },
  ciu: { acronym: 'CiU', name: 'Convergència i Unió', color: '#1b4f9c' },
  cdc: { acronym: 'CDC', name: 'Convergència Democràtica de Catalunya', color: '#0a4a9e' },
  junts: { acronym: 'Junts', name: 'Junts per Catalunya', color: '#00a99d' },
  erc: { acronym: 'ERC', name: 'Esquerra Republicana de Catalunya', color: '#ffa51f' },
  'eaj-pnv': { acronym: 'EAJ-PNV', name: 'Partido Nacionalista Vasco', color: '#2e8b57' },
  'eh-bildu': { acronym: 'EH Bildu', name: 'Euskal Herria Bildu', color: '#00c1a2' },
  hb: { acronym: 'HB', name: 'Herri Batasuna', color: '#4a7c2c' },
  ee: { acronym: 'EE', name: 'Euskadiko Ezkerra', color: '#3b9c5c' },
  ea: { acronym: 'EA', name: 'Eusko Alkartasuna', color: '#0f7a3e' },
  bng: { acronym: 'BNG', name: 'Bloque Nacionalista Galego', color: '#5bb5e6' },
  cc: { acronym: 'CC', name: 'Coalición Canaria', color: '#f4d03f' },
  upn: { acronym: 'UPN', name: 'Unión del Pueblo Navarro', color: '#1b4a8a' },
  pa: { acronym: 'PA', name: 'Partido Andalucista', color: '#16a34a' },
  par: { acronym: 'PAR', name: 'Partido Aragonés', color: '#eab308' },
  cha: { acronym: 'CHA', name: 'Chunta Aragonesista', color: '#dc2626' },
  uv: { acronym: 'UV', name: 'Unió Valenciana', color: '#2563eb' },
  compromis: { acronym: 'Compromís', name: 'Compromís', color: '#f0861e' },
  cup: { acronym: 'CUP', name: "Candidatura d'Unitat Popular", color: '#fff200' },
  upyd: { acronym: 'UPyD', name: 'Unión, Progreso y Democracia', color: '#e91e8c' },
  prc: { acronym: 'PRC', name: 'Partido Regionalista de Cantabria', color: '#b7db57' },
  fac: { acronym: 'FAC', name: 'Foro Asturias', color: '#1e40af' },
  gbai: { acronym: 'Geroa Bai', name: 'Geroa Bai', color: '#f97316' },
  'teruel-existe': { acronym: 'Teruel Existe', name: 'Teruel Existe', color: '#2b9348' },
  pacma: { acronym: 'PACMA', name: 'Partido Animalista Contra el Maltrato Animal', color: '#0BEC52' },
  salf: { acronym: 'SALF', name: 'Se Acabó La Fiesta', color: '#111111' },
  'ahora-republicas': { acronym: 'Ahora Repúblicas', name: 'Ahora Repúblicas (ERC–EH Bildu–BNG)', color: '#ffa51f' },
  'escanos-en-blanco': { acronym: 'EB', name: 'Escaños en Blanco', color: '#000000' },
  nc: { acronym: 'NC', name: 'Nueva Canarias', color: '#5ea630' },
  icv: { acronym: 'ICV-EUiA', name: 'Iniciativa per Catalunya Verds – EUiA', color: '#3b8c3e' },
  psp: { acronym: 'PSP', name: 'Partido Socialista Popular', color: '#dc2626' },
  volt: { acronym: 'Volt', name: 'Volt España', color: '#502379' },
  'udc-idcc': { acronym: 'UDC-IDCC', name: 'Unió del Centre i la Democràcia Cristiana de Catalunya', color: '#003194' },
  indep: { acronym: 'INDEP', name: 'Candidaturas Independientes', color: '#64748b' },
  cg: { acronym: 'CG', name: 'Coalición Galega', color: '#3282a8' },
  un: { acronym: 'UN', name: 'Unión Nacional', color: '#ec008c' },
  'c-upc': { acronym: 'C-UPC', name: 'Unión del Pueblo Canario', color: '#c71585' },
  'ruiz-mateos': { acronym: 'Ruiz-Mateos', name: 'Agrupación Ruiz-Mateos', color: '#28365d' },
  ceu: { acronym: 'CEU', name: 'Coalición por Europa', color: '#1b4f9c' },
  ce: { acronym: 'CE', name: 'Coalición Europea', color: '#2563eb' },
  ceus: { acronym: 'CEUS', name: 'Coalición por una Europa Solidaria', color: '#2e8b57' },
  cn: { acronym: 'CN', name: 'Coalición Nacionalista', color: '#2e8b57' },
  ip: { acronym: 'IP', name: 'Izquierda de los Pueblos', color: '#3b9c5c' },
  pep: { acronym: 'P.E.P.', name: 'Por la Europa de los Pueblos', color: '#ffa51f' },
  eh: { acronym: 'EH', name: 'Euskal Herritarrok', color: '#ad0039' },
  'la-izquierda-plural': { acronym: 'La Izquierda Plural', name: 'La Izquierda Plural', color: '#a91e22' },
  galeusca: { acronym: 'Galeusca', name: 'Galeusca - Pueblos de Europa', color: '#1b4f9c' },
  epdd: { acronym: 'EPDD', name: "L'Esquerra pel Dret a Decidir", color: '#ffa51f' },
  'cn-ep': { acronym: 'CN+EP', name: 'Coalición Nacionalista - Europa de los Pueblos', color: '#2e8b57' },
  'edp-v': { acronym: 'Edp-V', name: 'Europa de los Pueblos - Verdes', color: '#ffa51f' },
  edp: { acronym: 'EDP', name: 'Europa de los Pueblos', color: '#ffa51f' },
  lpd: { acronym: 'LPD', name: 'Los Pueblos Deciden', color: '#b5cf18' },
  'primavera-europea': { acronym: 'Primavera Europea', name: 'Primavera Europea', color: '#f0861e' },
  'ea-erc-png': { acronym: 'EA-ERC-PNG', name: 'Coalición por la Europa de los Pueblos', color: '#0f7a3e' },
  pcpe: { acronym: 'PCPE', name: 'Partido Comunista de los Pueblos de España', color: '#bf0e1d' },
  verdes: { acronym: 'Los Verdes', name: 'Los Verdes', color: '#00a550' },
  lv: { acronym: 'LV', name: 'Los Verdes', color: '#00a550' },
  'lv-gv': { acronym: 'LV-GV', name: 'Los Verdes - Grupo Verde', color: '#16a34a' },
  lve: { acronym: 'LVE', name: 'Los Verdes Ecologistas', color: '#22c55e' },
  verde: { acronym: 'VERDE', name: 'Vértice Español Reivindicación Desarrollo Ecológico', color: '#15803d' },
  pst: { acronym: 'PST', name: 'Partido Socialista de los Trabajadores', color: '#ef1c27' },
  um: { acronym: 'UM', name: 'Unió Mallorquina', color: '#005994' },
  upv: { acronym: 'UPV', name: 'Unitat del Poble Valencià', color: '#f0861e' },
  'bloc-verds': { acronym: 'BLOC-Verds', name: 'Bloc Nacionalista Valencià - Els Verds', color: '#f0861e' },
  iuc: { acronym: 'IUC', name: 'Izquierda Unida Canaria', color: '#a91e22' },
  pnc: { acronym: 'PNC', name: 'Partido Nacionalista Canario', color: '#008000' },
  pil: { acronym: 'PIL', name: 'Partido de Independientes de Lanzarote', color: '#d97706' },
  ati: { acronym: 'ATI', name: 'Agrupación Tinerfeña de Independientes', color: '#000088' },
  ican: { acronym: 'ICAN', name: 'Iniciativa Canaria Nacionalista', color: '#c8102e' },
  uxgc: { acronym: 'UxGC', name: 'Unidos por Gran Canaria', color: '#1e3a8a' },
  'ac-inc': { acronym: 'AC-INC', name: 'Asamblea Canaria - Izquierda Nacionalista Canaria', color: '#b91c1c' },
  aralar: { acronym: 'Aralar', name: 'Aralar', color: '#ea5438' },
  'el-pi': { acronym: 'El Pi', name: 'El Pi - Proposta per les Illes Balears', color: '#00a99d' },
  axsi: { acronym: 'AxSÍ', name: 'Andalucía por Sí', color: '#a53042' },
  pxc: { acronym: 'PxC', name: 'Plataforma per Catalunya', color: '#0ea5e9' },
  gil: { acronym: 'GIL', name: 'Grupo Independiente Liberal', color: '#1e3a8a' },
  'psm-en': { acronym: 'PSM-EN', name: 'PSM - Entesa Nacionalista', color: '#b91c1c' },
  fn: { acronym: 'FN', name: 'Fuerza Nueva', color: '#2A52BE' },
  'pte-uc': { acronym: 'PTE-UC', name: 'Partido de los Trabajadores de España - Unidad Comunista', color: '#b91c1c' },
  pcoe: { acronym: 'PCOE', name: 'Partido Comunista Obrero Español', color: '#b91c1c' },
  fe: { acronym: 'FE', name: 'La Falange', color: '#1f2937' },
  'falange-autentica': { acronym: 'FA', name: 'Falange Auténtica', color: '#1f2937' },
  'fe-jons': { acronym: 'FE de las JONS', name: 'Falange Española de las JONS', color: '#DA141C' },
  dn: { acronym: 'DN', name: 'Democracia Nacional', color: '#1e293b' },
  'mundo-mas-justo': { acronym: 'PUM+J', name: 'Por un Mundo Más Justo', color: '#0ea5e9' },
  'por-avila': { acronym: 'XAV', name: 'Por Ávila', color: '#eab308' },
  'andecha-astur': { acronym: 'Andecha', name: 'Andecha Astur', color: '#0284c7' },
  convergents: { acronym: 'CNV', name: 'Convergents', color: '#1b4f9c' },
  pr: { acronym: 'PR+', name: 'Partido Riojano', color: '#15803d' },
  uras: { acronym: 'URAS', name: 'Unión Renovadora Asturiana', color: '#0284c7' },
  pas: { acronym: 'PAS', name: 'Partíu Asturianista', color: '#0284c7' },
  cdn: { acronym: 'CDN', name: 'Convergencia de Demócratas de Navarra', color: '#1d4ed8' },
  si: { acronym: 'SI', name: 'Sobirania per a les Illes', color: '#eab308' },
  'uc-cds': { acronym: 'UC-CDS', name: 'Unión Centrista - Centro Democrático y Social', color: '#2ea44f' },
  'p-lib': { acronym: 'P-LIB', name: 'Partido Libertario', color: '#f59e0b' },
  sain: { acronym: 'SAIn', name: 'Solidaridad y Autogestión Internacionalista', color: '#0d9488' },
  pfyv: { acronym: 'PFyV', name: 'Familia y Vida', color: '#1d4ed8' },
  izqp: { acronym: 'IZQP', name: 'Izquierda en Positivo', color: '#e11d48' },
  'psg-eg': { acronym: 'PSG-EG', name: 'Partido Socialista Galego - Esquerda Galega', color: '#dc2626' },
  ua: { acronym: 'UA', name: 'Unidad Alavesa', color: '#1d4ed8' },
  upca: { acronym: 'UPCA', name: 'Unión para el Progreso de Cantabria', color: '#1d4ed8' },
  'gib-bolin': { acronym: 'GIB BOLIN', name: 'Grupo Independiente de Benalmádena', color: '#1e3a8a' },
  'pa-gipmtm': { acronym: 'PA-GIPMTM', name: 'PA - Grupo Independiente Pro-Municipio de Torre del Mar', color: '#00a58e' },
  uvc: { acronym: 'UVC', name: 'Unión de Vecinos por el Cambio', color: '#0891b2' },
  'mas-madrid': { acronym: 'Más Madrid', name: 'Más Madrid', color: '#0fdbb9' },
};

const norm = (text: string) =>
  text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/\./g, '').toUpperCase().trim();

const slugOf = (text: string) =>
  norm(text).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'otro';

function canonicalId(rawIdOrLabel: string): string {
  const s = norm(rawIdOrLabel);
  if (s === 'PSOE' || s.startsWith('PSOE-') || s.startsWith('PSOE ') || s.startsWith('PSC') || s.endsWith('-PSOE') || s.startsWith('PSE-EE')) return 'psoe';
  if (s === 'PP' || s.startsWith('PP-') || s === 'AP' || s.startsWith('AP-') || s === 'CP' || s === 'CD' || s === 'UPN-PP') return 'pp';
  if (s === 'VOX') return 'vox';
  if (s === 'SUMAR' || s.startsWith('SUMAR')) return 'sumar';
  if (s === 'UNIDAS-PODEMOS' || s.startsWith('UNIDAS-PODEMOS') || s === 'PODEMOS' || s.startsWith('PODEMOS') || s.startsWith('UNIDAS PODEMOS') || s.startsWith('UNIDOS PODEMOS')) return 'podemos';
  if (s === 'CS' || s === "C'S" || s.startsWith('CIUDADANOS')) return 'cs';
  if (s === 'UCD' || s.startsWith('UCD-')) return 'ucd';
  if (s === 'CDS') return 'cds';
  if (s === 'PCE' || s === 'PCE-PSUC') return 'pce';
  if (s === 'IU' || s.startsWith('IU-') || s.startsWith('IZQUIERDA UNIDA')) return 'iu';
  if (s === 'CIU') return 'ciu';
  if (s === 'CDC' || s === 'DL') return 'cdc';
  // The results of 2023 write «PDeCAT-E-CiU»; its program is `pdecat-espai-ciu`: one party, one page.
  if (s === 'PDECAT-E-CIU' || s === 'PDECAT-ESPAI-CIU' || s.startsWith('PDECAT')) return 'pdecat-espai-ciu';
  if (s === 'JUNTS' || s.startsWith('JUNTS') || s.startsWith('JXCAT')) return 'junts';
  if (s === 'ERC' || s.startsWith('ERC-') || s.startsWith('ERC ') || s === 'ESQUERRA' || s.startsWith('ESQUERRA-') || s === 'ERFN') return 'erc';
  if (s === 'PNV' || s === 'EAJ-PNV' || s.startsWith('EAJ-PNV')) return 'eaj-pnv';
  if (s === 'BILDU' || s.startsWith('BILDU-') || s === 'EHBILDU' || s === 'EH-BILDU' || s.startsWith('EH BILDU') || s === 'AMAIUR') return 'eh-bildu';
  if (s.startsWith('AHORA REPUBLICAS')) return 'ahora-republicas';
  if (s === 'HB') return 'hb';
  if (s === 'EE') return 'ee';
  if (s === 'EA') return 'ea';
  if (s === 'BNG' || s.startsWith('BNG-')) return 'bng';
  if (s === 'CC' || s === 'CCA' || s.startsWith('CCA-') || s.startsWith('CC-') || s.startsWith('COALICION CANARIA') || s === 'AIC') return 'cc';
  if (s === 'UPN' || s === 'NA+' || s === 'NAVARRA-SUMA' || s === 'NAVARRA SUMA') return 'upn';
  if (s === 'PA' || s === 'PSA' || s === 'PA-PAP') return 'pa';
  if (s === 'PAR') return 'par';
  if (s === 'CHA') return 'cha';
  if (s === 'UV' || s === 'UV-CCV') return 'uv';
  if (s === 'COMPROMIS' || s.startsWith('COMPROMIS') || (s.includes('COMPROMIS') && !s.includes('COMPROMISO'))) return 'compromis';
  if (s === 'CUP' || s.startsWith('CUP-')) return 'cup';
  if (s === 'UPYD' || s === 'UP Y D') return 'upyd';
  if (s === 'PRC') return 'prc';
  if (s === 'FAC' || s === 'FORO') return 'fac';
  if (s === 'GBAI' || s === 'GEROA BAI' || s === 'GEROA-BAI' || s === 'NABAI') return 'gbai';
  if (s === 'TERUEL-EXISTE' || s.includes('TERUEL EXISTE')) return 'teruel-existe';
  if (s === 'PACMA') return 'pacma';
  if (s === 'SALF' || s.includes('SE ACABO LA FIESTA')) return 'salf';
  if (s === 'EB' || s === 'ESCANOS-EN-BLANCO' || s === 'ESCANOS EN BLANCO') return 'escanos-en-blanco';
  if (s === 'PUM-J' || s === 'PUM+J' || s === 'MUNDO-MAS-JUSTO' || s === 'MUNDO+JUSTO') return 'mundo-mas-justo';
  if (s === 'FE-JONS' || s === 'FE-DE-LAS-JONS' || s === 'FE DE LAS JONS' || s === 'FE DE LAS J') return 'fe-jons';
  // The archive of 20D 2015 cuts the acronyms at 11 letters: the same parties as the ids of its programs.
  if (s.startsWith('RECORTES CE') || s.startsWith('RECORTES-CE')) return 'recortes-cero';
  if (s === 'CENTRO MODE' || s === 'CENTRO MODERADO' || s === 'CENTRO-MODERADO') return 'centro-moderado';
  if (s === 'CANARIAS DE' || s === 'CANARIAS DECIDE' || s === 'CANARIAS-DECIDE') return 'canarias-decide';
  if (s === 'X LA IZQUIE' || s === 'X LA IZQUIERDA' || s === 'X-LA-IZQUIERDA') return 'x-la-izquierda';
  if (s === 'UNIOCAT' || s === 'UNIO-CAT') return 'unio-cat';
  if (s === 'NC' || s === 'NCA' || s === 'NC-BC' || s === 'NC-FA' || s === 'NC-FAC' || s.startsWith('NUEVA CANARIAS')) return 'nc';
  if (s === 'ANDECHA' || s === 'ANDECHA-ASTUR' || s === 'ANDECHA ASTUR') return 'andecha-astur';
  if (s === 'CNV' || s === 'CONVERGENTS') return 'convergents';
  if (s === 'XAV' || s === 'POR-AVILA' || s === 'POR AVILA') return 'por-avila';
  if (s === 'ICV' || s.startsWith('ICV-') || s.startsWith('IC-V-')) return 'icv';
  if (s === 'FIA' || s === 'INDEPENDIENTES-FIA') return 'fia';
  if (s === 'PSP') return 'psp';
  if (s === 'VOLT' || s.startsWith('VOLT ')) return 'volt';
  if (s === 'MM-VQ' || s.startsWith('MAS MADRID')) return 'mas-madrid';
  return slugOf(rawIdOrLabel);
}

interface ResumenParty {
  id?: string;
  acronym?: string;
  label?: string;
  name?: string;
  color?: string;
  votes: number;
  seats?: number;
  share?: number;
}

interface ResumenFile {
  ym: string;
  date: string;
  year?: number;
  shortName?: string;
  valid: number;
  parties?: ResumenParty[];
  islands?: { parties: ResumenParty[] }[];
}

let cached: { parties: UnifiedParty[]; years: number[]; byId: Map<string, UnifiedParty> } | null = null;

export function allUnifiedParties(): { parties: UnifiedParty[]; years: number[] } {
  if (cached) return { parties: cached.parties, years: cached.years };

  const map = new Map<string, {
    id: string;
    aliases: Set<string>;
    acronym: string;
    name: string;
    color: string;
    lightColor?: string;
    region?: string;
    latestHistoryDate?: string;
    appearances: Map<string, PartyAppearance>;
  }>();

  const isPlaceholderColor = (color?: string) => !color || color === '#8c8c8c' || color === '#525252';

  const ensure = (
    id: string,
    fallback: { acronym: string; name: string; color: string; lightColor?: string; region?: string; preferFallback?: boolean },
  ) => {
    let cur = map.get(id);
    if (!cur) {
      const canon = CANONICAL_META[id];
      const useFallbackColor = fallback.preferFallback && !isPlaceholderColor(fallback.color);
      cur = {
        id,
        aliases: new Set([id]),
        acronym: fallback.preferFallback ? fallback.acronym : (canon?.acronym ?? fallback.acronym),
        name: fallback.preferFallback ? fallback.name : (canon?.name ?? fallback.name),
        color: useFallbackColor ? fallback.color : (canon?.color ?? fallback.color),
        lightColor: fallback.lightColor,
        region: fallback.region,
        appearances: new Map(),
      };
      map.set(id, cur);
    }
    return cur;
  };

  // 1. Rich Electosfera party histories (2015–2026 general elections)
  const coveredGeneralYears = new Set<string>();
  for (const h of partyHistories()) {
    const id = canonicalId(h.id);
    const entry = ensure(id, {
      acronym: h.latest.acronym,
      name: h.latest.partyName,
      color: h.latest.color,
      lightColor: h.latest.lightColor,
      region: h.latest.region,
      preferFallback: true,
    });
    entry.aliases.add(h.id);
    const latestDate = h.entries[h.entries.length - 1]?.ctx.election.date ?? '';
    if (
      !entry.latestHistoryDate ||
      latestDate > entry.latestHistoryDate ||
      (latestDate === entry.latestHistoryDate && h.id === id)
    ) {
      entry.latestHistoryDate = latestDate;
      entry.acronym = h.latest.acronym;
      entry.name = h.latest.partyName;
      const isPlaceholder = !h.latest.color || h.latest.color === '#8c8c8c' || h.latest.color === '#525252';
      const entryPlaceholder = !entry.color || entry.color === '#8c8c8c' || entry.color === '#525252';
      if (!isPlaceholder || entryPlaceholder) {
        entry.color = h.latest.color;
      }
      entry.lightColor = h.latest.lightColor ?? entry.lightColor;
      entry.region = h.latest.region ?? entry.region;
    }

    for (const e of h.entries) {
      const ym = `${e.ctx.election.date.slice(0, 4)}${e.ctx.election.date.slice(5, 7)}`;
      coveredGeneralYears.add(ym);
      const year = Number(e.ctx.election.date.slice(0, 4));
      const key = `generales:${ym}`;
      entry.appearances.set(key, {
        kind: 'generales',
        ym,
        year,
        date: e.ctx.election.date,
        shortLabel: `${e.ctx.election.shortName} ${year}`,
        href: e.ctx.routes.party(h.id),
        votes: e.congress?.votes ?? 0,
        seats: e.congress?.seats ?? 0,
        senateSeats: e.senateSeats ?? 0,
        share: e.congress?.share ?? 0,
        measureCount: e.measureCount,
        hasProgram: e.program.hasProgram,
        historyEntry: e,
      });
    }
  }

  // 2. Historical Congreso (1977–2015) + Europeas, Municipales, Cabildos from `public/archivo/`
  const archivoDir = join(process.cwd(), 'public', 'archivo');
  const readKind = (folder: string, kind: ArchivePartyKind) => {
    const dir = join(archivoDir, folder);
    if (!existsSync(dir)) return;
    for (const ym of readdirSync(dir).sort()) {
      const p = join(dir, ym, 'resumen.json');
      if (!existsSync(p)) continue;
      const data = JSON.parse(readFileSync(p, 'utf8')) as ResumenFile;
      const year = data.year ?? Number(ym.slice(0, 4));

      const skipExisting = kind === 'generales' && coveredGeneralYears.has(ym);
      const mepSeats = kind === 'europeas' && data.parties && SPAIN_MEPS_BY_YEAR[year]
        ? allocateDhondt(data.parties.map((pt) => ({ label: pt.label ?? pt.acronym ?? '', votes: pt.votes })), SPAIN_MEPS_BY_YEAR[year])
        : null;

      let list: ResumenParty[] = [];
      if (kind === 'cabildos' && data.islands) {
        const agg = new Map<string, number>();
        for (const isl of data.islands) {
          for (const pt of isl.parties) {
            const lbl = pt.label ?? pt.acronym ?? '';
            if (lbl) agg.set(lbl, (agg.get(lbl) ?? 0) + pt.votes);
          }
        }
        list = [...agg.entries()]
          .sort((a, b) => b[1] - a[1])
          .slice(0, 12)
          .map(([label, votes]) => ({
            label,
            votes,
            share: data.valid > 0 ? Math.round((votes / data.valid) * 10000) / 100 : 0,
          }));
      } else {
        list = data.parties ?? [];
      }

      for (const pt of list) {
        const rawLabel = pt.acronym ?? pt.label ?? pt.id ?? '';
        if (!rawLabel) continue;
        // 28M 2023: the official results call «AM» ERC - Acord Municipal and «CM» Junts - Compromís Municipal.
        // Before 2026, «FA» was Falange Auténtica, not Frente Amplio (founded in 2026).
        const isAcordMunicipal = kind === 'municipales' && ym === '202305' && rawLabel === 'AM';
        const isCompromisMunicipal = kind === 'municipales' && ym === '202305' && rawLabel === 'CM';
        const isFalangeAutentica = year < 2026 && norm(rawLabel) === 'FA';
        const id = isAcordMunicipal
          ? 'erc'
          : isCompromisMunicipal
            ? 'junts'
            : isFalangeAutentica
              ? 'falange-autentica'
              : canonicalId(pt.id && !pt.id.startsWith('x-') ? pt.id : rawLabel);
        const key = `${kind}:${ym}`;
        if (skipExisting && map.get(id)?.appearances.has(key)) continue;

        const href = kind === 'generales' ? `/${year}/generales/resultados/` : `/${year}/${folder}/resultados/`;
        const shortLabel =
          kind === 'generales'
            ? `${data.shortName ?? year} ${year}`
            : kind === 'europeas'
              ? `PE ${year}`
              : kind === 'municipales'
                ? `Mun. ${year}`
                : `Cab. ${year}`;

        const rec = ensure(id, {
          acronym: pt.acronym ?? rawLabel,
          name: pt.name ?? rawLabel,
          color: pt.color ?? '#525252',
        });

        const existing = rec.appearances.get(key);
        const seats = mepSeats ? (mepSeats.get(pt.label ?? pt.acronym ?? '') ?? 0) : (pt.seats ?? 0);
        const share = pt.share ?? (data.valid > 0 ? Math.round((pt.votes / data.valid) * 10000) / 100 : 0);
        if (!existing) {
          rec.appearances.set(key, {
            kind,
            ym,
            year,
            date: data.date,
            shortLabel,
            href,
            votes: pt.votes,
            seats,
            senateSeats: 0,
            share,
            measureCount: 0,
            hasProgram: false,
          });
        } else {
          existing.votes += pt.votes;
          existing.seats += seats;
          existing.share = Math.round((existing.share + share) * 100) / 100;
        }
      }
    }
  };

  readKind('congreso', 'generales');
  readKind('europeas', 'europeas');
  readKind('municipales', 'municipales');
  readKind('cabildos', 'cabildos');

  // The programs of municipal and European elections go to the stop of that election in the history of the party.
  const localElections = [
    ...(Object.keys(MUNICIPAL_PROGRAM_ELECTIONS) as MunicipalProgramElectionId[]).map((id) => ({ id, election: MUNICIPAL_PROGRAM_ELECTIONS[id].election })),
    ...(Object.keys(EUROPEAN_PROGRAM_ELECTIONS) as EuropeanProgramElectionId[]).map((id) => ({ id, election: EUROPEAN_PROGRAM_ELECTIONS[id].election })),
  ];
  for (const { id: electionId, election } of localElections) {
    const key = `${election.kind}:${election.date.slice(0, 4)}${election.date.slice(5, 7)}`;
    for (const program of municipalPrograms(electionId)) {
      const id = canonicalId(program.id);
      let appearance = map.get(id)?.appearances.get(key);
      if (!appearance && program.resultsIds.length > 0) {
        const coalition = program.resultsIds
          .map((rid) => map.get(canonicalId(rid))?.appearances.get(key))
          .find(Boolean);
        if (coalition) {
          const rec = ensure(id, {
            acronym: program.acronym,
            name: program.partyName,
            color: program.color,
            lightColor: program.lightColor,
          });
          appearance = { ...coalition };
          rec.appearances.set(key, appearance);
        }
      }
      if (!appearance) {
        // A local party (a small town) may have a program and no row in the results archive: keep it, with no votes or seats.
        const year = Number(election.date.slice(0, 4));
        const rec = ensure(id, {
          acronym: program.acronym,
          name: program.partyName,
          color: program.color,
          lightColor: program.lightColor,
        });
        appearance = {
          kind: election.kind,
          ym: key.split(':')[1],
          year,
          date: election.date,
          shortLabel: election.kind === 'europeas' ? `PE ${year}` : `Mun. ${year}`,
          href: `/${year}/${election.kind}/resultados/`,
          votes: 0,
          seats: 0,
          senateSeats: 0,
          share: 0,
          measureCount: 0,
          hasProgram: false,
        };
        rec.appearances.set(key, appearance);
      }
      const routes = routesFor(electionId);
      appearance.hasProgram = true;
      appearance.measureCount = announcedMeasures(program).length;
      appearance.municipalProgram = {
        acronym: program.acronym,
        partyName: program.partyName,
        name: program.programName,
        href: routes.party(program.id),
        measuresHref: routes.measures(program.id),
      };
    }
  }

  const allYears = new Set<number>();
  const parties: UnifiedParty[] = [];
  const byId = new Map<string, UnifiedParty>();

  for (const rec of map.values()) {
    const appearances = [...rec.appearances.values()].sort(
      (a, b) => b.date.localeCompare(a.date) || a.kind.localeCompare(b.kind),
    );
    const kinds = [...new Set(appearances.map((a) => a.kind))];
    const years = [...new Set(appearances.map((a) => a.year))].sort((a, b) => b - a);
    for (const y of years) allYears.add(y);

    let peakCongressSeats = 0;
    let peakSeatsYear: number | null = null;
    for (const a of appearances) {
      if (a.kind === 'generales' && a.seats > peakCongressSeats) {
        peakCongressSeats = a.seats;
        peakSeatsYear = a.year;
      }
    }
    const hasSeats = appearances.some((a) => a.seats > 0 || a.senateSeats > 0);
    const hasProgram = appearances.some((a) => a.hasProgram);
    const peakShare = Math.max(0, ...appearances.map((a) => a.share));

    const party: UnifiedParty = {
      id: rec.id,
      aliases: [...rec.aliases],
      acronym: rec.acronym,
      name: rec.name,
      color: rec.color,
      lightColor: rec.lightColor,
      region: rec.region,
      profileHref: `/partidos/${rec.id}/`,
      hasProfile: true,
      appearances,
      kinds,
      years,
      hasSeats,
      hasProgram,
      peakCongressSeats,
      peakSeatsYear,
      peakShare,
    };
    parties.push(party);
    for (const alias of party.aliases) byId.set(alias, party);
  }

  parties.sort(
    (a, b) =>
      Number(b.hasSeats) - Number(a.hasSeats) ||
      b.peakCongressSeats - a.peakCongressSeats ||
      b.appearances.length - a.appearances.length ||
      b.peakShare - a.peakShare ||
      compareText(a.acronym, b.acronym),
  );

  cached = { parties, years: [...allYears].sort((a, b) => b - a), byId };
  return { parties: cached.parties, years: cached.years };
}

/** Looks up a unified party by its canonical id or any legacy `PartyHistory` alias id. */
export function unifiedPartyById(id: string): UnifiedParty | undefined {
  if (!cached) allUnifiedParties();
  return cached!.byId.get(id);
}
