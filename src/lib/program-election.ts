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

const PROGRAM_FILES = import.meta.glob<unknown>('/src/data/*/municipales/programas/*.json', { eager: true, import: 'default' });

export function municipalPrograms(id: MunicipalProgramElectionId): Program[] {
  const schema = createProgramSchema(id);
  return Object.entries(PROGRAM_FILES)
    .filter(([path]) => path.startsWith(`/src/data/${id}/programas/`))
    .map(([, raw]) => schema.parse(raw));
}

type PageFields = 'election' | 'routes' | 'getProgram' | 'keyFindingsByParty' | 'downloadFileNames' | 'summaryDownloadFileName' | 'features';

export type ProgramElection = Pick<GeneralElectionContext, PageFields> & { id: string; isMunicipal: boolean };

export function getProgramElection(id: string): ProgramElection {
  if (!isMunicipalProgramElection(id)) return { ...getGeneralElection(id), isMunicipal: false };
  const { election, keyFindingsByParty, downloadFileNames } = MUNICIPAL_PROGRAM_ELECTIONS[id];
  const programs = municipalPrograms(id);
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
