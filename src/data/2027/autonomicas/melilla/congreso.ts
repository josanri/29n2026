import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 25;
export const ABSOLUTE_MAJORITY = 13;

export const congressGroups: CongressGroup[] = [
  { id: 'cpm', acronym: 'CpM', name: 'Coalición por Melilla', seatsNow: 5, seats2023: 5, color: '#00923f' },
  { id: 'psoe', acronym: 'PSOE', name: 'PSOE Melilla', seatsNow: 3, seats2023: 3, color: '#e30613' },
  { id: 'somos-melilla', acronym: 'Somos Melilla', name: 'Somos Melilla', seatsNow: 1, seats2023: 1, color: '#0077b6' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 14, seats2023: 14, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 2, seats2023: 2, color: '#63be21' },
];
