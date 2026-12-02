import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1996/generales',
  year: 1996,
  kind: 'generales',
  place: 'España',
  shortName: '3M',
  name: 'Elecciones generales',
  date: '1996-03-03',
  longDate: '3 de marzo de 1996',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
