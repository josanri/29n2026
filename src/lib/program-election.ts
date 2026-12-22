/**
 * The election of a page of a program: a general election (`getGeneralElection`) or a municipal, autonomic or
 * European election that has the program of a party but no site of its own (its home, its results and its calendar are in the archive).
 * The three pages of a program (the party, its measures and its blocks) take their data from here.
 *
 * Each of those elections is a folder of `src/data/` with an `eleccion.json` (the election and the names of the
 * downloads of its PDFs), an `analysis.json` («Las claves» of each party) and a `programas/` folder. A new election is
 * a new folder (`scripts/programas/nueva_eleccion.py`): nothing here changes, and its pages come from the routes
 * `src/pages/[year]/{autonomicas/[comunidad],municipales,europeas}/partidos/[party]/`.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { KeyFinding, ElectionInfo } from './election-data';
import { getGeneralElection, type GeneralElectionContext } from './general-election';
import { createProgramSchema } from './program-schema';
import type { Program } from './programs';
import { routesFor } from './routes';

/** What `src/data/<id>/eleccion.json` holds. */
interface ElectionFile {
  election: ElectionInfo;
  /** The name of the downloaded PDF of each party («programa-pp-aragon-2023.pdf»). */
  downloadFileNames: Record<string, string>;
}

export interface LocalProgramElectionEntry extends ElectionFile {
  keyFindingsByParty: Record<string, KeyFinding[]>;
}

const ELECTION_FILES = import.meta.glob<ElectionFile>(
  ['/src/data/*/municipales/eleccion.json', '/src/data/*/europeas/eleccion.json', '/src/data/*/autonomicas/*/eleccion.json'],
  { eager: true, import: 'default' },
);
const ANALYSIS_FILES = import.meta.glob<Record<string, KeyFinding[]>>(
  ['/src/data/*/municipales/analysis.json', '/src/data/*/europeas/analysis.json', '/src/data/*/autonomicas/*/analysis.json'],
  { eager: true, import: 'keyFindingsByParty' },
);

/** «/src/data/2023/autonomicas/aragon/eleccion.json» is «2023/autonomicas/aragon». */
const folderId = (path: string) => path.replace(/^\/src\/data\//, '').replace(/\/[^/]+$/, '');

const registry = (kind: ElectionInfo['kind']) => {
  const entries: Record<string, LocalProgramElectionEntry> = {};
  for (const [path, file] of Object.entries(ELECTION_FILES)) {
    if (file.election.kind !== kind) continue;
    const id = folderId(path);
    if (file.election.id !== id) throw new Error(`${path}: the id is ${file.election.id}, the folder is ${id}`);
    const analysis = ANALYSIS_FILES[`/src/data/${id}/analysis.json`];
    entries[id] = { ...file, keyFindingsByParty: analysis ?? {} };
  }
  // The newest first, as the lists of the site show them.
  return Object.fromEntries(Object.entries(entries).sort(([a], [b]) => b.localeCompare(a)));
};

/** The municipal elections whose programs the site has analysed. */
export const MUNICIPAL_PROGRAM_ELECTIONS = registry('municipales');
export type MunicipalProgramElectionId = string;
export const isMunicipalProgramElection = (id: string): id is MunicipalProgramElectionId =>
  Object.hasOwn(MUNICIPAL_PROGRAM_ELECTIONS, id);

/** The autonomic elections whose programs the site has analysed (their results are in the archive). */
export const AUTONOMIC_PROGRAM_ELECTIONS = registry('autonomicas');
export type AutonomicProgramElectionId = string;
export const isAutonomicProgramElection = (id: string): id is AutonomicProgramElectionId =>
  Object.hasOwn(AUTONOMIC_PROGRAM_ELECTIONS, id);

/**
 * The elections to the European Parliament whose programs the site has analysed. Like the autonomic ones they have no
 * site of their own: the page of the party, its measures and its blocks live under `/<id>/partidos/`, and the results
 * are in the archive (`/<year>/europeas/resultados/`, which lists these programs).
 */
export const EUROPEAN_PROGRAM_ELECTIONS = registry('europeas');
export type EuropeanProgramElectionId = string;
export const isEuropeanProgramElection = (id: string): id is EuropeanProgramElectionId =>
  Object.hasOwn(EUROPEAN_PROGRAM_ELECTIONS, id);

/** An election with programs but no site of its own: a municipal, an autonomic or a European election. */
export const isLocalProgramElection = (id: string) =>
  isMunicipalProgramElection(id) || isAutonomicProgramElection(id) || isEuropeanProgramElection(id);

type LocalProgramElectionId = MunicipalProgramElectionId | AutonomicProgramElectionId | EuropeanProgramElectionId;

let archiveCatalog: { kind: string; date: string }[] | undefined;

/**
 * Whether the archive has the results of a local program election, so that `/<year>/<kind>/resultados/` exists. An
 * autonomic one always has them (`nueva_eleccion.py` reads them); a municipal or European one has them if
 * `public/archivo/catalogo.json` lists it.
 */
export function hasArchiveResults(id: string): boolean {
  if (Object.hasOwn(AUTONOMIC_PROGRAM_ELECTIONS, id)) return true;
  if (!archiveCatalog) {
    const path = join(process.cwd(), 'public', 'archivo', 'catalogo.json');
    archiveCatalog = existsSync(path)
      ? ((JSON.parse(readFileSync(path, 'utf8')) as { elections?: { kind: string; date: string }[] }).elections ?? [])
      : [];
  }
  const [year, kind] = id.split('/');
  return archiveCatalog.some((entry) => entry.kind === kind && entry.date.startsWith(`${year}-`));
}

const programsCache = new Map<LocalProgramElectionId, Program[]>();
const electionCache = new Map<string, ProgramElection>();

/** The local elections of one kind with at least one program: the ids of the dynamic routes of the party pages. */
export const localProgramElectionIds = (kind: 'municipales' | 'autonomicas' | 'europeas') =>
  Object.keys(
    kind === 'municipales' ? MUNICIPAL_PROGRAM_ELECTIONS : kind === 'europeas' ? EUROPEAN_PROGRAM_ELECTIONS : AUTONOMIC_PROGRAM_ELECTIONS,
  ).filter((id) => municipalPrograms(id).length > 0);

export function municipalPrograms(id: LocalProgramElectionId): Program[] {
  const cached = programsCache.get(id);
  if (cached) return cached;
  const dir = join(process.cwd(), 'src', 'data', ...id.split('/'), 'programas');
  if (!existsSync(dir)) {
    programsCache.set(id, []);
    return [];
  }
  const schema = createProgramSchema(id);
  const parsed = readdirSync(dir)
    .filter((name) => name.endsWith('.json'))
    .sort()
    .map((name) => schema.parse(JSON.parse(readFileSync(join(dir, name), 'utf8').replace(/^\uFEFF/, ''))));
  programsCache.set(id, parsed);
  return parsed;
}

type PageFields = 'election' | 'routes' | 'getProgram' | 'keyFindingsByParty' | 'downloadFileNames' | 'summaryDownloadFileName' | 'features';

export type ProgramElection = Pick<GeneralElectionContext, PageFields> & { id: string; isMunicipal: boolean };

export function getProgramElection(id: string): ProgramElection {
  const cached = electionCache.get(id);
  if (cached) return cached;
  if (!isLocalProgramElection(id)) {
    const built = { ...getGeneralElection(id), isMunicipal: false };
    electionCache.set(id, built);
    return built;
  }
  const { election, keyFindingsByParty, downloadFileNames } = isMunicipalProgramElection(id)
    ? MUNICIPAL_PROGRAM_ELECTIONS[id]
    : isEuropeanProgramElection(id)
      ? EUROPEAN_PROGRAM_ELECTIONS[id]
      : AUTONOMIC_PROGRAM_ELECTIONS[id as AutonomicProgramElectionId];
  const programs = municipalPrograms(id as LocalProgramElectionId);
  const built: ProgramElection = {
    id,
    isMunicipal: true,
    election,
    routes: routesFor(id),
    getProgram: (partyId: string) => {
      const found = programs.find((program) => program.id === partyId);
      if (!found) throw new Error(`Unknown program (${id}): ${partyId}`);
      return found;
    },
    keyFindingsByParty,
    downloadFileNames,
    summaryDownloadFileName: '',
    features: {
      hasBanner: false,
      hasPolls: false,
      hasDebates: false,
      hasTests: false,
      hasInfo: false,
      hasFeed: false,
      hasSenate: false,
      hasCandidaciesJson: false,
      hasShareCards: false,
    },
  };
  electionCache.set(id, built);
  return built;
}
