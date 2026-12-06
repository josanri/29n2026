import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "erc", acronym: "ERC", name: "Esquerra Republicana de Catalunya", seatsNow: 8, seats2023: 8, color: "#ffa51f", color2: "#f95735" },
  { id: "iu", acronym: "IU", name: "Izquierda Unida", seatsNow: 5, seats2023: 5, color: "#a91e22" },
  { id: "cha", acronym: "CHA", name: "Chunta Aragonesista", seatsNow: 1, seats2023: 1, color: "#dc2626" },
  { id: "bng", acronym: "BNG", name: "Bloque Nacionalista Galego", seatsNow: 2, seats2023: 2, color: "#5bb5e6" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 164, seats2023: 164, color: "#e30613" },
  { id: "gbai", acronym: "Geroa Bai", name: "Geroa Bai", seatsNow: 1, seats2023: 1, color: "#f97316" },
  { id: "ea", acronym: "EA", name: "Eusko Alkartasuna", seatsNow: 1, seats2023: 1, color: "#0f7a3e" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 7, seats2023: 7, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 10, seats2023: 10, color: "#1b4f9c" },
  { id: "cc", acronym: "CC", name: "Coalición Canaria", seatsNow: 3, seats2023: 3, color: "#f4d03f" },
  { id: "pp", acronym: "PP", name: "Partido Popular", seatsNow: 148, seats2023: 148, color: "#1d84ce" },
];
