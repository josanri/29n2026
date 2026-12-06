/**
 * The history of each party across the general elections of the site (`/partidos/` and `/partidos/<id>/`).
 * A party is the same party in two elections only when its program has the same `id` in both: a party that changed
 * its id, ran under another name or inside a coalition shows as two parties. No equivalence is guessed.
 */
import { compareText } from './format';
import { announcedMeasures, type Program } from './programs';
import { getGeneralElection, type GeneralElectionContext, type GeneralElectionId } from './general-election';
import { readResultsFile } from './results-files';
import { senateTotal, type SenateFeed } from './results';

/** The general elections of the site, from the oldest to the newest: the order of a timeline. */
export const HISTORY_ELECTIONS: readonly GeneralElectionId[] = [
  '1977/generales',
  '1979/generales',
  '1982/generales',
  '1986/generales',
  '1989/generales',
  '1993/generales',
  '1996/generales',
  '2000/generales',
  '2004/generales',
  '2008/generales',
  '2011/generales',
  '2015/generales',
  'repeticiones/2016/generales',
  '2019/generales',
  'repeticiones/2019/generales',
  '2023/generales',
  '2026/generales',
];

export interface PartyElectionResults {
  /** Seats won in the Congress. */
  seats: number;
  votes: number;
  /** Share of the valid votes of Spain (0-100). */
  share: number;
  /** Percent of the count (100 when it is complete). */
  counted: number;
  /** `true` when the count of the election is final. */
  final: boolean;
}

export interface PartyElectionEntry {
  ctx: GeneralElectionContext;
  program: Program;
  /** The measures that the program has published (none without a program). */
  measureCount: number;
  /** The results in the Congress, or `null` when the party has no list of its own in the data of the results. */
  congress: PartyElectionResults | null;
  /** Senators elected, or `null` when the election has no Senate results. */
  senateSeats: number | null;
  /** The other parties of its joint list, when the party is the joint list. */
  jointList: Program[] | null;
  /** The joint lists (with a page of their own) that the party is part of, and their elected senators. */
  memberOf: { list: Program; chambers: ('congress' | 'senate')[]; senateSeats: number | null }[];
}

export interface PartyHistory {
  id: string;
  /** The names and colors of the newest election the party ran in. */
  latest: Program;
  /** One entry per general election the party ran in, from the oldest to the newest. */
  entries: PartyElectionEntry[];
  /** `true` for each election of `HISTORY_ELECTIONS` in which the party ran. */
  ranIn: Record<GeneralElectionId, PartyElectionEntry | null>;
}

const senateCache = new Map<GeneralElectionId, Map<string, number> | null>();

/** The senators elected per program id, in one election. A list of the catalog counts for its `programId`. */
const senateSeatsByProgram = (ctx: GeneralElectionContext): Map<string, number> | null => {
  if (senateCache.has(ctx.id)) return senateCache.get(ctx.id)!;
  const feed = readResultsFile<SenateFeed>('senado.json', ctx.id);
  let seats: Map<string, number> | null = null;
  if (feed && Array.isArray(feed.areas) && feed.areas.length > 0) {
    seats = new Map();
    const programIdOf = new Map(ctx.results.parties.map((party) => [party.id, party.programId]));
    for (const party of senateTotal(feed.areas).parties) {
      const id = programIdOf.get(party.id) ?? party.id;
      seats.set(id, (seats.get(id) ?? 0) + (party.seats ?? 0));
    }
  }
  senateCache.set(ctx.id, seats);
  return seats;
};

const entryFor = (ctx: GeneralElectionContext, program: Program): PartyElectionEntry => {
  const results = ctx.partyResults(program);
  const senate = senateSeatsByProgram(ctx);
  const joint = ctx.relations.jointListMembers(program);
  return {
    ctx,
    program,
    measureCount: program.hasProgram ? announcedMeasures(program).length : 0,
    congress: results
      ? {
          seats: results.seats,
          votes: results.votes,
          share: results.share,
          counted: results.counted,
          final: ctx.results.config.status === 'definitivo',
        }
      : null,
    senateSeats: senate ? (senate.get(program.id) ?? 0) : null,
    jointList: joint ? joint.members : null,
    memberOf: ctx.relations
      .relationsOf(program)
      .filter((relation) => relation.jointList && relation.jointList.id !== program.id)
      .filter((relation, index, all) => all.findIndex((other) => other.jointList!.id === relation.jointList!.id) === index)
      .map((relation) => ({
        list: relation.jointList!,
        chambers: relation.chambers,
        senateSeats: senate ? (senate.get(relation.jointList!.id) ?? 0) : null,
      })),
  };
};

let cache: PartyHistory[] | null = null;

/** Every party that ran in a general election of the site, sorted by acronym. */
export function partyHistories(): PartyHistory[] {
  if (cache) return cache;
  const ids = new Set(HISTORY_ELECTIONS.flatMap((id) => getGeneralElection(id).programs.map((program) => program.id)));
  cache = [...ids]
    .map((id) => {
      const ranIn = {} as Record<GeneralElectionId, PartyElectionEntry | null>;
      const entries: PartyElectionEntry[] = [];
      for (const electionId of HISTORY_ELECTIONS) {
        const ctx = getGeneralElection(electionId);
        const program = ctx.programs.find((candidate) => candidate.id === id);
        const entry = program ? entryFor(ctx, program) : null;
        ranIn[electionId] = entry;
        if (entry) entries.push(entry);
      }
      return { id, latest: entries[entries.length - 1].program, entries, ranIn };
    })
    .sort((a, b) => compareText(a.latest.acronym, b.latest.acronym));
  return cache;
}

/** The history of a party, or `undefined` when it ran in none of `HISTORY_ELECTIONS`. */
export function findPartyHistory(id: string): PartyHistory | undefined {
  return partyHistories().find((history) => history.id === id);
}

export function partyHistory(id: string): PartyHistory {
  const found = findPartyHistory(id);
  if (!found) throw new Error(`Unknown party in the general elections: ${id}`);
  return found;
}
