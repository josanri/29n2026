import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '2008/generales',
  year: 2008,
  kind: 'generales',
  place: 'España',
  shortName: '9M',
  name: 'Elecciones generales',
  date: '2008-03-09',
  longDate: '9 de marzo de 2008',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2008-2481', date: '2008-02-12' },
    corrections: [
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2008-2932', date: '2008-02-16' },
      { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2008-3507', date: '2008-02-23' },
    ],
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
