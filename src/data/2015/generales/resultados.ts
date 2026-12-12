import previous from './resultados-previos.json' with { type: 'json' };
import { OFFICIAL_RESULTS_SITE } from './calendario.ts';
import type { ResultsStatus, ResultsParty, SenateConstituency } from '@/lib/election-data';

export const resultsConfig = {
  status: 'definitivo' as ResultsStatus,
  opensAt: '2015-12-20T20:00:00+02:00',
  feedUrl: '/resultados/datos/espana.json',
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
  /** El mapa por sección censal y mesa (`npm run mapas:mesas:publicar`). */
  mesaMap: { congreso: '02201512', senado: '03201512' },
} as const;

export const constituencySeats: Record<string, number> = {"10":4,"11":9,"12":5,"13":5,"14":6,"15":8,"16":3,"17":6,"18":7,"19":3,"20":6,"21":5,"22":3,"23":5,"24":5,"25":4,"26":4,"27":4,"28":36,"29":11,"30":10,"31":5,"32":4,"33":8,"34":3,"35":8,"36":7,"37":4,"38":7,"39":5,"40":3,"41":12,"42":2,"43":6,"44":3,"45":6,"46":15,"47":5,"48":8,"49":3,"50":7,"51":1,"52":1,"04":6,"07":8,"02":4,"05":3,"09":4,"08":31,"06":6,"01":4,"03":12};
export const regionalAcronyms: Record<string, Record<string, string>> = {};
export const previousElection = { year: "20N", label: "noviembre de 2011" } as const;
export const constituencySeatsPrevious: Record<string, Record<string, number>> = previous.seats;
export const constituencySharesPrevious: Record<string, Record<string, number>> = previous.shares;
export const spainSharesPrevious: Record<string, number> = previous.spainShares;

const ISLAND_PROVINCES = new Set(['07', '35', '38']);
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
];

export const senateConstituencies: SenateConstituency[] = [
  ...Object.keys(constituencySeats)
    .filter((code) => !ISLAND_PROVINCES.has(code))
    .map((code) => ({ code, name: code, province: code, seats: code === '51' || code === '52' ? 2 : 4 })),
  ...ISLANDS,
];

export const senateElectedSeats = senateConstituencies.reduce((sum, constituency) => sum + constituency.seats, 0);

export const resultsParties: ResultsParty[] = [
  {
    id: "bildu",
    acronym: "EH Bildu",
    name: "Euskal Herria Bildu",
    color: "#00c1a2",
    seats2023: 7,
    seatsPrevious: 7,
    programId: "eh-bildu",
    aliases: [],
  },
  {
    id: "erc",
    acronym: "ERC",
    name: "Esquerra Republicana de Catalunya",
    color: "#ffa51f", color2: "#f95735",
    seats2023: 0,
    seatsPrevious: 0,
    programId: "erc",
    aliases: [],
  },
  {
    id: "iu",
    acronym: "IU",
    name: "Izquierda Unida",
    color: "#a91e22",
    seats2023: 11,
    seatsPrevious: 11,
    programId: "iu",
    aliases: [],
  },
  {
    id: "unidas-podemos",
    acronym: "Podemos",
    name: "Podemos",
    color: "#7a2c85",
    seats2023: 0,
    seatsPrevious: 0,
    programId: "podemos",
    aliases: [],
  },
  {
    id: "psoe",
    acronym: "PSOE",
    name: "Partido Socialista Obrero Español",
    color: "#e30613",
    seats2023: 110,
    seatsPrevious: 110,
    programId: "psoe",
    aliases: [],
  },
  {
    id: "pnv",
    acronym: "EAJ-PNV",
    name: "Partido Nacionalista Vasco",
    color: "#2e8b57",
    seats2023: 5,
    seatsPrevious: 5,
    programId: "eaj-pnv",
    aliases: [],
  },
  {
    id: "cdc",
    acronym: "DL",
    name: "Democràcia i Llibertat",
    color: "#0a4a9e",
    seats2023: 0,
    seatsPrevious: 0,
    programId: "cdc",
    aliases: [],
  },
  {
    id: "cc",
    acronym: "CC",
    name: "Coalición Canaria",
    color: "#f4d03f",
    seats2023: 0,
    seatsPrevious: 0,
    programId: "cc",
    aliases: [],
  },
  {
    id: "cs",
    acronym: "Cs",
    name: "Ciudadanos",
    color: "#f48f1d",
    seats2023: 0,
    seatsPrevious: 0,
    programId: "cs",
    aliases: [],
  },
  {
    id: "pp",
    acronym: "PP",
    name: "Partido Popular",
    color: "#1d84ce",
    seats2023: 186,
    seatsPrevious: 186,
    programId: "pp",
    aliases: [],
  },
];

export const OTHER_PARTY_COLOR = '#8c8c8c';
