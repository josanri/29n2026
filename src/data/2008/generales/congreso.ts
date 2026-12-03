import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "iu", acronym: "IU", name: "Izquierda Unida", seatsNow: 2, seats2023: 2, color: "#a91e22" },
  { id: "bng", acronym: "BNG", name: "Bloque Nacionalista Galego", seatsNow: 2, seats2023: 2, color: "#5bb5e6" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 169, seats2023: 169, color: "#e30613" },
  { id: "gbai", acronym: "Geroa Bai", name: "Geroa Bai", seatsNow: 1, seats2023: 1, color: "#f97316" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 6, seats2023: 6, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 10, seats2023: 10, color: "#1b4f9c" },
  { id: "cc", acronym: "CC", name: "Coalición Canaria", seatsNow: 2, seats2023: 2, color: "#f4d03f" },
  { id: "upyd", acronym: "UPyD", name: "Unión, Progreso y Democracia", seatsNow: 1, seats2023: 1, color: "#e91e8c" },
  { id: "x-esquerra", acronym: "ESQUERRA", name: "ESQUERRA", seatsNow: 3, seats2023: 3, color: "#ffa51f" },
  { id: "pp", acronym: "PP", name: "Partido Popular", seatsNow: 154, seats2023: 154, color: "#1d84ce" },
];
