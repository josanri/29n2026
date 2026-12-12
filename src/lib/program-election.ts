/**
 * The election of a page of a program: a general election (`getGeneralElection`) or a municipal, autonomic or
 * European election that has the program of a party but no site of its own (its home, its results and its calendar are in the archive).
 * The three pages of a program (the party, its measures and its blocks) take their data from here.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { KeyFinding, ElectionInfo } from './election-data';
import { getGeneralElection, type GeneralElectionContext } from './general-election';
import { createProgramSchema } from './program-schema';
import type { Program } from './programs';
import { routesFor } from './routes';
import { keyFindingsByParty as findings2023 } from '@/data/2023/municipales/analysis';
import { keyFindingsByParty as findingsMunicipales2019 } from '@/data/2019/municipales/analysis';
import { keyFindingsByParty as findingsMunicipales2015 } from '@/data/2015/municipales/analysis';
import { keyFindingsByParty as findingsMunicipales2011 } from '@/data/2011/municipales/analysis';
import { keyFindingsByParty as findingsAragon2023 } from '@/data/2023/autonomicas/aragon/analysis';
import { keyFindingsByParty as findingsCastillaYLeon2026 } from '@/data/2026/autonomicas/castilla-y-leon/analysis';
import { keyFindingsByParty as findingsExtremadura2025 } from '@/data/2025/autonomicas/extremadura/analysis';
import { keyFindingsByParty as findingsCataluna2024 } from '@/data/2024/autonomicas/cataluna/analysis';
import { keyFindingsByParty as findingsGalicia2024 } from '@/data/2024/autonomicas/galicia/analysis';
import { keyFindingsByParty as findingsPaisVasco2024 } from '@/data/2024/autonomicas/pais-vasco/analysis';
import { keyFindingsByParty as findingsAragon2026 } from '@/data/2026/autonomicas/aragon/analysis';
import { keyFindingsByParty as findingsAndalucia2026 } from '@/data/2026/autonomicas/andalucia/analysis';
import { keyFindingsByParty as findingsEuropeas1994 } from '@/data/1994/europeas/analysis';
import { keyFindingsByParty as findingsEuropeas1999 } from '@/data/1999/europeas/analysis';
import { keyFindingsByParty as findingsEuropeas2004 } from '@/data/2004/europeas/analysis';
import { keyFindingsByParty as findingsEuropeas2009 } from '@/data/2009/europeas/analysis';
import { keyFindingsByParty as findingsEuropeas2014 } from '@/data/2014/europeas/analysis';
import { keyFindingsByParty as findingsEuropeas2019 } from '@/data/2019/europeas/analysis';
import { keyFindingsByParty as findingsEuropeas2024 } from '@/data/2024/europeas/analysis';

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
      psoe: 'programa-psoe-marco-municipal-2023.pdf',
      iu: 'programa-iu-marco-municipales-2023.pdf',
      podemos: 'programa-podemos-marco-28m-2023.pdf',
      pnv: 'programa-eaj-pnv-municipales-2023.pdf',
      cs: 'programa-cs-marco-28m-2023.pdf',
      adelante: 'programa-adelante-andalucia-malaga-municipales-2023.pdf',
      'mas-madrid': 'programa-mas-madrid-madrid-saludable-municipales-2023.pdf',
      bng: 'programa-bng-nigran-municipais-2023.pdf',
    } as Record<string, string>,
  },
  '2019/municipales': {
    election: {
      id: '2019/municipales',
      year: 2019,
      kind: 'municipales',
      place: 'España',
      shortName: '26M',
      name: 'Elecciones municipales',
      date: '2019-05-26',
      longDate: '26 de mayo de 2019',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsMunicipales2019,
    downloadFileNames: {
      erc: 'programa-erc-programa-marc-municipals-2019.pdf',
      pnv: 'programa-eaj-pnv-municipales-2019.pdf',
    } as Record<string, string>,
  },
  '2015/municipales': {
    election: {
      id: '2015/municipales',
      year: 2015,
      kind: 'municipales',
      place: 'España',
      shortName: '24M',
      name: 'Elecciones municipales',
      date: '2015-05-24',
      longDate: '24 de mayo de 2015',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsMunicipales2015,
    downloadFileNames: {
      pnv: 'programa-eaj-pnv-euskadi-hazi-arazi-2015.pdf',
      iu: 'programa-iu-programa-marco-municipales-2015.pdf',
      pacma: 'programa-pacma-municipales-2015.pdf',
    } as Record<string, string>,
  },
  '2011/municipales': {
    election: {
      id: '2011/municipales',
      year: 2011,
      kind: 'municipales',
      place: 'España',
      shortName: '22M',
      name: 'Elecciones municipales',
      date: '2011-05-22',
      longDate: '22 de mayo de 2011',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsMunicipales2011,
    downloadFileNames: {
      bng: 'programa-bng-programa-marco-municipais-2011.pdf',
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
  '2024/autonomicas/pais-vasco': {
    election: {
      id: '2024/autonomicas/pais-vasco',
      year: 2024,
      kind: 'autonomicas',
      place: 'País Vasco',
      shortName: '21A',
      name: 'Elecciones al Parlamento Vasco',
      date: '2024-04-21',
      longDate: '21 de abril de 2024',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsPaisVasco2024,
    downloadFileNames: {
      pnv: 'programa-eaj-pnv-euskadi-2024.pdf',
      psoe: 'programa-pse-ee-euskadi-2024.pdf',
      podemos: 'programa-elkarrekin-podemos-euskadi-2024.pdf',
      'eh-bildu': 'programa-eh-bildu-euskadi-2024.pdf',
      sumar: 'programa-sumar-euskadi-2024.pdf',
      pp: 'programa-pp-euskadi-2024.pdf',
      pacma: 'programa-pacma-pais-vasco-2024.pdf',
    } as Record<string, string>,
  },
  '2024/autonomicas/galicia': {
    election: {
      id: '2024/autonomicas/galicia',
      year: 2024,
      kind: 'autonomicas',
      place: 'Galicia',
      shortName: '18F',
      name: 'Elecciones al Parlamento de Galicia',
      date: '2024-02-18',
      longDate: '18 de febrero de 2024',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsGalicia2024,
    downloadFileNames: {
      psoe: 'programa-psdeg-galicia-2024.pdf',
      bng: 'programa-bng-galicia-2024.pdf',
      vox: 'programa-vox-galicia-2024.pdf',
      pacma: 'programa-pacma-galicia-2024.pdf',
    } as Record<string, string>,
  },
  '2024/autonomicas/cataluna': {
    election: {
      id: '2024/autonomicas/cataluna',
      year: 2024,
      kind: 'autonomicas',
      place: 'Cataluña',
      shortName: '12M',
      name: 'Elecciones al Parlamento de Cataluña',
      date: '2024-05-12',
      longDate: '12 de mayo de 2024',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsCataluna2024,
    downloadFileNames: {
      erc: 'programa-erc-cataluna-2024.pdf',
      psc: 'programa-psc-cataluna-2024.pdf',
      junts: 'programa-junts-cataluna-2024.pdf',
      comuns: 'programa-comuns-cataluna-2024.pdf',
      vox: 'programa-vox-cataluna-2024.pdf',
      cs: 'programa-cs-cataluna-2024.pdf',
      cup: 'programa-cup-cataluna-2024.pdf',
      alianca: 'programa-alianca-cataluna-2024.pdf',
    } as Record<string, string>,
  },
  '2025/autonomicas/extremadura': {
    election: {
      id: '2025/autonomicas/extremadura',
      year: 2025,
      kind: 'autonomicas',
      place: 'Extremadura',
      shortName: '21D',
      name: 'Elecciones a la Asamblea de Extremadura',
      date: '2025-12-21',
      longDate: '21 de diciembre de 2025',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsExtremadura2025,
    downloadFileNames: {
      psoe: 'programa-psoe-extremadura-2025.pdf',
      'unidas-por-extremadura': 'programa-unidas-por-extremadura-2025.pdf',
      pp: 'programa-pp-extremadura-2025.pdf',
      vox: 'programa-vox-extremadura-2025.pdf',
      cs: 'programa-cs-extremadura-2025.pdf',
      'mundo-mas-justo': 'programa-mundo-mas-justo-extremadura-2025.pdf',
    } as Record<string, string>,
  },
  '2026/autonomicas/castilla-y-leon': {
    election: {
      id: '2026/autonomicas/castilla-y-leon',
      year: 2026,
      kind: 'autonomicas',
      place: 'Castilla y León',
      shortName: '15M',
      name: 'Elecciones a las Cortes de Castilla y León',
      date: '2026-03-15',
      longDate: '15 de marzo de 2026',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsCastillaYLeon2026,
    downloadFileNames: {
      pp: 'programa-pp-castilla-y-leon-2026.pdf',
      psoe: 'programa-psoe-castilla-y-leon-2026.pdf',
      'mundo-mas-justo': 'programa-mundo-mas-justo-castilla-y-leon-2026.pdf',
      vox: 'programa-vox-castilla-y-leon-2026.pdf',
    } as Record<string, string>,
  },
  '2023/autonomicas/aragon': {
    election: {
      id: '2023/autonomicas/aragon',
      year: 2023,
      kind: 'autonomicas',
      place: 'Aragón',
      shortName: '28M',
      name: 'Elecciones a las Cortes de Aragón',
      date: '2023-05-28',
      longDate: '28 de mayo de 2023',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsAragon2023,
    downloadFileNames: {
      pp: 'programa-pp-aragon-por-encima-de-todo-2023.pdf',
      cha: 'programa-cha-aragon-2023.pdf',
      psoe: 'programa-psoe-lectura-facil-aragon-2023.pdf',
      'teruel-existe': 'programa-teruel-existe-aragon-2023.pdf',
    } as Record<string, string>,
  },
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
      'teruel-existe': 'programa-teruel-existe-aragon-2026.pdf',
      par: 'programa-par-aragon-2026.pdf',
      psoe: 'programa-psoe-aragon-2026.pdf',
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
      vox: 'programa-vox-andalucia-2026.pdf',
      'por-andalucia': 'programa-por-andalucia-2026.pdf',
    } as Record<string, string>,
  },
};

export type AutonomicProgramElectionId = keyof typeof AUTONOMIC_PROGRAM_ELECTIONS;

export const isAutonomicProgramElection = (id: string): id is AutonomicProgramElectionId =>
  Object.hasOwn(AUTONOMIC_PROGRAM_ELECTIONS, id);

/**
 * The elections to the European Parliament whose programs the site has analysed. Like the autonomic ones they have no
 * site of their own: the page of the party, its measures and its blocks live under `/<id>/partidos/`, and the results
 * are in the archive (`/<year>/europeas/resultados/`, which lists these programs).
 */
export const EUROPEAN_PROGRAM_ELECTIONS = {
  '1994/europeas': {
    election: {
      id: '1994/europeas',
      year: 1994,
      kind: 'europeas',
      place: 'España',
      shortName: '12J',
      name: 'Elecciones al Parlamento Europeo',
      date: '1994-06-12',
      longDate: '12 de junio de 1994',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsEuropeas1994,
    downloadFileNames: {
      'ruiz-mateos': 'programa-agrupacion-ruiz-mateos-europeas-1994.pdf',
    } as Record<string, string>,
  },
  '1999/europeas': {
    election: {
      id: '1999/europeas',
      year: 1999,
      kind: 'europeas',
      place: 'España',
      shortName: '13J',
      name: 'Elecciones al Parlamento Europeo',
      date: '1999-06-13',
      longDate: '13 de junio de 1999',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsEuropeas1999,
    downloadFileNames: {
      bng: 'programa-bng-europeas-1999.pdf',
    } as Record<string, string>,
  },
  '2004/europeas': {
    election: {
      id: '2004/europeas',
      year: 2004,
      kind: 'europeas',
      place: 'España',
      shortName: '13J',
      name: 'Elecciones al Parlamento Europeo',
      date: '2004-06-13',
      longDate: '13 de junio de 2004',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsEuropeas2004,
    downloadFileNames: {
      pnv: 'programa-eaj-pnv-galeusca-europeas-2004.pdf',
    } as Record<string, string>,
  },
  '2009/europeas': {
    election: {
      id: '2009/europeas',
      year: 2009,
      kind: 'europeas',
      place: 'España',
      shortName: '7J',
      name: 'Elecciones al Parlamento Europeo',
      date: '2009-06-07',
      longDate: '7 de junio de 2009',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsEuropeas2009,
    downloadFileNames: {
      iu: 'programa-iu-europeas-2009.pdf',
      pnv: 'programa-eaj-pnv-europeas-2009.pdf',
    } as Record<string, string>,
  },
  '2014/europeas': {
    election: {
      id: '2014/europeas',
      year: 2014,
      kind: 'europeas',
      place: 'España',
      shortName: '25M',
      name: 'Elecciones al Parlamento Europeo',
      date: '2014-05-25',
      longDate: '25 de mayo de 2014',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsEuropeas2014,
    downloadFileNames: {
      pp: 'programa-pp-espana-por-europa-2014.pdf',
      pnv: 'programa-eaj-pnv-mas-euskadi-otra-europa-2014.pdf',
      equo: 'programa-equo-europeas-2014.pdf',
      ciu: 'programa-ciu-20-punts-per-europa-2014.pdf',
    } as Record<string, string>,
  },
  '2019/europeas': {
    election: {
      id: '2019/europeas',
      year: 2019,
      kind: 'europeas',
      place: 'España',
      shortName: '26M',
      name: 'Elecciones al Parlamento Europeo',
      date: '2019-05-26',
      longDate: '26 de mayo de 2019',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsEuropeas2019,
    downloadFileNames: {
      psoe: 'programa-psoe-europeas-2019.pdf',
      vox: 'programa-vox-europeas-2019.pdf',
      podemos: 'programa-podemos-europeas-2019.pdf',
      iu: 'programa-iu-europeas-2019.pdf',
    } as Record<string, string>,
  },
  '2024/europeas': {
    election: {
      id: '2024/europeas',
      year: 2024,
      kind: 'europeas',
      place: 'España',
      shortName: '9J',
      name: 'Elecciones al Parlamento Europeo',
      date: '2024-06-09',
      longDate: '9 de junio de 2024',
      sections: [],
    } satisfies ElectionInfo,
    keyFindingsByParty: findingsEuropeas2024,
    downloadFileNames: {
      psoe: 'programa-psoe-mas-europa-2024.pdf',
      pp: 'programa-pp-nuestros-compromisos-europeas-2024.pdf',
      vox: 'programa-vox-europeas-2024.pdf',
      podemos: 'programa-podemos-europeas-2024.pdf',
      cs: 'programa-cs-europeas-2024.pdf',
      bng: 'programa-bng-europeas-2024.pdf',
      pacma: 'programa-pacma-europeas-2024.pdf',
      erc: 'programa-erc-ale-europeas-2024.pdf',
    } as Record<string, string>,
  },
};

export type EuropeanProgramElectionId = keyof typeof EUROPEAN_PROGRAM_ELECTIONS;

export const isEuropeanProgramElection = (id: string): id is EuropeanProgramElectionId =>
  Object.hasOwn(EUROPEAN_PROGRAM_ELECTIONS, id);

/** An election with programs but no site of its own: a municipal, an autonomic or a European election. */
export const isLocalProgramElection = (id: string) =>
  isMunicipalProgramElection(id) || isAutonomicProgramElection(id) || isEuropeanProgramElection(id);

type LocalProgramElectionId = MunicipalProgramElectionId | AutonomicProgramElectionId | EuropeanProgramElectionId;

const programsCache = new Map<LocalProgramElectionId, Program[]>();
const electionCache = new Map<string, ProgramElection>();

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
