import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 25;
export const ABSOLUTE_MAJORITY = 13;

export const congressGroups: CongressGroup[] = [
  { id: 'ceuta-ya', acronym: 'Ceuta Ya!', name: 'Ceuta Ya!', seatsNow: 2, seats2023: 2, color: '#008c45' },
  { id: 'mdyc', acronym: 'MDyC', name: 'Movimiento por la Dignidad y la Ciudadanía', seatsNow: 3, seats2023: 3, color: '#1c9e75' },
  { id: 'psoe', acronym: 'PSOE', name: 'PSOE Ceuta', seatsNow: 6, seats2023: 6, color: '#e30613' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 9, seats2023: 9, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 5, seats2023: 5, color: '#63be21' },
];
