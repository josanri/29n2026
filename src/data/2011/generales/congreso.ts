import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "bildu", acronym: "Amaiur", name: "Amaiur", seatsNow: 7, seats2023: 7, color: "#00c1a2" },
  { id: "iu", acronym: "IU", name: "Izquierda Unida", seatsNow: 11, seats2023: 11, color: "#a91e22" },
  { id: "compromis", acronym: "Compromís", name: "Compromís", seatsNow: 1, seats2023: 1, color: "#f0861e" },
  { id: "bng", acronym: "BNG", name: "Bloque Nacionalista Galego", seatsNow: 2, seats2023: 2, color: "#5bb5e6" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 110, seats2023: 110, color: "#e30613" },
  { id: "gbai", acronym: "Geroa Bai", name: "Geroa Bai", seatsNow: 1, seats2023: 1, color: "#f97316" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 5, seats2023: 5, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 16, seats2023: 16, color: "#1b4f9c" },
  { id: "upyd", acronym: "UPyD", name: "Unión, Progreso y Democracia", seatsNow: 5, seats2023: 5, color: "#e91e8c" },
  { id: "fac", acronym: "FAC", name: "Foro Asturias", seatsNow: 1, seats2023: 1, color: "#1e40af" },
  { id: "x-esquerra", acronym: "ESQUERRA", name: "ESQUERRA", seatsNow: 3, seats2023: 3, color: "#ffa51f" },
  { id: "x-cc-nc-pnc", acronym: "CC-NC-PNC", name: "CC-NC-PNC", seatsNow: 2, seats2023: 2, color: "#f4d03f" },
  { id: "pp", acronym: "PP", name: "Partido Popular", seatsNow: 186, seats2023: 186, color: "#1d84ce" },
];
