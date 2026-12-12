import previous from './resultados-previos.json' with { type: 'json' };
import { OFFICIAL_RESULTS_SITE } from './calendario.ts';
import type { ResultsStatus, ResultsParty, SenateConstituency } from '@/lib/election-data';

export const resultsConfig = {
  status: 'definitivo' as ResultsStatus,
  opensAt: '1977-06-15T20:00:00+02:00',
  feedUrl: '/resultados/datos/espana.json',
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
} as const;

export const constituencySeats: Record<string, number> = {"10":5,"11":8,"12":5,"13":5,"14":7,"15":9,"16":4,"17":5,"18":7,"19":3,"20":7,"21":5,"22":3,"23":7,"24":6,"25":4,"26":4,"27":5,"28":32,"29":8,"30":8,"31":5,"32":5,"33":10,"34":3,"35":6,"36":8,"37":4,"38":7,"39":5,"40":3,"41":12,"42":3,"43":5,"44":3,"45":5,"46":15,"47":5,"48":10,"49":4,"50":8,"51":1,"52":1,"04":5,"07":6,"02":4,"05":3,"09":4,"08":33,"06":7,"01":4,"03":9};
export const regionalAcronyms: Record<string, Record<string, string>> = {};
export const previousElection = { year: "", label: "" } as const;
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
    id: "erc",
    acronym: "ERC",
    name: "Esquerra Republicana de Catalunya",
    color: "#ffa51f", color2: "#f95735",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "pce",
    acronym: "PCE",
    name: "Partido Comunista de España",
    color: "#b91c1c",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "ee",
    acronym: "EE",
    name: "Euskadiko Ezkerra",
    color: "#3b9c5c",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "psp",
    acronym: "PSP",
    name: "Partido Socialista Popular",
    color: "#dc2626",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "psoe",
    acronym: "PSOE",
    name: "Partido Socialista Obrero Español",
    color: "#e30613",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "pnv",
    acronym: "EAJ-PNV",
    name: "Partido Nacionalista Vasco",
    color: "#2e8b57",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "ciu",
    acronym: "CiU",
    name: "Convergència i Unió",
    color: "#1b4f9c",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "par",
    acronym: "PAR",
    name: "Partido Aragonés",
    color: "#eab308",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "ucd",
    acronym: "UCD",
    name: "Unión de Centro Democrático",
    color: "#147d31",
    color2: "#ff6711",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "x-udc-idcc",
    acronym: "UDC-IDCC",
    name: "UDC-IDCC",
    color: "#003194",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "x-indep",
    acronym: "INDEP",
    name: "INDEP",
    color: "#8c8c8c",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "pp",
    acronym: "AP",
    name: "Alianza Popular",
    color: "#1d84ce",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
];

export const OTHER_PARTY_COLOR = '#8c8c8c';
