import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1979/generales',
  year: 1979,
  kind: 'generales',
  place: 'España',
  shortName: '1M',
  name: 'Elecciones generales',
  date: '1979-03-01',
  longDate: '1 de marzo de 1979',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
