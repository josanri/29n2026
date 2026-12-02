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
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-14801', date: '2019-10-15' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-14857', date: '2019-10-16' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-15006', date: '2019-10-18' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-15224', date: '2019-10-23' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

/** «Elecciones generales · 10 de noviembre de 2019». */
export const electionLabel = `${election.name} · ${election.longDate}`;
