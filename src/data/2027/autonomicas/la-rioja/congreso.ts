import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 33;
export const ABSOLUTE_MAJORITY = 17;

export const congressGroups: CongressGroup[] = [
  { id: 'unidas-podemos', acronym: 'Podemos-IU', name: 'Podemos-Izquierda Unida', seatsNow: 2, seats2023: 2, color: '#6b2e91' },
  { id: 'psoe', acronym: 'PSOE', name: 'PSOE La Rioja', seatsNow: 12, seats2023: 12, color: '#e30613' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 17, seats2023: 17, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 2, seats2023: 2, color: '#63be21' },
];
