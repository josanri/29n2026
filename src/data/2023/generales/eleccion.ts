import type { ElectionInfo } from '@/lib/election-data';

/** The election of this folder. The interface and the texts of the site take its names from here. */
export const election = {
  id: '2023/generales',
  year: 2023,
  kind: 'generales',
  place: 'España',
  shortName: '23J',
  name: 'Elecciones generales',
  date: '2023-07-23',
  longDate: '23 de julio de 2023',
  candidacies: {
    proclamation: { path: '/datos-electorales/candidaturas-proclamadas-2023.pdf', date: '2023-06-27' },
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

/** «Elecciones generales · 23 de julio de 2023». */
export const electionLabel = `${election.name} · ${election.longDate}`;
