/**
 * The answer sentence at the top of a results page: who won, with how many seats, and on what date. A search
 * engine or an AI assistant that reads the page takes this sentence as the answer to «¿quién ganó las elecciones
 * de …?». The page draws the results in the browser, so without this sentence its HTML has no result.
 */
import { nationalTotal, share, sortParties, type ResultsFeed } from './results';
import { readResultsFile } from './results-files';

const percent = (value: number) => `${value.toLocaleString('es-ES', { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %`;

export interface ResultsAnswerInput {
  /** The national results, with one area for each constituency. */
  feed: Pick<ResultsFeed, 'kind' | 'counted' | 'areas'>;
  /** «elecciones generales del 23 de julio de 2023». */
  electionText: string;
  /** Seats of the chamber (350 in the Congress). */
  seats: number;
  /** «del Congreso». */
  chamber?: string;
}

/**
 * «PP ganó las elecciones generales del 23 de julio de 2023: 137 de los 350 escaños del Congreso y el 33,1 % de los
 * votos. PSOE quedó en segundo lugar, con 121 escaños.» Empty when no party has a seat yet.
 */
export const resultsAnswer = ({ feed, electionText, seats, chamber = 'del Congreso' }: ResultsAnswerInput): string => {
  if (!Array.isArray(feed.areas) || feed.areas.length === 0) return '';
  const total = nationalTotal(feed.areas);
  const [first, second] = sortParties(total.parties);
  if (!first || !first.seats) return '';
  const majority = Math.floor(seats / 2) + 1;
  const counted = typeof feed.counted === 'number' ? feed.counted : total.counted;
  const provisional = feed.kind !== 'definitivo' && counted < 100;
  // The acronym goes without an article, as in a headline: «la UCD» and «el PP» need a different one.
  // Two decimals for the count: 99,99 % is not 100 %.
  const countedText = `${counted.toLocaleString('es-ES', { maximumFractionDigits: 2 })} %`;
  const start = provisional ? `Con el ${countedText} escrutado, ${first.acronym} gana` : `${first.acronym} ganó`;
  const absolute = (first.seats ?? 0) >= majority ? ', con mayoría absoluta' : '';
  const sentence = `${start} las ${electionText}${absolute}: ${first.seats} de los ${seats} escaños ${chamber} y el ${percent(share(first.votes, total))} de los votos.`;
  const runnerUp = second?.seats
    ? ` ${second.acronym} ${provisional ? 'queda' : 'quedó'} en segundo lugar, con ${second.seats} ${second.seats === 1 ? 'escaño' : 'escaños'}.`
    : '';
  return sentence + runnerUp;
};

/** The answer for a general election and the date of its data, from its `espana.json`; `null` without results. */
export const generalResultsAnswer = (electionId: string, longDate: string, seats: number): { answer: string; updatedAt: string } | null => {
  const feed = readResultsFile<ResultsFeed>('espana.json', electionId);
  return feed ? { answer: resultsAnswer({ feed, electionText: `elecciones generales del ${longDate}`, seats }), updatedAt: feed.updatedAt } : null;
};
