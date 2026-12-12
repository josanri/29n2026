import previous from './resultados-previos.json' with { type: 'json' };
import { OFFICIAL_RESULTS_SITE } from './calendario.ts';
import type { ResultsStatus, ResultsParty, SenateConstituency } from '@/lib/election-data';

export const resultsConfig = {
  status: 'definitivo' as ResultsStatus,
  opensAt: '2011-11-20T20:00:00+02:00',
  feedUrl: '/resultados/datos/espana.json',
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
  /** El mapa por sección censal y mesa (`npm run mapas:mesas:publicar`). */
  mesaMap: { congreso: '02201111', senado: '03201111' },
} as const;

export const constituencySeats: Record<string, number> = {"10":4,"11":8,"12":5,"13":5,"14":6,"15":8,"16":3,"17":6,"18":7,"19":3,"20":6,"21":5,"22":3,"23":6,"24":5,"25":4,"26":4,"27":4,"28":36,"29":10,"30":10,"31":5,"32":4,"33":8,"34":3,"35":8,"36":7,"37":4,"38":7,"39":5,"40":3,"41":12,"42":2,"43":6,"44":3,"45":6,"46":16,"47":5,"48":8,"49":3,"50":7,"51":1,"52":1,"04":6,"07":8,"02":4,"05":3,"09":4,"08":31,"06":6,"01":4,"03":12};
export const regionalAcronyms: Record<string, Record<string, string>> = {};
export const previousElection = { year: "9M", label: "marzo de 2008" } as const;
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
    acronym: "Amaiur",
    name: "Amaiur",
    color: "#00c1a2",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "iu",
    acronym: "IU",
    name: "Izquierda Unida",
    color: "#a91e22",
    seats2023: 2,
    seatsPrevious: 2,
    aliases: [],
  },
  {
    id: "compromis",
    acronym: "Compromís",
    name: "Compromís",
    color: "#f0861e",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "bng",
    acronym: "BNG",
    name: "Bloque Nacionalista Galego",
    color: "#5bb5e6",
    seats2023: 2,
    seatsPrevious: 2,
    aliases: [],
  },
  {
    id: "psoe",
    acronym: "PSOE",
    name: "Partido Socialista Obrero Español",
    color: "#e30613",
    seats2023: 169,
    seatsPrevious: 169,
    aliases: [],
  },
  {
    id: "gbai",
    acronym: "Geroa Bai",
    name: "Geroa Bai",
    color: "#f97316",
    seats2023: 1,
    seatsPrevious: 1,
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
    seats2023: 10,
    seatsPrevious: 10,
    aliases: [],
  },
  {
    id: "upyd",
    acronym: "UPyD",
    name: "Unión, Progreso y Democracia",
    color: "#e91e8c",
    seats2023: 1,
    seatsPrevious: 1,
    aliases: [],
    programId: "upyd",
  },
  {
    id: "fac",
    acronym: "FAC",
    name: "Foro Asturias",
    color: "#1e40af",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "x-esquerra",
    acronym: "ESQUERRA",
    name: "ESQUERRA",
    color: "#ffa51f",
    seats2023: 3,
    seatsPrevious: 3,
    aliases: [],
  },
  {
    id: "x-cc-nc-pnc",
    acronym: "CC-NC-PNC",
    name: "CC-NC-PNC",
    color: "#f4d03f",
    seats2023: 0,
    seatsPrevious: 0,
    aliases: [],
  },
  {
    id: "pp",
    acronym: "PP",
    name: "Partido Popular",
    color: "#1d84ce",
    seats2023: 154,
    seatsPrevious: 154,
    aliases: [],
  },
];

export const OTHER_PARTY_COLOR = '#8c8c8c';
