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
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1986-12408', date: '1986-05-21' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1986-13136', date: '1986-05-27' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
