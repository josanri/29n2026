import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "hb", acronym: "HB", name: "Herri Batasuna", seatsNow: 2, seats2023: 2, color: "#4a7c2c" },
  { id: "erc", acronym: "ERC", name: "Esquerra Republicana de Catalunya", seatsNow: 1, seats2023: 1, color: "#ffa51f", color2: "#f95735" },
  { id: "iu", acronym: "IU", name: "Izquierda Unida", seatsNow: 21, seats2023: 21, color: "#a91e22" },
  { id: "bng", acronym: "BNG", name: "Bloque Nacionalista Galego", seatsNow: 2, seats2023: 2, color: "#5bb5e6" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 141, seats2023: 141, color: "#e30613" },
  { id: "ea", acronym: "EA", name: "Eusko Alkartasuna", seatsNow: 1, seats2023: 1, color: "#0f7a3e" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 5, seats2023: 5, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 16, seats2023: 16, color: "#1b4f9c" },
  { id: "cc", acronym: "CC", name: "Coalición Canaria", seatsNow: 4, seats2023: 4, color: "#f4d03f" },
  { id: "uv", acronym: "UV", name: "Unió Valenciana", seatsNow: 1, seats2023: 1, color: "#2563eb" },
  { id: "pp", acronym: "PP", name: "Partido Popular", seatsNow: 156, seats2023: 156, color: "#1d84ce" },
];
