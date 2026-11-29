/**
 * Turnout of the election day: the updates («avances») of the Ministerio del Interior at 14:00 and 18:00, for Spain,
 * each autonomous community and each province, with the same update of the previous general election.
 *
 * Format `electosfera-participacion/1` (file `participacion.json`, written by `scripts/results_official.ts`):
 *   { format, kind, updatedAt, previousLabel, national, communities[], provinces[] }
 * The municipalities of a province go in `participacion-<provincia>.json` (format `electosfera-participacion-municipios/1`),
 * which the page reads only when the reader opens that province.
 * An update that the Ministry has not published yet has `turnout: null`. The updates leave out the vote of the
 * Spaniards abroad (CERA), in 2026 and in the previous election, so the two numbers compare.
 */
import type { ResultsKind } from './results.ts';

export const TURNOUT_FORMAT = 'electosfera-participacion/1';
export const TURNOUT_TOWNS_FORMAT = 'electosfera-participacion-municipios/1';

export interface TurnoutPrevious {
  /** Turnout % (0-100) at the same hour of the previous election. */
  turnout: number;
  voters: number;
}

export interface TurnoutUpdate {
  /** 1 for 14:00, 2 for 18:00. */
  order: number;
  /** «14:00», peninsular time. */
  time: string;
  /** Turnout % (0-100), or `null` while the Ministry has not published this update. */
  turnout: number | null;
  voters: number;
  /** Share % of the polling stations in the update. */
  stations: number;
  previous: TurnoutPrevious | null;
}

export interface TurnoutArea {
  /** INE code: two digits for a province or a community, `ES` for Spain. */
  code: string;
  name: string;
  census: number;
  updates: TurnoutUpdate[];
}

export interface TurnoutFeed {
  format: typeof TURNOUT_FORMAT;
  kind: ResultsKind;
  updatedAt: string;
  /** The previous election of the comparison, as a year: «2023». */
  previousLabel: string;
  /** Share % of the polling stations that opened. */
  opened?: number;
  national: TurnoutArea;
  communities: TurnoutArea[];
  provinces: TurnoutArea[];
}

export interface TurnoutTownsFeed {
  format: typeof TURNOUT_TOWNS_FORMAT;
  kind: ResultsKind;
  updatedAt: string;
  previousLabel: string;
  /** INE code of the province, two digits. */
  province: string;
  /** One area for each municipality, with its INE code of five digits. */
  towns: TurnoutArea[];
}

/** The number of updates that the Ministry has published for an area. */
export const publishedUpdates = (area: TurnoutArea) => area.updates.filter((update) => update.turnout !== null).length;

/** The change in points from the previous election, or `null` with no update or no comparison. */
export const turnoutChange = (update: TurnoutUpdate | undefined) =>
  update && update.turnout !== null && update.previous ? Math.round((update.turnout - update.previous.turnout) * 100) / 100 : null;

/** The last update that the Ministry has published, or `undefined` before 14:00. */
export const latestUpdate = (area: TurnoutArea) => [...area.updates].reverse().find((update) => update.turnout !== null);

/** A feed of this format, with the expected shape. */
export const isTurnoutFeed = (value: unknown): value is TurnoutFeed => {
  const feed = value as TurnoutFeed | null;
  return Boolean(feed && feed.format === TURNOUT_FORMAT && feed.national && Array.isArray(feed.provinces) && Array.isArray(feed.communities));
};

export const isTurnoutTownsFeed = (value: unknown): value is TurnoutTownsFeed => {
  const feed = value as TurnoutTownsFeed | null;
  return Boolean(feed && feed.format === TURNOUT_TOWNS_FORMAT && typeof feed.province === 'string' && Array.isArray(feed.towns));
};

/**
 * Up to five classes for the map, with about the same number of provinces in each (quantiles), and limits on half
 * points. Classes of the same width do not work here: Canarias, Ceuta and Melilla are far below the rest, and the
 * peninsula falls in two classes.
 */
export const turnoutClasses = (values: number[], count = 5) => {
  const sorted = values.filter((value) => Number.isFinite(value)).sort((a, b) => a - b);
  if (!sorted.length) return [];
  const half = (value: number) => Math.round(value * 2) / 2;
  const low = Math.floor(sorted[0] * 2) / 2;
  // The top class ends after the highest value, and never after 100 % (a small municipality can reach it).
  const high = Math.min(Math.floor(sorted[sorted.length - 1] * 2) / 2 + 0.5, Math.max(100, sorted[sorted.length - 1]));
  const limits = [low];
  for (let index = 1; index < count; index += 1) {
    const limit = half(sorted[Math.floor((index * sorted.length) / count)]);
    if (limit > limits[limits.length - 1] && limit < high) limits.push(limit);
  }
  limits.push(high);
  return limits.slice(0, -1).map((from, index) => ({ from, to: limits[index + 1] }));
};

/** The class (0 to count - 1) of a value. */
export const classOf = (value: number, classes: { from: number; to: number }[]) => {
  const index = classes.findIndex((range) => value < range.to);
  return index < 0 ? classes.length - 1 : index;
};
