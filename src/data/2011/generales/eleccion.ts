import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '2011/generales',
  year: 2011,
  kind: 'generales',
  place: 'España',
  shortName: '20N',
  name: 'Elecciones generales',
  date: '2011-11-20',
  longDate: '20 de noviembre de 2011',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
