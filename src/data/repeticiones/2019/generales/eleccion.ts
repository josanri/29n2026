import type { ElectionInfo } from '@/lib/election-data';

/** The election of this folder. The interface and the texts of the site take its names from here. */
export const election = {
  id: 'repeticiones/2019/generales',
  year: 2019,
  kind: 'generales',
  place: 'España',
  shortName: '10N',
  name: 'Elecciones generales',
  date: '2019-11-10',
  longDate: '10 de noviembre de 2019',
  sections: ['generales'],
} as const satisfies ElectionInfo;

/** «Elecciones generales · 10 de noviembre de 2019». */
export const electionLabel = `${election.name} · ${election.longDate}`;
