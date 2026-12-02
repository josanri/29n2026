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
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2011-16745', date: '2011-10-25' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2011-16922', date: '2011-10-27' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2011-17267', date: '2011-10-29' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
