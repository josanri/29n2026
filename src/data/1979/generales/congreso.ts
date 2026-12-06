import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "hb", acronym: "HB", name: "Herri Batasuna", seatsNow: 3, seats2023: 3, color: "#4a7c2c" },
  { id: "pce", acronym: "PCE", name: "Partido Comunista de España", seatsNow: 23, seats2023: 23, color: "#b91c1c" },
  { id: "ee", acronym: "EE", name: "Euskadiko Ezkerra", seatsNow: 1, seats2023: 1, color: "#3b9c5c" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 121, seats2023: 121, color: "#e30613" },
  { id: "pa", acronym: "PA", name: "Partido Andalucista", seatsNow: 5, seats2023: 5, color: "#16a34a" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 7, seats2023: 7, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 8, seats2023: 8, color: "#1b4f9c" },
  { id: "par", acronym: "PAR", name: "Partido Aragonés", seatsNow: 1, seats2023: 1, color: "#eab308" },
  { id: "ucd", acronym: "UCD", name: "Unión de Centro Democrático", seatsNow: 168, seats2023: 168, color: "#147d31", color2: "#ff6711" },
  { id: "upn", acronym: "UPN", name: "Unión del Pueblo Navarro", seatsNow: 1, seats2023: 1, color: "#1b4a8a" },
  { id: "x-un", acronym: "UN", name: "UN", seatsNow: 1, seats2023: 1, color: "#ec008c" },
  { id: "x-erfn", acronym: "ERFN", name: "ERFN", seatsNow: 1, seats2023: 1, color: "#8c8c8c" },
  { id: "x-c-upc", acronym: "C-UPC", name: "C-UPC", seatsNow: 1, seats2023: 1, color: "#c71585" },
  { id: "pp", acronym: "CD", name: "Coalición Democrática", seatsNow: 9, seats2023: 9, color: "#1d84ce" },
];
