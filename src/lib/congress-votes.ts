/**
 * Votes of the plenary of the Congress of Deputies, party by party, in each legislature with open data (X to XV).
 *
 * The open data of the Congress (congreso.es/es/opendata/votaciones) gives, for each vote, the vote and the seat of
 * each deputy and the parliamentary group of the deputy at that moment. Electosfera counts the votes by party
 * («bloque»): the group, except in a group with more than one party (the Grupo Mixto…), where each deputy goes with
 * the party of the list that elected them. The parties and the groups of each legislature are in
 * `src/lib/congress-legislatures.ts`.
 *
 * This file has no `@/` import: `scripts/congreso/votaciones.ts` (Node) uses it too.
 */
import type { LegislatureConfig } from './congress-legislatures.ts';

/** One party of the Congress in one legislature. The order goes from the left to the right of the hemicycle. */
export interface CongressBloc {
  id: string;
  acronym: string;
  /** The id of the page of the party in `/partidos/<id>/`. */
  partyId?: string;
  /** The id of its program in the election that made this Congress. */
  program?: string;
  /** When it ran in that election inside the list of another party: the acronym of that list. */
  inList?: string;
}

/** The party of one deputy in one vote: from the group, or, in a split group and without a group, from the list. */
export function blocOfVote(config: LegislatureConfig, group: string, deputy: string, list: string | undefined): string {
  const fromGroup = config.groups[group];
  if (fromGroup) return fromGroup;
  const fromDeputy = config.deputies?.[deputy];
  if (fromDeputy) return fromDeputy;
  if (!list) return 'otros';
  const rules = group === '' ? [...(config.noGroupLists ?? []), ...config.lists] : config.lists;
  const found = rules.find(([pattern]) => pattern.test(list))?.[1];
  // A common rule can name a party that had no deputy in this legislature.
  const fromList = found && config.blocs.some((bloc) => bloc.id === found) ? found : 'otros';
  // In the Grupo Mixto, a deputy of a party with its own group left that party (Gómez de la Serna in 2016, Ábalos in 2024).
  if (group !== '' && Object.values(config.groups).includes(fromList)) return 'otros';
  return fromList;
}

/** The votes of a party in one vote: yes, no, abstention, did not vote. */
export type VoteCounts = [yes: number, no: number, abstention: number, absent: number];

export type Position = 'si' | 'no' | 'abstencion' | 'ausente';

export const POSITION_LABEL: Record<Position, string> = {
  si: 'Sí',
  no: 'No',
  abstencion: 'Abstención',
  ausente: 'No votó',
};

/**
 * The position of a party in one vote: the option that most of its deputies who voted took. «ausente» when no deputy
 * voted. `divided` when the second option has at least two deputies and a tenth of the votes of the party, or ties
 * with the first: one vote against the party is often a mistake of one deputy, not a split.
 */
export function blocPosition(counts: VoteCounts): { position: Position; divided: boolean } {
  const options: [Position, number][] = [
    ['si', counts[0]],
    ['no', counts[1]],
    ['abstencion', counts[2]],
  ];
  const voted = counts[0] + counts[1] + counts[2];
  if (voted === 0) return { position: 'ausente', divided: false };
  const sorted = [...options].sort((a, b) => b[1] - a[1]);
  const [first, second] = sorted;
  const divided = second[1] === first[1] || (second[1] >= 2 && second[1] >= voted / 10);
  return { position: first[0], divided };
}

/** One vote in the data of the site (`src/data/congreso/<legislatura>/votaciones.json`). */
export interface CongressVote {
  /** `2024-01-10-s13-v7`: the date, the session and the number of the vote. */
  id: string;
  /** ISO date. */
  fecha: string;
  sesion: number;
  numero: number;
  /** The kind of item: «Proposiciones no de Ley.», «Convalidación o derogación de Reales Decretos-leyes.»… */
  titulo: string;
  /** What the Congress voted. */
  texto: string;
  /** For a vote of one part: «Votación separada por puntos», «Votación de conjunto.»… */
  subtitulo: string;
  /** The part: «Punto 1.», «Enmiendas del Grupo…». */
  punto: string;
  /** Yes, no, abstention, did not vote, for all the Congress. */
  totales: VoteCounts;
  /** The votes of each party, in the order of `bloques` of the file; `null` when the party had no deputy. */
  b: (VoteCounts | null)[];
}

export interface CongressVotesFile {
  /** The id of the legislature: `xv`. */
  legislatura: string;
  fuente: string;
  descargado: string;
  /** ISO dates with votes that the Congress publishes only as an image (roll-call votes, such as an investiture). */
  soloImagen?: string[];
  /** The parties that had a deputy in a group with more than one party (the Grupo Mixto…), in the order of `bloques`. */
  separados?: string[];
  /** The deputies counted in «otros», with their list: they left the group of their party. */
  otros?: { nombre: string; lista?: string }[];
  bloques: string[];
  votaciones: CongressVote[];
}

/**
 * The vote of each deputy (`src/data/congreso/<legislatura>/diputados.json`), to draw the Congress seat by seat.
 * `votos[i]` is one character for each deputy of `diputados`, in the order of `votaciones` of `votaciones.json`:
 * `S` yes, `N` no, `A` abstention, `X` did not vote, `.` not a deputy on that day. The group, the party and the seat
 * of a deputy change seldom: `tramos` gives them from the vote `desde` (an index of the votes) until the next span.
 */
export interface CongressDeputiesFile {
  legislatura: string;
  diputados: {
    nombre: string;
    lista?: string;
    circunscripcion?: string;
    tramos: { desde: number; grupo: string; bloque: string; asiento: string }[];
  }[];
  votos: string[];
}

/** The counts of one party in one vote, or `null` when it had no deputy. */
export function countsOf(file: Pick<CongressVotesFile, 'bloques'>, vote: CongressVote, blocId: string): VoteCounts | null {
  const index = file.bloques.indexOf(blocId);
  return index === -1 ? null : (vote.b[index] ?? null);
}

/** How a party voted in one year, or in the whole legislature. */
export interface BlocSummary {
  /** Votes in which the party had at least one deputy. */
  votes: number;
  si: number;
  no: number;
  abstencion: number;
  ausente: number;
  /** Votes in which the party split (`blocPosition`). */
  divided: number;
}

export function blocSummary(file: CongressVotesFile, blocId: string, year?: string): BlocSummary {
  const summary: BlocSummary = { votes: 0, si: 0, no: 0, abstencion: 0, ausente: 0, divided: 0 };
  for (const vote of file.votaciones) {
    if (year && !vote.fecha.startsWith(year)) continue;
    const counts = countsOf(file, vote, blocId);
    if (!counts) continue;
    const { position, divided } = blocPosition(counts);
    summary.votes++;
    summary[position]++;
    if (divided) summary.divided++;
  }
  return summary;
}

/**
 * How often two parties voted the same: the share of the votes in which both voted (neither is «ausente») and took
 * the same position. `null` when they never voted together.
 */
export function agreement(file: CongressVotesFile, a: string, b: string, year?: string): { same: number; both: number } | null {
  let same = 0;
  let both = 0;
  for (const vote of file.votaciones) {
    if (year && !vote.fecha.startsWith(year)) continue;
    const ca = countsOf(file, vote, a);
    const cb = countsOf(file, vote, b);
    if (!ca || !cb) continue;
    const pa = blocPosition(ca).position;
    const pb = blocPosition(cb).position;
    if (pa === 'ausente' || pb === 'ausente') continue;
    both++;
    if (pa === pb) same++;
  }
  return both === 0 ? null : { same, both };
}

/** The years with votes, oldest first. */
export const voteYears = (file: CongressVotesFile) => [...new Set(file.votaciones.map((vote) => vote.fecha.slice(0, 4)))].sort();
