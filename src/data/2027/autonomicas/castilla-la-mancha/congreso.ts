import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 33;
export const ABSOLUTE_MAJORITY = 17;

export const congressGroups: CongressGroup[] = [
  { id: 'psoe', acronym: 'PSOE', name: 'PSCM-PSOE', seatsNow: 17, seats2023: 17, color: '#e30613' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 12, seats2023: 12, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 4, seats2023: 4, color: '#63be21' },
];
