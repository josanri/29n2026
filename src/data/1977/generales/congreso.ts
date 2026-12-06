import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "erc", acronym: "ERC", name: "Esquerra Republicana de Catalunya", seatsNow: 1, seats2023: 1, color: "#ffa51f", color2: "#f95735" },
  { id: "pce", acronym: "PCE", name: "Partido Comunista de España", seatsNow: 20, seats2023: 20, color: "#b91c1c" },
  { id: "ee", acronym: "EE", name: "Euskadiko Ezkerra", seatsNow: 1, seats2023: 1, color: "#3b9c5c" },
  { id: "psp", acronym: "PSP", name: "Partido Socialista Popular", seatsNow: 6, seats2023: 6, color: "#dc2626" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 118, seats2023: 118, color: "#e30613" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 8, seats2023: 8, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 11, seats2023: 11, color: "#1b4f9c" },
  { id: "par", acronym: "PAR", name: "Partido Aragonés", seatsNow: 1, seats2023: 1, color: "#eab308" },
  { id: "ucd", acronym: "UCD", name: "Unión de Centro Democrático", seatsNow: 165, seats2023: 165, color: "#147d31", color2: "#ff6711" },
  { id: "x-udc-idcc", acronym: "UDC-IDCC", name: "UDC-IDCC", seatsNow: 2, seats2023: 2, color: "#003194" },
  { id: "x-indep", acronym: "INDEP", name: "INDEP", seatsNow: 1, seats2023: 1, color: "#8c8c8c" },
  { id: "pp", acronym: "AP", name: "Alianza Popular", seatsNow: 16, seats2023: 16, color: "#1d84ce" },
];
