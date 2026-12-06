import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "erc", acronym: "ERC", name: "Esquerra Republicana de Catalunya", seatsNow: 1, seats2023: 1, color: "#ffa51f", color2: "#f95735" },
  { id: "iu", acronym: "IU", name: "Izquierda Unida", seatsNow: 9, seats2023: 9, color: "#a91e22" },
  { id: "cha", acronym: "CHA", name: "Chunta Aragonesista", seatsNow: 1, seats2023: 1, color: "#dc2626" },
  { id: "bng", acronym: "BNG", name: "Bloque Nacionalista Galego", seatsNow: 3, seats2023: 3, color: "#5bb5e6" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 125, seats2023: 125, color: "#e30613" },
  { id: "pa", acronym: "PA", name: "Partido Andalucista", seatsNow: 1, seats2023: 1, color: "#16a34a" },
  { id: "ea", acronym: "EA", name: "Eusko Alkartasuna", seatsNow: 1, seats2023: 1, color: "#0f7a3e" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 7, seats2023: 7, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 15, seats2023: 15, color: "#1b4f9c" },
  { id: "cc", acronym: "CC", name: "Coalición Canaria", seatsNow: 4, seats2023: 4, color: "#f4d03f" },
  { id: "pp", acronym: "PP", name: "Partido Popular", seatsNow: 183, seats2023: 183, color: "#1d84ce" },
];
