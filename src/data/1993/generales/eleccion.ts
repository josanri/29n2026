import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1993/generales',
  year: 1993,
  kind: 'generales',
  place: 'España',
  shortName: '6J',
  name: 'Elecciones generales',
  date: '1993-06-06',
  longDate: '6 de junio de 1993',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
