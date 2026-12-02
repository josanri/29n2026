import type { ElectionInfo } from '@/lib/election-data';

/** The election of this folder. The interface and the texts of the site take its names from here. */
export const election = {
  id: '2019/generales',
  year: 2019,
  kind: 'generales',
  place: 'España',
  shortName: '28A',
  name: 'Elecciones generales',
  date: '2019-04-28',
  longDate: '28 de abril de 2019',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-4902', date: '2019-04-02' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-4948', date: '2019-04-03' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-5083', date: '2019-04-05' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-5322', date: '2019-04-09' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

/** «Elecciones generales · 28 de abril de 2019». */
export const electionLabel = `${election.name} · ${election.longDate}`;
