import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "hb", acronym: "HB", name: "Herri Batasuna", seatsNow: 2, seats2023: 2, color: "#4a7c2c" },
  { id: "erc", acronym: "ERC", name: "Esquerra Republicana de Catalunya", seatsNow: 1, seats2023: 1, color: "#ffa51f", color2: "#f95735" },
  { id: "pce", acronym: "PCE", name: "Partido Comunista de España", seatsNow: 4, seats2023: 4, color: "#b91c1c" },
  { id: "ee", acronym: "EE", name: "Euskadiko Ezkerra", seatsNow: 1, seats2023: 1, color: "#3b9c5c" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 202, seats2023: 202, color: "#e30613" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 8, seats2023: 8, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 12, seats2023: 12, color: "#1b4f9c" },
  { id: "cds", acronym: "CDS", name: "Centro Democrático y Social", seatsNow: 2, seats2023: 2, color: "#2ea44f" },
  { id: "ucd", acronym: "UCD", name: "Unión de Centro Democrático", seatsNow: 11, seats2023: 11, color: "#147d31", color2: "#ff6711" },
  { id: "pp", acronym: "AP-PDP", name: "Coalición Popular", seatsNow: 107, seats2023: 107, color: "#1d84ce" },
];
