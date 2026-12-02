import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '2000/generales',
  year: 2000,
  kind: 'generales',
  place: 'España',
  shortName: '12M',
  name: 'Elecciones generales',
  date: '2000-03-12',
  longDate: '12 de marzo de 2000',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
