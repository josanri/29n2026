import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "hb", acronym: "HB", name: "Herri Batasuna", seatsNow: 4, seats2023: 4, color: "#4a7c2c" },
  { id: "iu", acronym: "IU", name: "Izquierda Unida", seatsNow: 17, seats2023: 17, color: "#a91e22" },
  { id: "ee", acronym: "EE", name: "Euskadiko Ezkerra", seatsNow: 2, seats2023: 2, color: "#3b9c5c" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 175, seats2023: 175, color: "#e30613" },
  { id: "pa", acronym: "PA", name: "Partido Andalucista", seatsNow: 2, seats2023: 2, color: "#16a34a" },
  { id: "ea", acronym: "EA", name: "Eusko Alkartasuna", seatsNow: 2, seats2023: 2, color: "#0f7a3e" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 5, seats2023: 5, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 18, seats2023: 18, color: "#1b4f9c" },
  { id: "cc", acronym: "CC", name: "Coalición Canaria", seatsNow: 1, seats2023: 1, color: "#f4d03f" },
  { id: "par", acronym: "PAR", name: "Partido Aragonés", seatsNow: 1, seats2023: 1, color: "#eab308" },
  { id: "uv", acronym: "UV", name: "Unió Valenciana", seatsNow: 2, seats2023: 2, color: "#2563eb" },
  { id: "cds", acronym: "CDS", name: "Centro Democrático y Social", seatsNow: 14, seats2023: 14, color: "#2ea44f" },
  { id: "pp", acronym: "PP", name: "Partido Popular", seatsNow: 107, seats2023: 107, color: "#1d84ce" },
];
