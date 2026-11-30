import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 50;
export const ABSOLUTE_MAJORITY = 26;

export const congressGroups: CongressGroup[] = [
  { id: 'eh-bildu', acronym: 'EH Bildu', name: 'EH Bildu', seatsNow: 9, seats2023: 9, color: '#b5cf18' },
  { id: 'contigo', acronym: 'Contigo-Zurekin', name: 'Contigo Navarra-Zurekin Nafarroa', seatsNow: 3, seats2023: 3, color: '#7d2e83' },
  { id: 'psn', acronym: 'PSN-PSOE', name: 'PSN-PSOE', seatsNow: 11, seats2023: 11, color: '#e30613' },
  { id: 'geroa-bai', acronym: 'Geroa Bai', name: 'Geroa Bai', seatsNow: 7, seats2023: 7, color: '#f26522' },
  { id: 'upn', acronym: 'UPN', name: 'Unión del Pueblo Navarro', seatsNow: 15, seats2023: 15, color: '#0055a5' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular de Navarra', seatsNow: 3, seats2023: 3, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 2, seats2023: 2, color: '#63be21' },
];
