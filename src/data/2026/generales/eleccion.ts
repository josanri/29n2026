import type { ElectionInfo } from '@/lib/election-data';

/** The election of this folder. The interface and the texts of the site take its names from here. */
export const election = {
  /** Folder of the election, `<year>/<type>` or `<year>/<type>/<place>`. The same value as ELECTION in election.config.mjs. */
  id: '2026/generales',
  year: 2026,
  /** Type of the election: `generales`, `autonomicas` or `municipales`. */
  kind: 'generales',
  /** The community or the town of the election. A general election is for all of Spain. */
  place: 'España',
  /** Short name: the mark of the logo and the favicon. */
  shortName: '29N',
  /** Name of the election, without the date. */
  name: 'Elecciones generales',
  /** Day of the vote, ISO format. */
  date: '2026-11-29',
  /** Day of the vote, as text. */
  longDate: '29 de noviembre de 2026',
  /** Official candidacies proclamation and corrections in the BOE. */
  candidacies: {
    proclamation: { path: '/datos-electorales/candidaturas-proclamadas-2026.pdf', date: '2026-11-03' },
    corrections: [
      { path: '/datos-electorales/candidaturas-proclamadas-2026-correccion.pdf', date: '2026-11-07' },
      { path: '/datos-electorales/candidaturas-proclamadas-2026-correccion-2.pdf', date: '2026-11-21' },
    ],
  },
  /** The sections of the site (`src/secciones/`). */
  sections: ['generales'],
} as const satisfies ElectionInfo;

/** «Elecciones generales · 29 de noviembre de 2026». */
export const electionLabel = `${election.name} · ${election.longDate}`;
