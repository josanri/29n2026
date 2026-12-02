/**
 * The results of a party in the Congress, from `espana.json` when the site is built: for the party page
 * (`components/party/ResultsMap.astro`) and for its Markdown. A party matches its lists by the catalog of results
 * (`programId`) and, for a list outside the catalog, by its acronym, name or id, as the page /resultados/ does.
 */
import type { Program } from './programs';
import { readResultsFile } from './results-files';
import { nationalTotal, share, withSeats, type ResultsFeed } from './results';
import type { ResultsParty } from './election-data';
import { resultsParties as defaultResultsParties } from '@eleccion/resultados';

export interface PartyProvinceResult {
  code: string;
  name: string;
  /** The party has a list in the province. */
  runs: boolean;
  votes: number;
  seats: number;
  /** Share of the valid votes of the province (0-100). */
  share: number;
  counted: number;
}

export interface PartyResults {
  seats: number;
  /** Seats of 2023, when the party is in the catalog of results; else `null`. */
  seats2023: number | null;
  votes: number;
  share: number;
  counted: number;
  updatedAt: string;
  provinces: PartyProvinceResult[];
}

/** The key of /resultados/: no accents, no spaces, no dots. */
const key = (text: string) => text.normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase().replace(/[^A-Z0-9+]/g, '');

const feedCache = new Map<string, ResultsFeed | null>();
const feedFor = (electionId: string) => {
  if (!feedCache.has(electionId)) {
    feedCache.set(electionId, readResultsFile<ResultsFeed>('espana.json', electionId));
  }
  return feedCache.get(electionId) ?? null;
};

/** The results of a party for a specific election, or `null` with no results or when the party has no list anywhere. */
export const partyResultsFor = (
  program: Program,
  electionId = '2026/generales',
  catalog: readonly ResultsParty[] = defaultResultsParties,
): PartyResults | null => {
  const data = feedFor(electionId);
  if (!data || !Array.isArray(data.areas)) return null;
  const catalogAll = new Set(catalog.map((party) => party.id));
  const catalogIds = new Set(catalog.filter((party) => party.programId === program.id).map((party) => party.id));
  const ownKeys = new Set([program.acronym, program.partyName, program.id].filter(Boolean).map((text) => key(text!)));
  const isOwn = (party: { id: string; acronym: string; name?: string }) =>
    catalogIds.has(party.id) ||
    (program.resultsIds ?? []).includes(party.id) ||
    (!catalogAll.has(party.id) &&
      [party.acronym, party.name, party.id.replace(/^x-/, ''), party.acronym.split(/[-,]/)[0]].some(
        (text) => text && key(text).length >= 3 && ownKeys.has(key(text)),
      ));
  const provinces = data.areas.map((raw) => {
    const area = withSeats(raw);
    const own = area.parties.filter(isOwn);
    const votes = own.reduce((sum, party) => sum + party.votes, 0);
    return {
      code: area.code,
      name: area.name,
      runs: own.length > 0,
      votes,
      seats: own.reduce((sum, party) => sum + (party.seats ?? 0), 0),
      share: share(votes, area),
      counted: area.counted,
    };
  });
  if (!provinces.some((province) => province.runs)) return null;
  const total = nationalTotal(data.areas);
  const votes = total.parties.filter(isOwn).reduce((sum, party) => sum + party.votes, 0);
  return {
    seats: provinces.reduce((sum, province) => sum + province.seats, 0),
    seats2023: catalogIds.size ? catalog.filter((party) => catalogIds.has(party.id)).reduce((sum, party) => sum + party.seats2023, 0) : null,
    votes,
    share: share(votes, total),
    counted: typeof data.counted === 'number' ? data.counted : total.counted,
    updatedAt: data.updatedAt,
    provinces,
  };
};

/** The results of a party, or `null` with no results or when the party has no list anywhere. */
export const partyResults = (program: Program): PartyResults | null => partyResultsFor(program);
