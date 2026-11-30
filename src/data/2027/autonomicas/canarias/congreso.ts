import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 70;
export const ABSOLUTE_MAJORITY = 36;

export const congressGroups: CongressGroup[] = [
  { id: 'nc-bc', acronym: 'NC-BC', name: 'Nueva Canarias-Bloque Canarista', seatsNow: 5, seats2023: 5, color: '#64a70b' },
  { id: 'psoe', acronym: 'PSOE', name: 'PSOE Canarias', seatsNow: 23, seats2023: 23, color: '#e30613' },
  { id: 'asg', acronym: 'ASG', name: 'Agrupación Socialista Gomera', seatsNow: 3, seats2023: 3, color: '#b5121b' },
  { id: 'cca', acronym: 'CCa', name: 'Coalición Canaria', seatsNow: 19, seats2023: 19, color: '#ffd100' },
  { id: 'ahi', acronym: 'AHI', name: 'Agrupación Herreña Independiente', seatsNow: 1, seats2023: 1, color: '#008c45' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 15, seats2023: 15, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 4, seats2023: 4, color: '#63be21' },
];
