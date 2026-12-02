import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: "hb", acronym: "HB", name: "Herri Batasuna", seatsNow: 5, seats2023: 5, color: "#4a7c2c" },
  { id: "iu", acronym: "IU", name: "Izquierda Unida", seatsNow: 7, seats2023: 7, color: "#a91e22" },
  { id: "ee", acronym: "EE", name: "Euskadiko Ezkerra", seatsNow: 2, seats2023: 2, color: "#3b9c5c" },
  { id: "psoe", acronym: "PSOE", name: "Partido Socialista Obrero Español", seatsNow: 184, seats2023: 184, color: "#e30613" },
  { id: "pnv", acronym: "EAJ-PNV", name: "Partido Nacionalista Vasco", seatsNow: 6, seats2023: 6, color: "#2e8b57" },
  { id: "ciu", acronym: "CiU", name: "Convergència i Unió", seatsNow: 18, seats2023: 18, color: "#1b4f9c" },
  { id: "cc", acronym: "CC", name: "Coalición Canaria", seatsNow: 1, seats2023: 1, color: "#f4d03f" },
  { id: "par", acronym: "PAR", name: "Partido Aragonés", seatsNow: 1, seats2023: 1, color: "#eab308" },
  { id: "uv", acronym: "UV", name: "Unió Valenciana", seatsNow: 1, seats2023: 1, color: "#2563eb" },
  { id: "cds", acronym: "CDS", name: "Centro Democrático y Social", seatsNow: 19, seats2023: 19, color: "#2ea44f" },
  { id: "x-cg", acronym: "CG", name: "CG", seatsNow: 1, seats2023: 1, color: "#8c8c8c" },
  { id: "pp", acronym: "CP", name: "Coalición Popular", seatsNow: 105, seats2023: 105, color: "#1d84ce" },
];
