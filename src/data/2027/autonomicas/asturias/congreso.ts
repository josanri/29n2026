import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 45;
export const ABSOLUTE_MAJORITY = 23;

export const congressGroups: CongressGroup[] = [
  { id: 'podemos', acronym: 'Podemos', name: 'Podemos Asturies', seatsNow: 1, seats2023: 1, color: '#6b2e91' },
  { id: 'cxast', acronym: 'Convocatoria', name: 'Convocatoria por Asturias (IU-Más País)', seatsNow: 3, seats2023: 3, color: '#d82230' },
  { id: 'psoe', acronym: 'PSOE', name: 'FSA-PSOE', seatsNow: 19, seats2023: 19, color: '#e30613' },
  { id: 'foro', acronym: 'FORO', name: 'Foro Asturias', seatsNow: 1, seats2023: 1, color: '#153152' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 17, seats2023: 17, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 4, seats2023: 4, color: '#63be21' },
];
