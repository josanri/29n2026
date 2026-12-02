import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '2015/generales',
  year: 2015,
  kind: 'generales',
  place: 'España',
  shortName: '20D',
  name: 'Elecciones generales',
  date: '2015-12-20',
  longDate: '20 de diciembre de 2015',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
