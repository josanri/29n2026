import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1986/generales',
  year: 1986,
  kind: 'generales',
  place: 'España',
  shortName: '22J',
  name: 'Elecciones generales',
  date: '1986-06-22',
  longDate: '22 de junio de 1986',
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
