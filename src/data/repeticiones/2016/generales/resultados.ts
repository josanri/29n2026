/**
 * Official results of the general election of 26 de junio de 2016 (26J).
 * Source: Ministerio del Interior (`PROV_02` Congress by constituency, `02_201606_1` by municipality,
 * `03_201606_1` Senate, `02201606_MESA` districts and turnout), with
 * `scripts/import_historical_generales.py`.
 */
import previous from './resultados-previos.json' with { type: 'json' };
import { OFFICIAL_RESULTS_SITE } from './calendario.ts';
import type { ResultsStatus, ResultsParty, SenateConstituency } from '@/lib/election-data';

export const resultsConfig = {
  status: 'definitivo' as ResultsStatus,
  opensAt: '2016-06-26T20:00:00+02:00',
  /** Results by constituency, in the path of the election. */
  feedUrl: '/resultados/datos/espana.json',
  /** The candidates of the 59 Senate constituencies. */
  senateFeedUrl: '/resultados/datos/senado.json',
  /** Results by municipality of a province: `{provincia}` is its two-digit INE code. */
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  /** Results by district of the big cities: `{municipio}` is its five-digit INE code. */
  districtFeedUrl: '/resultados/datos/distritos-{municipio}.json',
  districtMapUrl: '/mapas/distritos/{municipio}.json',
  districtTowns: ['08019', '28079', '29067', '41091', '46250', '48020', '50297'],
  /** The turnout of the day: the updates of 14:00 and 18:00, and the count. */
  turnoutFeedUrl: '/resultados/datos/participacion.json',
  turnoutTownsFeedUrl: '/resultados/datos/participacion-{provincia}.json',
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
  /** El mapa por sección censal y mesa (`npm run mapas:mesas:publicar`). */
  mesaMap: { congreso: '02201606', senado: '03201606' },
} as const;

/** Seats of each constituency in the Congress (INE code of the province). The sum is 350. */
export const constituencySeats: Record<string, number> = {"01": 4, "02": 4, "03": 12, "04": 6, "05": 3, "06": 6, "07": 8, "08": 31, "09": 4, "10": 4, "11": 9, "12": 5, "13": 5, "14": 6, "15": 8, "16": 3, "17": 6, "18": 7, "19": 3, "20": 6, "21": 5, "22": 3, "23": 5, "24": 4, "25": 4, "26": 4, "27": 4, "28": 36, "29": 11, "30": 10, "31": 5, "32": 4, "33": 8, "34": 3, "35": 8, "36": 7, "37": 4, "38": 7, "39": 5, "40": 3, "41": 12, "42": 2, "43": 6, "44": 3, "45": 6, "46": 16, "47": 5, "48": 8, "49": 3, "50": 7, "51": 1, "52": 1};

/** The name of a party in some constituencies, when it runs there with another list. */
export const regionalAcronyms: Record<string, Record<string, string>> = {"psoe": {"08": "PSC", "17": "PSC", "25": "PSC", "43": "PSC"}, "unidas-podemos": {"03": "À la valenciana", "08": "ECP", "12": "À la valenciana", "15": "En Marea", "17": "ECP", "25": "ECP", "27": "En Marea", "32": "En Marea", "36": "En Marea", "43": "ECP", "46": "À la valenciana"}};

/**
 * The previous general election (diciembre de 2015) is the base of the comparison.
 * In 20D 2015 Podemos (with its confluences) and IU ran apart: both count in Unidos Podemos, and Democràcia i
 * Llibertat counts as CDC.
 */
export const previousElection = { year: '20D', label: 'diciembre de 2015' } as const;
export const constituencySeatsPrevious: Record<string, Record<string, number>> = previous.seats;
export const constituencySharesPrevious: Record<string, Record<string, number>> = previous.shares;
export const spainSharesPrevious: Record<string, number> = previous.spainShares;

/** The 59 Senate constituencies (LOREG, art. 165): 47 provinces with 4, Ceuta and Melilla with 2 and 10 islands. */
const ISLANDS: SenateConstituency[] = [
  { code: 'mallorca', name: 'Mallorca', province: '07', seats: 3, share: 0.77 },
  { code: 'menorca', name: 'Menorca', province: '07', seats: 1, share: 0.085 },
  { code: 'eivissa-formentera', name: 'Eivissa-Formentera', province: '07', seats: 1, share: 0.145, aliases: ['Ibiza-Formentera', 'Eivissa i Formentera'] },
  { code: 'gran-canaria', name: 'Gran Canaria', province: '35', seats: 3, share: 0.76 },
  { code: 'lanzarote', name: 'Lanzarote', province: '35', seats: 1, share: 0.14 },
  { code: 'fuerteventura', name: 'Fuerteventura', province: '35', seats: 1, share: 0.1 },
  { code: 'tenerife', name: 'Tenerife', province: '38', seats: 3, share: 0.89 },
  { code: 'la-palma', name: 'La Palma', province: '38', seats: 1, share: 0.08 },
  { code: 'la-gomera', name: 'La Gomera', province: '38', seats: 1, share: 0.02 },
  { code: 'el-hierro', name: 'El Hierro', province: '38', seats: 1, share: 0.01 },
];
const ISLAND_PROVINCES = new Set(ISLANDS.map((island) => island.province));

export const senateConstituencies: SenateConstituency[] = [
  ...Object.keys(constituencySeats)
    .filter((code) => !ISLAND_PROVINCES.has(code))
    .map((code) => ({ code, name: code, province: code, seats: code === '51' || code === '52' ? 2 : 4 })),
  ...ISLANDS,
];

/** The senators elected directly: 208. */
export const senateElectedSeats = senateConstituencies.reduce((sum, constituency) => sum + constituency.seats, 0);

/** The families with deputies or senators, in the order of the hemicycle. */
export const resultsParties: ResultsParty[] = [
  {
    id: 'bildu',
    acronym: 'EH Bildu',
    name: 'Euskal Herria Bildu',
    color: '#00c1a2',
    seats2023: 2,
    seatsPrevious: 2,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'eh-bildu',
  },
  {
    id: 'erc',
    acronym: 'ERC',
    name: 'Esquerra Republicana de Catalunya',
    color: '#ffa51f', color2: '#f95735',
    seats2023: 9,
    seatsPrevious: 9,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'erc',
  },
  {
    id: 'unidas-podemos',
    acronym: 'UP',
    name: 'Unidos Podemos',
    color: '#7a2c85',
    seats2023: 71,
    seatsPrevious: 71,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'podemos',
  },
  {
    id: 'psoe',
    acronym: 'PSOE',
    name: 'Partido Socialista Obrero Español',
    color: '#e30613',
    seats2023: 90,
    seatsPrevious: 90,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'psoe',
  },
  {
    id: 'pnv',
    acronym: 'EAJ-PNV',
    name: 'Partido Nacionalista Vasco',
    color: '#2e8b57',
    seats2023: 6,
    seatsPrevious: 6,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'eaj-pnv',
  },
  {
    id: 'cdc',
    acronym: 'CDC',
    name: 'Convergència Democràtica de Catalunya',
    color: '#0a4a9e',
    seats2023: 8,
    seatsPrevious: 8,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'cdc',
  },
  {
    id: 'cc',
    acronym: 'CC',
    name: 'Coalición Canaria',
    color: '#f4d03f',
    seats2023: 1,
    seatsPrevious: 1,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'cc',
  },
  {
    id: 'cs',
    acronym: 'Cs',
    name: 'Ciudadanos',
    color: '#f48f1d',
    seats2023: 40,
    seatsPrevious: 40,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'cs',
  },
  {
    id: 'pp',
    acronym: 'PP',
    name: 'Partido Popular',
    color: '#1d84ce',
    seats2023: 123,
    seatsPrevious: 123,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'pp',
  },
  {
    id: 'asg',
    acronym: 'ASG',
    name: 'Agrupación Socialista Gomera',
    color: '#d21a1a',
    seats2023: 0,
    seatsPrevious: 0,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'asg',
  },
  {
    id: 'ahi',
    acronym: 'AHI',
    name: 'Agrupación Herreña Independiente',
    color: '#009c4c',
    seats2023: 0,
    seatsPrevious: 0,
    senateSeatsPrevious: 0,
    aliases: [],
    programId: 'ahi',
  },
];

export const OTHER_PARTY_COLOR = '#8c8c8c';
