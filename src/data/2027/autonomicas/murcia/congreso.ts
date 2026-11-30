import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 45;
export const ABSOLUTE_MAJORITY = 23;

export const congressGroups: CongressGroup[] = [
  { id: 'podemos-iu', acronym: 'Podemos-IU', name: 'Podemos-IU-Verdes', seatsNow: 2, seats2023: 2, color: '#6b2e91' },
  { id: 'psoe', acronym: 'PSOE', name: 'PSRM-PSOE', seatsNow: 13, seats2023: 13, color: '#e30613' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 21, seats2023: 21, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 9, seats2023: 9, color: '#63be21' },
];
