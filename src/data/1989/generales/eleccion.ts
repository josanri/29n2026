import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1989/generales',
  year: 1989,
  kind: 'generales',
  place: 'España',
  shortName: '29O',
  name: 'Elecciones generales',
  date: '1989-10-29',
  longDate: '29 de octubre de 1989',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1989-23194', date: '1989-09-30' },
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
