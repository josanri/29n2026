/**
 * Resultados definitivos de las elecciones generales del 23 de julio de 2023 (23J).
 * Fuente: Ministerio del Interior (`PROV_02_202307_1.xlsx`) y Junta Electoral Central (BOE-A-2023-18907).
 */
import { OFFICIAL_RESULTS_SITE } from './calendario.ts';
import previous from './resultados-previos.json' with { type: 'json' };
import type { ResultsStatus, SenateConstituency, ResultsParty } from '@/lib/election-data';

export const resultsConfig = {
  status: 'definitivo' as ResultsStatus,
  /** Hora de cierre de los colegios (20:00 en la península, horario de verano). */
  opensAt: '2023-07-23T20:00:00+02:00',
  /** Resultados por circunscripción, en la ruta de la elección. */
  feedUrl: '/resultados/datos/espana.json',
  /** Resultados del Senado: los candidatos de las 59 circunscripciones (`senateConstituencies`). */
  senateFeedUrl: '/resultados/datos/senado.json',
  /** Resultados por municipio de una provincia: `{provincia}` es su código INE de dos cifras. */
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  /** Resultados por distrito de las grandes ciudades: `{municipio}` es su código INE de cinco cifras. */
  districtFeedUrl: '/resultados/datos/distritos-{municipio}.json',
  /** El mapa de los distritos de una ciudad (`scripts/district_maps.py`, secciones censales del INE). */
  districtMapUrl: '/mapas/distritos/{municipio}.json',
  /** Los municipios con distritos en los datos del Ministerio (nivel 100 del nomenclátor). */
  districtTowns: ['08019', '28079', '29067', '41091', '46250', '48020', '50297'],
  /** Resultados por sección censal y mesa electoral (`npm run resultados:mesas`, Infoelectoral). */
  sectionFeedUrl: '/resultados/datos/secciones-{municipio}.json',
  /** Lista de municipios que ya tienen resultados por sección censal y mesa electoral. */
  sectionIndexUrl: '/resultados/datos/secciones-indice.json',
  /** El mapa de las secciones censales de un municipio (`npm run mapas:secciones`, INE). */
  sectionMapUrl: '/mapas/secciones/{municipio}.json',
  /** Participación de la jornada: los avances de las 14:00 y las 18:00. */
  turnoutFeedUrl: '/resultados/datos/participacion.json',
  /** Participación de los municipios de una provincia: `{provincia}` es su código INE de dos cifras. */
  turnoutTownsFeedUrl: '/resultados/datos/participacion-{provincia}.json',
  /** Evolución del recuento. */
  evolutionFeedUrl: '/resultados/datos/evolucion.json',
  /** Mapa de los municipios de una provincia (`scripts/municipal_maps.py`). */
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  /** El mapa por sección censal y mesa de toda España (`npm run mapas:mesas:publicar`): Congreso y Senado de julio de 2023. */
  mesaMap: { congreso: '02202307', senado: '03202307' },
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
} as const;

/** Escaños de cada circunscripción en el Congreso en el 23J 2023 (código INE de la provincia). La suma es 350. */
export const constituencySeats: Record<string, number> = {
  '01': 4, '02': 4, '03': 12, '04': 6, '05': 3, '06': 5, '07': 8, '08': 32, '09': 4, '10': 4,
  '11': 9, '12': 5, '13': 5, '14': 6, '15': 8, '16': 3, '17': 6, '18': 7, '19': 3, '20': 6,
  '21': 5, '22': 3, '23': 5, '24': 4, '25': 4, '26': 4, '27': 4, '28': 37, '29': 11, '30': 10,
  '31': 5, '32': 4, '33': 7, '34': 3, '35': 8, '36': 7, '37': 4, '38': 7, '39': 5, '40': 3,
  '41': 12, '42': 2, '43': 6, '44': 3, '45': 6, '46': 16, '47': 5, '48': 8, '49': 3, '50': 7,
  '51': 1, '52': 1,
};

/** El nombre de un partido en algunas circunscripciones, cuando allí se presenta con otro. */
export const regionalAcronyms: Record<string, Record<string, string>> = {
  psoe: { '08': 'PSC', '17': 'PSC', '25': 'PSC', '43': 'PSC' },
};

/**
 * La comparación de esta elección es con la anterior: las generales de noviembre de 2019 (10N).
 * Fuente: Ministerio del Interior (`PROV_02_201911_1.xlsx`), con `scripts/import_2019_results.py`. Sumar cuenta las
 * listas que se integraron en él (Unidas Podemos, Más País, Compromís, Més Esquerra y CHA) y UPN, Navarra Suma.
 */
export const previousElection = { year: '2019', label: 'noviembre de 2019' } as const;
export const constituencySeatsPrevious: Record<string, Record<string, number>> = previous.seats;
export const constituencySharesPrevious: Record<string, Record<string, number>> = previous.shares;
export const spainSharesPrevious: Record<string, number> = previous.spainShares;

/**
 * Circunscripciones del Senado en julio de 2023 (LOREG, art. 165): 208 senadores elegidos en 59 circunscripciones.
 * En 2023 Eivissa-Formentera formaba una sola circunscripción de 1 senador.
 */
const ISLANDS: SenateConstituency[] = [
  { code: 'mallorca', name: 'Mallorca', province: '07', seats: 3, share: 0.77 },
  { code: 'menorca', name: 'Menorca', province: '07', seats: 1, share: 0.085 },
  { code: 'eivissa-formentera', name: 'Eivissa-Formentera', province: '07', seats: 1, share: 0.145, aliases: ['Ibiza-Formentera', 'Eivissa i Formentera'] },
  { code: 'gran-canaria', name: 'Gran Canaria', province: '35', seats: 3, share: 0.76 },
  { code: 'lanzarote', name: 'Lanzarote', province: '35', seats: 1, share: 0.14, aliases: ['Lanzarote-La Graciosa'] },
  { code: 'fuerteventura', name: 'Fuerteventura', province: '35', seats: 1, share: 0.1 },
  { code: 'tenerife', name: 'Tenerife', province: '38', seats: 3, share: 0.89 },
  { code: 'la-palma', name: 'La Palma', province: '38', seats: 1, share: 0.08 },
  { code: 'la-gomera', name: 'La Gomera', province: '38', seats: 1, share: 0.02 },
  { code: 'el-hierro', name: 'El Hierro', province: '38', seats: 1, share: 0.01 },
];
const ISLAND_PROVINCES = new Set(ISLANDS.map((island) => island.province));

/** Las 59 circunscripciones del Senado en 2023: 47 provincias con 4, Ceuta y Melilla con 2 y 10 islas o agrupaciones. */
export const senateConstituencies: SenateConstituency[] = [
  ...Object.keys(constituencySeats)
    .filter((code) => !ISLAND_PROVINCES.has(code))
    .map((code) => ({ code, name: code, province: code, seats: code === '51' || code === '52' ? 2 : 4 })),
  ...ISLANDS,
];

/** Los senadores elegidos directamente el 23J de 2023: 208. */
export const senateElectedSeats = senateConstituencies.reduce((sum, constituency) => sum + constituency.seats, 0);

const CATALONIA = ['08', '17', '25', '43'];
const BASQUE = ['01', '20', '48'];
const GALICIA = ['15', '27', '32', '36'];
const ANDALUSIA = ['04', '11', '14', '18', '21', '23', '29', '41'];

/** Las principales candidaturas del 23J 2023. El orden es el del hemiciclo, de izquierda a derecha. */
export const resultsParties: ResultsParty[] = ([
  {
    id: 'sumar',
    acronym: 'SUMAR',
    name: 'Sumar',
    color: '#e6007e',
    seats2023: 31,
    aliases: [
      'SUMAR',
      'SUMAR-EN COMÚ PODEM',
      'SUMAR-EN COMU PODEM',
      'COMPROMÍS-SUMAR',
      'COMPROMIS-SUMAR',
      'SUMAR GALICIA',
      'SUMAR ARAGÓN',
      'SUMAR ARAGON',
      'SUMAR ANDALUCÍA',
      'SUMAR ANDALUCIA',
      'SUMAR-MÉS',
      'SUMAR-MES',
      // Las siglas del fichero por mesas del Ministerio (`03022307.DAT`).
      'SUMAR - ECP',
      'SUMAR - COMPROMÍS',
      'MÉS PER MALLORCA-MÉS PER MENORCA-SUMAR',
    ],
    programId: 'sumar',
  },
  {
    id: 'adelante',
    acronym: 'AA',
    name: 'Adelante Andalucía',
    color: '#00a35a',
    seats2023: 0,
    aliases: ['ADELANTE', 'ADELANTE ANDALUCÍA', 'ADELANTE ANDALUCIA'],
    territory: ANDALUSIA,
    programId: 'adelante',
  },
  {
    id: 'psoe',
    acronym: 'PSOE',
    name: 'Partido Socialista Obrero Español',
    color: '#e30613',
    seats2023: 121,
    aliases: ['PSOE', 'PSC-PSOE', 'PSC', 'PSDEG-PSOE', 'PSE-EE (PSOE)', 'PSE-EE', 'PSN-PSOE', 'PSIB-PSOE'],
    programId: 'psoe',
  },
  {
    id: 'erc',
    acronym: 'ERC',
    name: 'Esquerra Republicana de Catalunya',
    color: '#ffa51f', color2: '#f95735',
    seats2023: 7,
    aliases: ['ERC'],
    territory: CATALONIA,
    programId: 'erc',
  },
  {
    id: 'bildu',
    acronym: 'EH Bildu',
    name: 'Euskal Herria Bildu',
    color: '#00c1a2',
    seats2023: 6,
    aliases: ['EH BILDU', 'BILDU'],
    territory: [...BASQUE, '31'],
    programId: 'eh-bildu',
  },
  {
    id: 'bng',
    acronym: 'BNG',
    name: 'Bloque Nacionalista Galego',
    color: '#5bb5e6',
    seats2023: 1,
    aliases: ['BNG', 'B.N.G.'],
    territory: GALICIA,
    programId: 'bng',
  },
  {
    id: 'junts',
    acronym: 'Junts',
    name: 'Junts per Catalunya',
    color: '#00a99d',
    seats2023: 7,
    aliases: ['JUNTS', 'JXCAT', 'JUNTS-JXCAT', 'JXCAT - JUNTS'],
    territory: CATALONIA,
    programId: 'jxcat',
  },
  {
    id: 'pnv',
    acronym: 'EAJ-PNV',
    name: 'Partido Nacionalista Vasco',
    color: '#2e8b57',
    seats2023: 5,
    aliases: ['EAJ-PNV', 'PNV'],
    territory: BASQUE,
    programId: 'eaj-pnv',
  },
  {
    id: 'cc',
    acronym: 'CC',
    name: 'Coalición Canaria',
    color: '#f4d03f',
    seats2023: 1,
    aliases: ['CC', 'CCA', 'CCa'],
    territory: ['35', '38'],
    programId: 'cc',
  },
  {
    id: 'upn',
    acronym: 'UPN',
    name: 'Unión del Pueblo Navarro',
    color: '#1b4a8a',
    seats2023: 1,
    aliases: ['UPN', 'U.P.N.'],
    territory: ['31'],
    programId: 'upn',
  },
  {
    id: 'pp',
    acronym: 'PP',
    name: 'Partido Popular',
    color: '#1d84ce',
    seats2023: 137,
    aliases: ['PP'],
    programId: 'pp',
  },
  {
    id: 'vox',
    acronym: 'VOX',
    name: 'Vox',
    color: '#63be21',
    seats2023: 33,
    aliases: ['VOX'],
    programId: 'vox',
  },
] satisfies ResultsParty[]).map((party) => ({
  ...party,
  seatsPrevious: (previous.partySeats as Record<string, number>)[party.id] ?? 0,
}));

/** El color de una candidatura que no está en la lista. */
export const OTHER_PARTY_COLOR = '#8a857a';
