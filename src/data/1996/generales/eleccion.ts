import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1996/generales',
  year: 1996,
  kind: 'generales',
  place: 'España',
  shortName: '3M',
  name: 'Elecciones generales',
  date: '1996-03-03',
  longDate: '3 de marzo de 1996',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1996-2526', date: '1996-02-06' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1996-2988', date: '1996-02-10' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1996-3619', date: '1996-02-17' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
