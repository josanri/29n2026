import previous from './resultados-previos.json' with { type: 'json' };
import { OFFICIAL_RESULTS_SITE } from './calendario.ts';
import type { ResultsStatus, ResultsParty, SenateConstituency } from '@/lib/election-data';

export const resultsConfig = {
  status: 'definitivo' as ResultsStatus,
  opensAt: '1979-03-01T20:00:00+02:00',
  feedUrl: '/resultados/datos/espana.json',
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
} as const;

export const constituencySeats: Record<string, number> = {"10":5,"11":8,"12":5,"13":5,"14":7,"15":9,"16":4,"17":5,"18":7,"19":3,"20":7,"21":5,"22":3,"23":7,"24":6,"25":4,"26":4,"27":5,"28":32,"29":8,"30":8,"31":5,"32":5,"33":10,"34":3,"35":6,"36":8,"37":4,"38":7,"39":5,"40":3,"41":12,"42":3,"43":5,"44":3,"45":5,"46":15,"47":5,"48":10,"49":4,"50":8,"51":1,"52":1,"04":5,"07":6,"02":4,"05":3,"09":4,"08":33,"06":7,"01":4,"03":9};
export const regionalAcronyms: Record<string, Record<string, string>> = {};
export const previousElection = { year: "15J", label: "junio de 1977" } as const;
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
    id: "hb",
    acronym: "HB",
    name: "Herri Batasuna",
    color: "#4a7c2c",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "pce",
    acronym: "PCE",
    name: "Partido Comunista de España",
    color: "#b91c1c",
    seats2023: 20,
    seatsPrevious: 20,
    aliases: [],
  },
  {
    id: "ee",
    acronym: "EE",
    name: "Euskadiko Ezkerra",
    color: "#3b9c5c",
    seats2023: 1,
    seatsPrevious: 1,
    aliases: [],
  },
  {
    id: "psoe",
    acronym: "PSOE",
    name: "Partido Socialista Obrero Español",
    color: "#e30613",
    seats2023: 118,
    seatsPrevious: 118,
    aliases: [],
  },
  {
    id: "pa",
    acronym: "PA",
    name: "Partido Andalucista",
    color: "#16a34a",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "pnv",
    acronym: "EAJ-PNV",
    name: "Partido Nacionalista Vasco",
    color: "#2e8b57",
    seats2023: 8,
    seatsPrevious: 8,
    aliases: [],
  },
  {
    id: "ciu",
    acronym: "CiU",
    name: "Convergència i Unió",
    color: "#1b4f9c",
    seats2023: 11,
    seatsPrevious: 11,
    aliases: [],
  },
  {
    id: "par",
    acronym: "PAR",
    name: "Partido Aragonés",
    color: "#eab308",
    seats2023: 1,
    seatsPrevious: 1,
    aliases: [],
  },
  {
    id: "ucd",
    acronym: "UCD",
    name: "Unión de Centro Democrático",
    color: "#147d31",
    color2: "#ff6711",
    seats2023: 165,
    seatsPrevious: 165,
    aliases: [],
  },
  {
    id: "upn",
    acronym: "UPN",
    name: "Unión del Pueblo Navarro",
    color: "#1b4a8a",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "x-un",
    acronym: "UN",
    name: "UN",
    color: "#ec008c",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "x-erfn",
    acronym: "ERFN",
    name: "ERFN",
    color: "#8c8c8c",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "x-c-upc",
    acronym: "C-UPC",
    name: "C-UPC",
    color: "#c71585",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "pp",
    acronym: "CD",
    name: "Coalición Democrática",
    color: "#1d84ce",
    seats2023: 16,
    seatsPrevious: 16,
    aliases: [],
  },
];

export const OTHER_PARTY_COLOR = '#8c8c8c';
