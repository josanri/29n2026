import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1982/generales',
  year: 1982,
  kind: 'generales',
  place: 'España',
  shortName: '28O',
  name: 'Elecciones generales',
  date: '1982-10-28',
  longDate: '28 de octubre de 1982',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1982-25721', date: '1982-10-02' },
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
