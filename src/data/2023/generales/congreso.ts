/**
 * Groups of the Congress of Deputies in the 23J 2023 general election (XV Legislature).
 */
import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
  { id: 'sumar', acronym: 'SUMAR', name: 'Sumar', seatsNow: 31, seats2023: 31, color: '#e6007e', programId: 'sumar' },
  { id: 'psoe', acronym: 'PSOE', name: 'Partido Socialista Obrero Español', seatsNow: 121, seats2023: 121, color: '#e30613', programId: 'psoe' },
  { id: 'erc', acronym: 'ERC', name: 'Esquerra Republicana de Catalunya', seatsNow: 7, seats2023: 7, color: '#ffa51f', color2: '#f95735', programId: 'erc' },
  { id: 'bildu', acronym: 'EH Bildu', name: 'Euskal Herria Bildu', seatsNow: 6, seats2023: 6, color: '#00c1a2', programId: 'eh-bildu' },
  { id: 'bng', acronym: 'BNG', name: 'Bloque Nacionalista Galego', seatsNow: 1, seats2023: 1, color: '#5bb5e6', programId: 'bng' },
  { id: 'junts', acronym: 'Junts', name: 'Junts per Catalunya', seatsNow: 7, seats2023: 7, color: '#00a99d', programId: 'jxcat' },
  { id: 'pnv', acronym: 'EAJ-PNV', name: 'Partido Nacionalista Vasco', seatsNow: 5, seats2023: 5, color: '#2e8b57', programId: 'eaj-pnv' },
  { id: 'cc', acronym: 'CC', name: 'Coalición Canaria', seatsNow: 1, seats2023: 1, color: '#f4d03f', programId: 'cc' },
  { id: 'upn', acronym: 'UPN', name: 'Unión del Pueblo Navarro', seatsNow: 1, seats2023: 1, color: '#1b4a8a', programId: 'upn' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 137, seats2023: 137, color: '#1d84ce', programId: 'pp' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 33, seats2023: 33, color: '#63be21', programId: 'vox' },
];
