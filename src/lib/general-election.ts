/**
 * Multi-election context for general elections (`2026/generales`, `2023/generales`).
 * Every shared component and page template reads election data, routes, presence, sphere,
 * congress/senate groups, results config, and available tools from here instead of hardcoding `@eleccion/*`.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import type {
  CalendarEvent,
  CongressGroup,
  ElectionInfo,
  KeyFinding,
  ResultsParty,
  ResultsStatus,
  ScheduleItem,
  SenateConstituency,
  SenateGroup,
} from './election-data';
import { announcedMeasures, programs, programs2023, type Measure, type Program } from './programs';
import { createPresence } from './presence';
import { createProgramSchema } from './program-schema';
import { createRelations } from './relations';
import { runningPartyCount } from './running-parties';
import { buildSphereData, type SphereData } from './sphere';
import { DEFAULT_ELECTION_ID, routesFor } from './routes';
import { partyResultsFor, type PartyResults } from './party-results';
import { legislatureByElectionId } from './congress-legislatures';

// 2026/generales modules
import * as election2026 from '@/data/2026/generales/eleccion';
import * as congress2026 from '@/data/2026/generales/congreso';
import * as senate2026 from '@/data/2026/generales/senado';
import * as results2026 from '@/data/2026/generales/resultados';
import * as calendar2026 from '@/data/2026/generales/calendario';
import * as analysis2026 from '@/data/2026/generales/analysis.json';
import * as downloadNames2026 from '@/data/2026/generales/download-names';
import presence2026Raw from '@/data/2026/generales/presencia.json';
import relations2026Raw from '@/data/2026/generales/relaciones.json';

// 2023/generales modules
import * as election2023 from '@/data/2023/generales/eleccion';
import * as congress2023 from '@/data/2023/generales/congreso';
import * as senate2023 from '@/data/2023/generales/senado';
import * as results2023 from '@/data/2023/generales/resultados';
import * as calendar2023 from '@/data/2023/generales/calendario';
import * as analysis2023 from '@/data/2023/generales/analysis.json';
import presence2023Raw from '@/data/2023/generales/presencia.json';

export type HistoricalElectionId =
  | '1977/generales'
  | '1979/generales'
  | '1982/generales'
  | '1986/generales'
  | '1989/generales'
  | '1993/generales'
  | '1996/generales'
  | '2000/generales'
  | '2004/generales'
  | '2008/generales'
  | '2011/generales'
  | '2015/generales'
  | 'repeticiones/2016/generales'
  | '2019/generales'
  | 'repeticiones/2019/generales';

export const HISTORICAL_ELECTION_IDS: readonly HistoricalElectionId[] = [
  '1977/generales',
  '1979/generales',
  '1982/generales',
  '1986/generales',
  '1989/generales',
  '1993/generales',
  '1996/generales',
  '2000/generales',
  '2004/generales',
  '2008/generales',
  '2011/generales',
  '2015/generales',
  'repeticiones/2016/generales',
  '2019/generales',
  'repeticiones/2019/generales',
];

export type GeneralElectionId = '2026/generales' | '2023/generales' | HistoricalElectionId;

export interface GeneralElectionFeatures {
  hasBanner: boolean;
  hasPolls: boolean;
  hasDebates: boolean;
  hasTests: boolean;
  hasInfo: boolean;
  hasFeed: boolean;
  hasSenate: boolean;
  hasCandidaciesJson: boolean;
  hasShareCards: boolean;
}

export interface GeneralResultsConfig {
  status: ResultsStatus;
  opensAt: string;
  feedUrl: string;
  municipalFeedUrl?: string;
  districtFeedUrl?: string;
  districtMapUrl?: string;
  districtTowns?: readonly string[];
  sectionFeedUrl?: string;
  sectionIndexUrl?: string;
  sectionMapUrl?: string;
  municipalMapUrl?: string;
  senateFeedUrl?: string;
  evolutionFeedUrl?: string;
  turnoutFeedUrl?: string;
  turnoutTownsFeedUrl?: string;
  /** The map by census section and mesa (`MesaMap.astro`): the Infoelectoral id of each chamber in `public/mapas/mesas/`. */
  mesaMap?: { congreso: string; senado?: string };
  refreshSeconds: number;
  source: { name: string; url: string };
}

export interface GeneralElectionContext {
  id: GeneralElectionId;
  election: ElectionInfo;
  electionLabel: string;
  routes: ReturnType<typeof routesFor>;
  programs: Program[];
  publishedPrograms: Program[];
  allMeasures: Measure[];
  totalMeasures: number;
  /** The parties that ran for the Congress, with or without a program (`programs` can hold only the analysed ones). */
  partiesRunning: number;
  getProgram: (id: string) => Program;
  presence: ReturnType<typeof createPresence>;
  relations: ReturnType<typeof createRelations>;
  sphere: SphereData;
  congress: {
    seats: number;
    majority: number;
    groups: CongressGroup[];
  };
  senate: {
    seats: number;
    electedSeats: number;
    autonomousSeats: number;
    majority: number;
    groups: SenateGroup[];
  };
  results: {
    config: GeneralResultsConfig;
    constituencySeats: Record<string, number>;
    constituencySeatsPrevious: Record<string, Record<string, number>>;
    constituencySharesPrevious: Record<string, Record<string, number>>;
    spainSharesPrevious: Record<string, number>;
    /** The election that the comparison of the results is against (2023 for 2026, 2019 for 2023). */
    previousYear: string;
    /** The elected senators of the previous election are known. */
    hasSenatePrevious: boolean;
    regionalAcronyms: Record<string, Record<string, string>>;
    senateConstituencies: SenateConstituency[];
    senateElectedSeats: number;
    parties: ResultsParty[];
    otherPartyColor: string;
  };
  calendar: {
    electionDate: string;
    schedule: ScheduleItem[];
    events: CalendarEvent[];
    officialSite: string;
    officialResultsSite: string;
  };
  keyFindingsByParty: Record<string, KeyFinding[]>;
  downloadFileNames: Record<string, string>;
  summaryDownloadFileName: string;
  features: GeneralElectionFeatures;
  tools: { name: string; href: string; text: string }[];
  partyResults: (program: Program) => PartyResults | null;
}

const cache = new Map<GeneralElectionId, GeneralElectionContext>();

function build2026(): GeneralElectionContext {
  const id: GeneralElectionId = '2026/generales';
  const r = routesFor(id);
  const published = programs.filter((program) => program.hasProgram);
  const measures = programs.flatMap(announcedMeasures);
  const presence = createPresence(presence2026Raw, programs);
  const relations = createRelations(relations2026Raw, programs);
  const sphere = buildSphereData(measures);

  return {
    id,
    election: election2026.election,
    electionLabel: election2026.electionLabel,
    routes: r,
    programs,
    publishedPrograms: published,
    allMeasures: measures,
    totalMeasures: measures.length,
    partiesRunning: runningPartyCount(id, programs.length),
    getProgram: (partyId: string) => {
      const found = programs.find((p) => p.id === partyId);
      if (!found) throw new Error(`Unknown program (${id}): ${partyId}`);
      return found;
    },
    presence,
    relations,
    sphere,
    congress: {
      seats: congress2026.CONGRESS_SEATS,
      majority: congress2026.ABSOLUTE_MAJORITY,
      groups: congress2026.congressGroups,
    },
    senate: {
      seats: senate2026.SENATE_SEATS,
      electedSeats: senate2026.SENATE_ELECTED_SEATS,
      autonomousSeats: senate2026.SENATE_AUTONOMOUS_SEATS,
      majority: senate2026.SENATE_ABSOLUTE_MAJORITY,
      groups: senate2026.senateGroups,
    },
    results: {
      config: results2026.resultsConfig,
      constituencySeats: results2026.constituencySeats,
      constituencySeatsPrevious: results2026.constituencySeatsPrevious,
      constituencySharesPrevious: results2026.constituencySharesPrevious,
      spainSharesPrevious: results2026.spainSharesPrevious,
      previousYear: '2023',
      hasSenatePrevious: true,
      regionalAcronyms: results2026.regionalAcronyms,
      senateConstituencies: results2026.senateConstituencies,
      senateElectedSeats: results2026.senateElectedSeats,
      parties: results2026.resultsParties,
      otherPartyColor: results2026.OTHER_PARTY_COLOR,
    },
    calendar: {
      electionDate: calendar2026.ELECTION_DATE,
      schedule: calendar2026.ELECTION_DAY_SCHEDULE,
      events: calendar2026.calendarEvents,
      officialSite: calendar2026.OFFICIAL_SITE,
      officialResultsSite: calendar2026.OFFICIAL_RESULTS_SITE,
    },
    keyFindingsByParty: analysis2026.keyFindingsByParty,
    downloadFileNames: downloadNames2026.downloadFileNames,
    summaryDownloadFileName: downloadNames2026.summaryDownloadFileName,
    features: {
      hasBanner: true,
      hasPolls: true,
      hasDebates: true,
      hasTests: true,
      hasInfo: true,
      hasFeed: true,
      hasSenate: true,
      hasCandidaciesJson: true,
      hasShareCards: true,
    },
    tools: [
      { name: 'Categorías', href: r.categories(), text: 'Compara el peso de cada tema en cada programa.' },
      {
        name: 'Simulador',
        href: r.simulator(),
        text: `Reparte los ${congress2026.CONGRESS_SEATS} escaños del Congreso (mayoría en ${congress2026.ABSOLUTE_MAJORITY}) o los ${senate2026.SENATE_SEATS} del Senado (${senate2026.SENATE_ABSOLUTE_MAJORITY}) y prueba pactos.`,
      },
      { name: 'Sin siglas', href: r.partyQuiz(), text: 'Lee las medidas sin el nombre del partido y di si estás a favor o en contra.' },
      { name: 'Temas', href: r.topicQuiz(), text: 'Elige tu postura en los debates que más dividen y mira qué partidos la defienden.' },
      { name: 'Encuestas', href: r.polls(), text: 'La estimación de voto del CIS, 40dB., Sigma Dos, SocioMétrica y GAD3, y su evolución.' },
      { name: 'Votaciones', href: r.legislature('xv'), text: 'Qué votó cada partido en la XV legislatura (2023–2026) y con quién coincidió.' },
      { name: 'Calendario', href: r.calendar(), text: 'Las fechas de la campaña y del voto, para añadirlas a tu agenda.' },
      { name: 'Info', href: r.info(), text: 'Cómo votar: documentos, voto por correo, permiso laboral, accesibilidad y fechas.' },
    ],
    partyResults: (program) => partyResultsFor(program, id, results2026.resultsParties),
  };
}

function build2023(): GeneralElectionContext {
  const id: GeneralElectionId = '2023/generales';
  const r = routesFor(id);
  const published = programs2023.filter((program) => program.hasProgram);
  const measures = programs2023.flatMap(announcedMeasures);
  const presence = createPresence(presence2023Raw, programs2023);
  const relations = createRelations({ relaciones: [] }, programs2023);
  const sphere = buildSphereData(measures);
  const r2023 = results2023 as unknown as {
    resultsConfig: GeneralResultsConfig;
    constituencySeats: Record<string, number>;
    constituencySeatsPrevious?: Record<string, Record<string, number>>;
    constituencySharesPrevious?: Record<string, Record<string, number>>;
    spainSharesPrevious?: Record<string, number>;
    previousElection: { year: string };
    regionalAcronyms?: Record<string, Record<string, string>>;
    senateConstituencies?: SenateConstituency[];
    senateElectedSeats?: number;
    resultsParties: ResultsParty[];
    OTHER_PARTY_COLOR: string;
  };

  return {
    id,
    election: election2023.election,
    electionLabel: election2023.electionLabel,
    routes: r,
    programs: programs2023,
    publishedPrograms: published,
    allMeasures: measures,
    totalMeasures: measures.length,
    partiesRunning: runningPartyCount(id, programs2023.length),
    getProgram: (partyId: string) => {
      const found = programs2023.find((p) => p.id === partyId);
      if (!found) throw new Error(`Unknown program (${id}): ${partyId}`);
      return found;
    },
    presence,
    relations,
    sphere,
    congress: {
      seats: congress2023.CONGRESS_SEATS,
      majority: congress2023.ABSOLUTE_MAJORITY,
      groups: congress2023.congressGroups,
    },
    senate: {
      seats: senate2023.SENATE_SEATS,
      electedSeats: senate2023.SENATE_ELECTED_SEATS,
      autonomousSeats: senate2023.SENATE_AUTONOMOUS_SEATS,
      majority: senate2023.SENATE_ABSOLUTE_MAJORITY,
      groups: senate2023.senateGroups,
    },
    results: {
      config: r2023.resultsConfig,
      constituencySeats: r2023.constituencySeats,
      constituencySeatsPrevious: r2023.constituencySeatsPrevious ?? {},
      constituencySharesPrevious: r2023.constituencySharesPrevious ?? {},
      spainSharesPrevious: r2023.spainSharesPrevious ?? {},
      previousYear: r2023.previousElection.year,
      hasSenatePrevious: false,
      regionalAcronyms: r2023.regionalAcronyms ?? {},
      senateConstituencies: r2023.senateConstituencies ?? [],
      senateElectedSeats: r2023.senateElectedSeats ?? 0,
      parties: r2023.resultsParties,
      otherPartyColor: r2023.OTHER_PARTY_COLOR,
    },
    calendar: {
      electionDate: calendar2023.ELECTION_DATE,
      schedule: calendar2023.ELECTION_DAY_SCHEDULE,
      events: calendar2023.calendarEvents,
      officialSite: calendar2023.OFFICIAL_SITE,
      officialResultsSite: calendar2023.OFFICIAL_RESULTS_SITE,
    },
    keyFindingsByParty: analysis2023.keyFindingsByParty,
    downloadFileNames: {},
    summaryDownloadFileName: '',
    features: {
      hasBanner: false,
      hasPolls: false,
      hasDebates: true,
      hasTests: false,
      hasInfo: false,
      hasFeed: false,
      hasSenate: true,
      hasCandidaciesJson: true,
      hasShareCards: false,
    },
    tools: [
      { name: 'Resultados', href: r.results(), text: 'Escaños, votos y participación definitivos del 23J, provincia a provincia.' },
      { name: 'Categorías', href: r.categories(), text: 'Compara el peso de cada tema en los programas del 23J.' },
      {
        name: 'Simulador',
        href: r.simulator(),
        text: `Reparte los ${congress2023.CONGRESS_SEATS} escaños del Congreso (mayoría en ${congress2023.ABSOLUTE_MAJORITY}) o los ${senate2023.SENATE_SEATS} del Senado (${senate2023.SENATE_ABSOLUTE_MAJORITY}) y prueba pactos del 23J.`,
      },
      { name: 'Votaciones', href: r.legislature('xv'), text: 'Qué votó cada partido en la XV legislatura (2023–2026) surgida del 23J.' },
      { name: 'Calendario', href: r.calendar(), text: 'Fechas clave de la convocatoria, campaña y constitución de las Cortes del 23J.' },
    ],
    partyResults: (program) => partyResultsFor(program, id, r2023.resultsParties),
  };
}

/** The historical elections with debates in `src/data/<election>/debates/`: they get the menu and the pages. */
const HISTORICAL_WITH_DEBATES: ReadonlySet<string> = new Set(['1993/generales', '2008/generales', '2011/generales', '2015/generales', '2019/generales', 'repeticiones/2016/generales', 'repeticiones/2019/generales']);

/** The modules of one historical election, as the folder `src/data/<election>/generales` exports them. */
interface HistoricalModules {
  election: { election: { id: string; year: number; kind: string; name: string; shortName: string; longDate: string; date: string; place: string; sections: readonly string[] } ; electionLabel: string };
  congress: { CONGRESS_SEATS: number; ABSOLUTE_MAJORITY: number; congressGroups: CongressGroup[] };
  senate: { SENATE_SEATS: number; SENATE_ELECTED_SEATS: number; SENATE_AUTONOMOUS_SEATS: number; SENATE_ABSOLUTE_MAJORITY: number; senateGroups: SenateGroup[] };
  results: Record<string, unknown>;
  calendar: { ELECTION_DATE: string; ELECTION_DAY_SCHEDULE: ScheduleItem[]; calendarEvents: CalendarEvent[]; OFFICIAL_SITE: string; OFFICIAL_RESULTS_SITE: string };
  presence: unknown;
}

const HISTORICAL_ELECTION_FILES = import.meta.glob<HistoricalModules['election']>('/src/data/**/generales/eleccion.ts', { eager: true });
const HISTORICAL_CONGRESS_FILES = import.meta.glob<HistoricalModules['congress']>('/src/data/**/generales/congreso.ts', { eager: true });
const HISTORICAL_SENATE_FILES = import.meta.glob<HistoricalModules['senate']>('/src/data/**/generales/senado.ts', { eager: true });
const HISTORICAL_RESULTS_FILES = import.meta.glob<Record<string, unknown>>('/src/data/**/generales/resultados.ts', { eager: true });
const HISTORICAL_CALENDAR_FILES = import.meta.glob<HistoricalModules['calendar']>('/src/data/**/generales/calendario.ts', { eager: true });

function historicalModules(id: HistoricalElectionId): HistoricalModules {
  const prefix = `/src/data/${id}`;
  const election = HISTORICAL_ELECTION_FILES[`${prefix}/eleccion.ts`];
  const congress = HISTORICAL_CONGRESS_FILES[`${prefix}/congreso.ts`];
  const senate = HISTORICAL_SENATE_FILES[`${prefix}/senado.ts`];
  const results = HISTORICAL_RESULTS_FILES[`${prefix}/resultados.ts`];
  const calendar = HISTORICAL_CALENDAR_FILES[`${prefix}/calendario.ts`];
  const presenceFile = join(process.cwd(), 'src', 'data', ...id.split('/'), 'presencia.json');
  const presence = existsSync(presenceFile)
    ? (JSON.parse(readFileSync(presenceFile, 'utf8').replace(/^\uFEFF/, '')) as unknown)
    : undefined;
  if (!election || !congress || !senate || !results || !calendar || !presence) {
    throw new Error(`Missing data modules for historical election: ${id}`);
  }
  return { election, congress, senate, results, calendar, presence };
}

/** The editorial key findings of a historical election, when it has them: src/data/<election>/analysis.json. */
const ANALYSIS_FILES = import.meta.glob<{ keyFindingsByParty: Record<string, KeyFinding[]> }>('/src/data/**/generales/analysis.json', { eager: true });
const DOWNLOAD_NAME_FILES = import.meta.glob<{ downloadFileNames: Record<string, string> }>('/src/data/**/generales/download-names.ts', { eager: true });
const RELATION_FILES = import.meta.glob<unknown>('/src/data/**/generales/relaciones.json', { eager: true, import: 'default' });

/** The programs of a historical election, read from disk at build time and checked with the same schema. */
function historicalPrograms(id: HistoricalElectionId): Program[] {
  const dir = join(process.cwd(), 'src', 'data', ...id.split('/'), 'programas');
  if (!existsSync(dir)) return [];
  const schema = createProgramSchema(id);
  return readdirSync(dir)
    .filter((name) => name.endsWith('.json'))
    .sort()
    .map((name) => schema.parse(JSON.parse(readFileSync(join(dir, name), 'utf8').replace(/^\uFEFF/, ''))))
    .sort((a, b) => a.acronym.localeCompare(b.acronym));
}

const HISTORICAL_CANDIDACIES_IDS = new Set<HistoricalElectionId>([
  '1977/generales',
  '1979/generales',
  '1982/generales',
  '1986/generales',
  '1989/generales',
  '1993/generales',
  '1996/generales',
  '2000/generales',
  '2004/generales',
  '2008/generales',
  '2011/generales',
  '2015/generales',
  'repeticiones/2016/generales',
  '2019/generales',
  'repeticiones/2019/generales',
]);

function buildHistorical(id: HistoricalElectionId): GeneralElectionContext {
  const m = historicalModules(id);
  const r = routesFor(id);
  const res = m.results as unknown as {
    resultsConfig: GeneralResultsConfig;
    constituencySeats: Record<string, number>;
    constituencySeatsPrevious: Record<string, Record<string, number>>;
    constituencySharesPrevious: Record<string, Record<string, number>>;
    spainSharesPrevious: Record<string, number>;
    previousElection: { year: string };
    regionalAcronyms: Record<string, Record<string, string>>;
    senateConstituencies: SenateConstituency[];
    senateElectedSeats: number;
    resultsParties: ResultsParty[];
    OTHER_PARTY_COLOR: string;
  };
  const hasPrevious = Object.keys(res.constituencySeatsPrevious).length > 0;
  const hasSenatePrevious = res.resultsParties.some((party) => (party.senateSeatsPrevious ?? 0) > 0);
  const { shortName } = m.election.election;
  const programs = historicalPrograms(id);
  const published = programs.filter((program) => program.hasProgram);
  const measures = programs.flatMap(announcedMeasures);
  const leg = legislatureByElectionId(id);
  return {
    id,
    election: m.election.election as unknown as ElectionInfo,
    electionLabel: m.election.electionLabel,
    routes: r,
    programs,
    publishedPrograms: published,
    allMeasures: measures,
    totalMeasures: measures.length,
    partiesRunning: runningPartyCount(id, programs.length),
    getProgram: (partyId: string) => {
      const found = programs.find((program) => program.id === partyId);
      if (!found) throw new Error(`Unknown program (${id}): ${partyId}`);
      return found;
    },
    presence: createPresence(m.presence, programs),
    relations: createRelations(RELATION_FILES[`/src/data/${id}/relaciones.json`] ?? { relaciones: [] }, programs),
    sphere: buildSphereData(measures),
    congress: {
      seats: m.congress.CONGRESS_SEATS,
      majority: m.congress.ABSOLUTE_MAJORITY,
      groups: m.congress.congressGroups,
    },
    senate: {
      seats: m.senate.SENATE_SEATS,
      electedSeats: m.senate.SENATE_ELECTED_SEATS,
      autonomousSeats: m.senate.SENATE_AUTONOMOUS_SEATS,
      majority: m.senate.SENATE_ABSOLUTE_MAJORITY,
      groups: m.senate.senateGroups,
    },
    results: {
      config: res.resultsConfig,
      constituencySeats: res.constituencySeats,
      constituencySeatsPrevious: res.constituencySeatsPrevious,
      constituencySharesPrevious: res.constituencySharesPrevious,
      spainSharesPrevious: res.spainSharesPrevious,
      previousYear: hasPrevious ? res.previousElection.year : '',
      hasSenatePrevious,
      regionalAcronyms: res.regionalAcronyms,
      senateConstituencies: res.senateConstituencies,
      senateElectedSeats: res.senateElectedSeats,
      parties: res.resultsParties,
      otherPartyColor: res.OTHER_PARTY_COLOR,
    },
    calendar: {
      electionDate: m.calendar.ELECTION_DATE,
      schedule: m.calendar.ELECTION_DAY_SCHEDULE,
      events: m.calendar.calendarEvents,
      officialSite: m.calendar.OFFICIAL_SITE,
      officialResultsSite: m.calendar.OFFICIAL_RESULTS_SITE,
    },
    keyFindingsByParty: ANALYSIS_FILES[`/src/data/${id}/analysis.json`]?.keyFindingsByParty ?? {},
    downloadFileNames: DOWNLOAD_NAME_FILES[`/src/data/${id}/download-names.ts`]?.downloadFileNames ?? {},
    summaryDownloadFileName: '',
    features: {
      hasBanner: false,
      hasPolls: false,
      hasDebates: HISTORICAL_WITH_DEBATES.has(id),
      hasTests: false,
      hasInfo: false,
      hasFeed: false,
      hasSenate: Boolean(res.resultsConfig.senateFeedUrl),
      hasCandidaciesJson: HISTORICAL_CANDIDACIES_IDS.has(id),
      hasShareCards: false,
    },
    tools: [
      { name: 'Resultados', href: r.results(), text: `Escaños, senadores, votos y participación definitivos del ${shortName}, provincia a provincia y municipio a municipio.` },
      ...(published.length > 0
        ? [{ name: 'Categorías', href: r.categories(), text: `Compara el peso de cada tema en los programas del ${shortName}.` }]
        : []),
      {
        name: 'Simulador',
        href: r.simulator(),
        text: `Reparte los ${m.congress.CONGRESS_SEATS} escaños del Congreso (mayoría en ${m.congress.ABSOLUTE_MAJORITY}) y prueba los pactos posibles tras el ${shortName}.`,
      },
      ...(leg
        ? [
            {
              name: 'Votaciones',
              href: r.legislature(leg.id),
              text: leg.hasPartyVotes
                ? `Qué votó cada partido en la ${leg.roman} legislatura (${leg.years}) surgida del ${shortName}.`
                : `Totales del Pleno en la ${leg.roman} legislatura (${leg.years}) surgida del ${shortName}.`,
            },
          ]
        : []),
      { name: 'Calendario', href: r.calendar(), text: `Fechas clave de la convocatoria, la campaña, la constitución de las Cortes y la investidura del ${shortName}.` },
    ],
    partyResults: (program) => partyResultsFor(program, id, res.resultsParties),
  };
}

export function getGeneralElection(electionId: string = DEFAULT_ELECTION_ID): GeneralElectionContext {
  const id: GeneralElectionId = isGeneralElection(electionId) ? electionId : DEFAULT_ELECTION_ID as GeneralElectionId;
  const existing = cache.get(id);
  if (existing) return existing;
  const built =
    id === '2023/generales'
      ? build2023()
      : id === '2026/generales'
        ? build2026()
        : buildHistorical(id);
  cache.set(id, built);
  return built;
}

export const isGeneralElection = (electionId: string): electionId is GeneralElectionId =>
  electionId === '2026/generales' || electionId === '2023/generales' || (HISTORICAL_ELECTION_IDS as readonly string[]).includes(electionId);
