import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '2027/autonomicas/comunitat-valenciana',
  year: 2027,
  kind: 'autonomicas',
  place: 'Comunitat Valenciana',
  shortName: '23M',
  name: 'Elecciones a las Corts Valencianes',
  date: '2027-05-23',
  longDate: '23 de mayo de 2027',
  sections: ['inicio', 'partidos'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
