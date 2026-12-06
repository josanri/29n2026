/**
 * The election of a page of a program: a general election (`getGeneralElection`) or a municipal election that has
 * the program of a party but no site of its own (its home, its results and its calendar are in the archive).
 * The three pages of a program (the party, its measures and its blocks) take their data from here.
 */
import type { KeyFinding, ElectionInfo } from './election-data';
import { getGeneralElection, type GeneralElectionContext } from './general-election';
import { createProgramSchema } from './program-schema';
import type { Program } from './programs';
import { routesFor } from './routes';
import { keyFindingsByParty as findings2023 } from '@/data/2023/municipales/analysis';
import { keyFindingsByParty as findingsAragon2026 } from '@/data/2026/autonomicas/aragon/analysis';
import { keyFindingsByParty as findingsAndalucia2026 } from '@/data/2026/autonomicas/andalucia/analysis';

export const MUNICIPAL_PROGRAM_ELECTIONS = {
  '2023/municipales': {
    election: {
      id: '2023/municipales',
      year: 2023,
      kind: 'municipales',
      place: 'España',
      shortName: '28M',
      name: 'Elecciones municipales',
      date: '2023-05-28',
      longDate: '28 de mayo de 2023',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findings2023,
    downloadFileNames: {
      erc: 'programa-erc-am-programa-marc-municipals-2023.pdf',
      upn: 'programa-upn-foral-municipal-2023.pdf',
    } as Record<string, string>,
  },
};

export type MunicipalProgramElectionId = keyof typeof MUNICIPAL_PROGRAM_ELECTIONS;

export const isMunicipalProgramElection = (id: string): id is MunicipalProgramElectionId =>
  Object.hasOwn(MUNICIPAL_PROGRAM_ELECTIONS, id);

/**
 * The autonomic elections of 2026 whose programs the site has analysed. Like the municipal ones they have no site of
 * their own: the page of the party, its measures and its blocks live under `/<id>/partidos/`, and the results are
 * in the archive (`/2026/autonomicas/<place>/resultados/`).
 */
export const AUTONOMIC_PROGRAM_ELECTIONS = {
  '2026/autonomicas/aragon': {
    election: {
      id: '2026/autonomicas/aragon',
      year: 2026,
      kind: 'autonomicas',
      place: 'Aragón',
      shortName: '8F',
      name: 'Elecciones a las Cortes de Aragón',
      date: '2026-02-08',
      longDate: '8 de febrero de 2026',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsAragon2026,
    downloadFileNames: {
      cha: 'programa-cha-a-favor-de-aragon-2026.pdf',
      'iu-sumar': 'programa-iu-sumar-el-valor-de-la-gente-2026.pdf',
    } as Record<string, string>,
  },
  '2026/autonomicas/andalucia': {
    election: {
      id: '2026/autonomicas/andalucia',
      year: 2026,
      kind: 'autonomicas',
      place: 'Andalucía',
      shortName: '17M',
      name: 'Elecciones al Parlamento de Andalucía',
      date: '2026-05-17',
      longDate: '17 de mayo de 2026',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsAndalucia2026,
    downloadFileNames: {
      psoe: 'programa-psoe-a-plan-montero-2026.pdf',
      pp: 'programa-pp-a-con-la-fuerza-de-andalucia-2026.pdf',
      'adelante-andalucia': 'programa-adelante-andalucia-programa-de-gobierno-2026.pdf',
    } as Record<string, string>,
  },
};

export type AutonomicProgramElectionId = keyof typeof AUTONOMIC_PROGRAM_ELECTIONS;

export const isAutonomicProgramElection = (id: string): id is AutonomicProgramElectionId =>
  Object.hasOwn(AUTONOMIC_PROGRAM_ELECTIONS, id);

/** An election with programs but no site of its own: a municipal election of 2023 or an autonomic election of 2026. */
export const isLocalProgramElection = (id: string) => isMunicipalProgramElection(id) || isAutonomicProgramElection(id);

const PROGRAM_FILES = {
  ...import.meta.glob<unknown>('/src/data/*/municipales/programas/*.json', { eager: true, import: 'default' }),
  ...import.meta.glob<unknown>('/src/data/*/autonomicas/*/programas/*.json', { eager: true, import: 'default' }),
};

export function municipalPrograms(id: MunicipalProgramElectionId | AutonomicProgramElectionId): Program[] {
  const schema = createProgramSchema(id);
  return Object.entries(PROGRAM_FILES)
    .filter(([path]) => path.startsWith(`/src/data/${id}/programas/`))
    .map(([, raw]) => schema.parse(raw));
}

type PageFields = 'election' | 'routes' | 'getProgram' | 'keyFindingsByParty' | 'downloadFileNames' | 'summaryDownloadFileName' | 'features';

export type ProgramElection = Pick<GeneralElectionContext, PageFields> & { id: string; isMunicipal: boolean };

export function getProgramElection(id: string): ProgramElection {
  if (!isLocalProgramElection(id)) return { ...getGeneralElection(id), isMunicipal: false };
  const { election, keyFindingsByParty, downloadFileNames } = isMunicipalProgramElection(id)
    ? MUNICIPAL_PROGRAM_ELECTIONS[id]
    : AUTONOMIC_PROGRAM_ELECTIONS[id as AutonomicProgramElectionId];
  const programs = municipalPrograms(id as MunicipalProgramElectionId | AutonomicProgramElectionId);
  return {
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
}
