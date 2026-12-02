import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '2015/generales',
  year: 2015,
  kind: 'generales',
  place: 'España',
  shortName: '20D',
  name: 'Elecciones generales',
  date: '2015-12-20',
  longDate: '20 de diciembre de 2015',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2015-12734', date: '2015-11-24' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2015-13053', date: '2015-12-01' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2015-13247', date: '2015-12-05' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2015-13868', date: '2015-12-18' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
