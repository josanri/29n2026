import type { ElectionInfo } from '@/lib/election-data';

/** The election of this folder. The interface and the texts of the site take its names from here. */
export const election = {
  id: 'repeticiones/2016/generales',
  year: 2016,
  kind: 'generales',
  place: 'España',
  shortName: '26J',
  name: 'Elecciones generales',
  date: '2016-06-26',
  longDate: '26 de junio de 2016',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2016-5186', date: '2016-05-31' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2016-5626', date: '2016-06-08' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

/** «Elecciones generales · 26 de junio de 2016». */
export const electionLabel = `${election.name} · ${election.longDate}`;
