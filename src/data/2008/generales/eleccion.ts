import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '2008/generales',
  year: 2008,
  kind: 'generales',
  place: 'España',
  shortName: '9M',
  name: 'Elecciones generales',
  date: '2008-03-09',
  longDate: '9 de marzo de 2008',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
