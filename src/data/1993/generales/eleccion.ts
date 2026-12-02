import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1993/generales',
  year: 1993,
  kind: 'generales',
  place: 'España',
  shortName: '6J',
  name: 'Elecciones generales',
  date: '1993-06-06',
  longDate: '6 de junio de 1993',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1993-12230', date: '1993-05-11' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1993-12794', date: '1993-05-15' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
