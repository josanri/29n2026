import type { ElectionInfo } from '@/lib/election-data';

export const election = {
  id: '1977/generales',
  year: 1977,
  kind: 'generales',
  place: 'España',
  shortName: '15J',
  name: 'Elecciones generales',
  date: '1977-06-15',
  longDate: '15 de junio de 1977',
  candidacies: {
    proclamation: { url: 'https://www.boe.es/boe/dias/1977/05/20/pdfs/A11098-11166.pdf', date: '1977-05-20' },
  },
  sections: ['generales'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
