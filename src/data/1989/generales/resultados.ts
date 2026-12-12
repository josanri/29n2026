import previous from './resultados-previos.json' with { type: 'json' };
import { OFFICIAL_RESULTS_SITE } from './calendario.ts';
import type { ResultsStatus, ResultsParty, SenateConstituency } from '@/lib/election-data';

export const resultsConfig = {
  status: 'definitivo' as ResultsStatus,
  opensAt: '1989-10-29T20:00:00+02:00',
  feedUrl: '/resultados/datos/espana.json',
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
  /** El mapa por sección censal y mesa (`npm run mapas:mesas:publicar`). */
  mesaMap: { congreso: '02198910', senado: '03198910' },
} as const;

export const constituencySeats: Record<string, number> = {"10":5,"11":9,"12":5,"13":5,"14":7,"15":9,"16":3,"17":5,"18":7,"19":3,"20":7,"21":5,"22":3,"23":6,"24":5,"25":4,"26":4,"27":5,"28":33,"29":10,"30":9,"31":5,"32":5,"33":9,"34":3,"35":7,"36":8,"37":4,"38":7,"39":5,"40":3,"41":12,"42":3,"43":5,"44":3,"45":5,"46":16,"47":5,"48":10,"49":3,"50":7,"51":1,"52":1,"04":5,"07":6,"02":4,"05":3,"09":4,"08":32,"06":6,"01":4,"03":10};
export const regionalAcronyms: Record<string, Record<string, string>> = {};
export const previousElection = { year: "22J", label: "junio de 1986" } as const;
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
    seats2023: 5,
    seatsPrevious: 5,
    aliases: [],
  },
  {
    id: "iu",
    acronym: "IU",
    name: "Izquierda Unida",
    color: "#a91e22",
    seats2023: 7,
    seatsPrevious: 7,
    aliases: [],
  },
  {
    id: "ee",
    acronym: "EE",
    name: "Euskadiko Ezkerra",
    color: "#3b9c5c",
    seats2023: 2,
    seatsPrevious: 2,
    aliases: [],
  },
  {
    id: "psoe",
    acronym: "PSOE",
    name: "Partido Socialista Obrero Español",
    color: "#e30613",
    seats2023: 184,
    seatsPrevious: 184,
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
    id: "ea",
    acronym: "EA",
    name: "Eusko Alkartasuna",
    color: "#0f7a3e",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "pnv",
    acronym: "EAJ-PNV",
    name: "Partido Nacionalista Vasco",
    color: "#2e8b57",
    seats2023: 6,
    seatsPrevious: 6,
    aliases: [],
  },
  {
    id: "ciu",
    acronym: "CiU",
    name: "Convergència i Unió",
    color: "#1b4f9c",
    seats2023: 18,
    seatsPrevious: 18,
    aliases: [],
  },
  {
    id: "cc",
    acronym: "CC",
    name: "Coalición Canaria",
    color: "#f4d03f",
    seats2023: 1,
    seatsPrevious: 1,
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
    id: "uv",
    acronym: "UV",
    name: "Unió Valenciana",
    color: "#2563eb",
    seats2023: 1,
    seatsPrevious: 1,
    aliases: [],
  },
  {
    id: "cds",
    acronym: "CDS",
    name: "Centro Democrático y Social",
    color: "#2ea44f",
    seats2023: 19,
    seatsPrevious: 19,
    aliases: [],
  },
  {
    id: "pp",
    acronym: "PP",
    name: "Partido Popular",
    color: "#1d84ce",
    seats2023: 105,
    seatsPrevious: 105,
    aliases: [],
  },
];

export const OTHER_PARTY_COLOR = '#8c8c8c';
