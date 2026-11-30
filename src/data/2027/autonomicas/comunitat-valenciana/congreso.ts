import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 99;
export const ABSOLUTE_MAJORITY = 50;

export const congressGroups: CongressGroup[] = [
  { id: 'compromis', acronym: 'Compromís', name: 'Compromís', seatsNow: 15, seats2023: 15, color: '#e85d04' },
  { id: 'pspv', acronym: 'PSPV-PSOE', name: 'PSPV-PSOE', seatsNow: 31, seats2023: 31, color: '#e30613' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular de la Comunitat Valenciana', seatsNow: 40, seats2023: 40, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 13, seats2023: 13, color: '#63be21' },
];
