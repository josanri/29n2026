import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '2004/generales',
  year: 2004,
  kind: 'generales',
  place: 'España',
  shortName: '14M',
  name: 'Elecciones generales',
  date: '2004-03-14',
  longDate: '14 de marzo de 2004',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
