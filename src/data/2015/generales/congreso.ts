import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "bildu", acronym: "EH Bildu", name: "Euskal Herria Bildu", seatsNow: 2, seats2023: 2, color: "#00c1a2" },
  { id: "erc", acronym: "ERC", name: "Esquerra Republicana de Catalunya", seatsNow: 9, seats2023: 9, color: "#ffa51f", color2: "#f95735" },
  { id: "iu", acronym: "IU", name: "Izquierda Unida", seatsNow: 2, seats2023: 2, color: "#a91e22" },
  { id: "unidas-podemos", acronym: "Podemos", name: "Podemos", seatsNow: 69, seats2023: 69, color: "#7a2c85" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 90, seats2023: 90, color: "#e30613" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 6, seats2023: 6, color: "#2e8b57" },
  { id: "cdc", acronym: "DL", name: "Democràcia i Llibertat", seatsNow: 8, seats2023: 8, color: "#0a4a9e" },
  { id: "cc", acronym: "CC", name: "Coalición Canaria", seatsNow: 1, seats2023: 1, color: "#f4d03f" },
  { id: "cs", acronym: "Cs", name: "Ciudadanos", seatsNow: 40, seats2023: 40, color: "#f48f1d" },
  { id: "pp", acronym: "PP", name: "Partido Popular", seatsNow: 123, seats2023: 123, color: "#1d84ce" },
];
