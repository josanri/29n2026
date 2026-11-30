import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 59;
export const ABSOLUTE_MAJORITY = 30;

export const congressGroups: CongressGroup[] = [
  { id: 'unides-podem', acronym: 'Unides Podem', name: 'EUIB-Unides Podem', seatsNow: 1, seats2023: 1, color: '#6b2e91' },
  { id: 'mes-mallorca', acronym: 'MÉS', name: 'Més per Mallorca', seatsNow: 4, seats2023: 4, color: '#78be20' },
  { id: 'mes-menorca', acronym: 'MxMe', name: 'Més per Menorca', seatsNow: 2, seats2023: 2, color: '#99cc33' },
  { id: 'psib', acronym: 'PSIB-PSOE', name: 'PSIB-PSOE', seatsNow: 18, seats2023: 18, color: '#e30613' },
  { id: 'sa-unio', acronym: 'Sa Unió', name: 'Sa Unió de Formentera', seatsNow: 1, seats2023: 1, color: '#0072bc' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 25, seats2023: 25, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 8, seats2023: 8, color: '#63be21' },
];
