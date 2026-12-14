import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 35;
export const ABSOLUTE_MAJORITY = 18;

export const congressGroups: CongressGroup[] = [
  { id: 'psoe', acronym: 'PSOE', name: 'PSC-PSOE', seatsNow: 8, seats2023: 8, color: '#e30613' },
  { id: 'prc', acronym: 'PRC', name: 'Partido Regionalista de Cantabria', seatsNow: 8, seats2023: 8, color: '#b7db57', color2: '#2e3c35' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 15, seats2023: 15, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 4, seats2023: 4, color: '#63be21' },
];
