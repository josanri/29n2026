/**
 * Data of the front page (`/`): the summary of a general election (Congress and Senate) and the milestones of the
 * timeline to the next election day. Pure functions: the page reads the files and passes them here.
 */
import type { CalendarEvent } from '@/lib/election-data';
import { nationalTotal, senateTotal, share, sortParties, turnout, type ResultsFeed, type SenateFeed } from '@/lib/results';

/**
 * The election whose count goes on, and until when (YYYY-MM-DD, included): the general count and the vote from abroad
 * (CERA). Until then its result leads the front page and the menu marks it as «Escrutinio»; after it, it moves to
 * «Archivo histórico». The site is static: the change comes with the first build after the date.
 */
export const ACTIVE_COUNT = { electionId: '2026/generales', until: '2026-12-15' } as const;

/** True while the count of `electionId` goes on, on the day `today` (YYYY-MM-DD). */
export const isCountActive = (electionId: string, today: string) => electionId === ACTIVE_COUNT.electionId && today <= ACTIVE_COUNT.until;

export interface CatalogParty {
  id: string;
  acronym: string;
  color: string;
  /** A second color, for a party that looks like another one of the same election (see `party-paint.ts`). */
  color2?: string;
  seats2023?: number;
}

export interface HubParty {
  id: string;
  acronym: string;
  color: string;
  color2?: string;
  seats: number;
  /** Seats minus the seats of 2023. `null` for a list that is not in the catalog. */
  change: number | null;
  /** Share of the valid votes, 0 to 100. */
  share: number;
}

export interface CongressSnapshot {
  totalSeats: number;
  /** Counted, 0 to 100: the official share of the file of Spain, else the mean weighted by seats. */
  counted: number;
  /** Turnout over the census, 0 to 100. */
  turnout: number;
  /** The parties with seats, the most seats first. */
  parties: HubParty[];
  /** The same parties from the left to the right of the hemicycle: the order of the catalog. */
  seatOrder: HubParty[];
}

export interface SenateSnapshot {
  elected: number;
  parties: Pick<HubParty, 'id' | 'acronym' | 'color' | 'color2' | 'seats'>[];
}

export function congressSnapshot(
  feed: ResultsFeed | null,
  catalog: readonly CatalogParty[],
  otherColor: string,
): CongressSnapshot | null {
  if (!feed || !Array.isArray(feed.areas) || feed.areas.length === 0) return null;
  const total = nationalTotal(feed.areas);
  const index = new Map(catalog.map((party, position) => [party.id, position]));
  const parties = sortParties(total.parties)
    .filter((party) => (party.seats ?? 0) > 0)
    .map((party): HubParty => {
      const ref = catalog[index.get(party.id) ?? -1];
      const seats = party.seats ?? 0;
      return {
        id: party.id,
        acronym: ref?.acronym ?? party.acronym,
        color: ref?.color ?? party.color ?? otherColor,
        color2: ref?.color2,
        seats,
        change: ref ? seats - (ref.seats2023 ?? 0) : null,
        share: share(party.votes, total),
      };
    });
  if (parties.length === 0) return null;
  const seatOrder = [...parties].sort((a, b) => (index.get(a.id) ?? 999) - (index.get(b.id) ?? 999));
  return {
    totalSeats: parties.reduce((sum, party) => sum + party.seats, 0),
    // The official share of the Ministry when the file has it; else the mean of the constituencies.
    counted: feed.counted ?? total.counted,
    turnout: turnout(total),
    parties,
    seatOrder,
  };
}

export function senateSnapshot(feed: SenateFeed | null, catalog: readonly CatalogParty[], otherColor: string): SenateSnapshot | null {
  if (!feed || !Array.isArray(feed.areas) || feed.areas.length === 0) return null;
  const byId = new Map(catalog.map((party) => [party.id, party]));
  const parties = senateTotal(feed.areas)
    .parties.filter((party) => (party.seats ?? 0) > 0)
    .map((party) => ({
      id: party.id,
      acronym: byId.get(party.id)?.acronym ?? party.acronym,
      color: byId.get(party.id)?.color ?? party.color ?? otherColor,
      color2: byId.get(party.id)?.color2,
      seats: party.seats ?? 0,
    }));
  if (parties.length === 0) return null;
  return { elected: parties.reduce((sum, party) => sum + party.seats, 0), parties };
}

/**
 * The area of each seat of a hemicycle, for the pointer: a piece of ring around the seat. Its row gives the radius
 * band (half a row step inside and outside), and the midpoints to the seats beside it in the same row give the
 * angles. The pieces cover the whole hemicycle and never overlap, so a point between two seats belongs to the nearest
 * seat of its row, never to two parties. Returns one SVG path for each seat, in the order of `seats`.
 */
export function seatCells(
  seats: readonly { x: number; y: number }[],
  center: { x: number; y: number },
  rowStep: number,
): string[] {
  const polar = seats.map((seat, index) => ({
    index,
    radius: Math.round(Math.hypot(seat.x - center.x, center.y - seat.y) * 10) / 10,
    angle: Math.atan2(center.y - seat.y, seat.x - center.x),
  }));
  const rows = new Map<number, typeof polar>();
  for (const seat of polar) rows.set(seat.radius, [...(rows.get(seat.radius) ?? []), seat]);
  const point = (radius: number, angle: number) =>
    `${(center.x + radius * Math.cos(angle)).toFixed(2)} ${(center.y - radius * Math.sin(angle)).toFixed(2)}`;
  const cells: string[] = new Array(seats.length);
  for (const [radius, row] of rows) {
    const ordered = [...row].sort((a, b) => b.angle - a.angle);
    const inner = Math.max(0, radius - rowStep / 2);
    const outer = radius + rowStep / 2;
    ordered.forEach((seat, position) => {
      const from = position === 0 ? Math.PI : (ordered[position - 1].angle + seat.angle) / 2;
      const to = position === ordered.length - 1 ? 0 : (seat.angle + ordered[position + 1].angle) / 2;
      const large = from - to > Math.PI ? 1 : 0;
      cells[seat.index] =
        `M${point(outer, from)}A${outer} ${outer} 0 ${large} 1 ${point(outer, to)}` +
        `L${point(inner, to)}A${inner} ${inner} 0 ${large} 0 ${point(inner, from)}Z`;
    });
  }
  return cells;
}

/** The events of a calendar that the front page shows, and which day of each one: the first or the last. */
const MILESTONES: Record<string, { at: 'start' | 'end'; label: string }> = {
  'censo-ue': { at: 'end', label: 'Cierra el censo de extranjeros de la UE' },
  'censo-reciprocidad': { at: 'end', label: 'Cierra el censo de países con acuerdo de reciprocidad' },
  convocatoria: { at: 'start', label: 'Convocatoria en el boletín oficial' },
};

export interface Milestone {
  id: string;
  date: string;
  label: string;
  /** A date from the deadlines of the LOREG, not from an official document: it can change. */
  estimated: boolean;
}

/** The milestones of `events` after `from` and before `to` (YYYY-MM-DD), in order. */
export function milestones(events: readonly CalendarEvent[], from: string, to: string): Milestone[] {
  return events
    .flatMap((event) => {
      const rule = MILESTONES[event.id];
      if (!rule) return [];
      const date = rule.at === 'end' ? (event.endDate ?? event.date) : event.date;
      return date > from && date < to ? [{ id: event.id, date, label: rule.label, estimated: event.source === 'derived' }] : [];
    })
    .sort((a, b) => a.date.localeCompare(b.date));
}

/**
 * The counted share as a text, never rounded up: «100 %» only when the count is complete. 99.997 is «99,99 %».
 */
export const countedText = (counted: number) => {
  if (counted >= 100) return '100 %';
  const floored = Math.floor(counted * 100) / 100;
  return `${floored.toLocaleString('es-ES', { minimumFractionDigits: floored % 1 === 0 ? 0 : 1, maximumFractionDigits: 2 })} %`;
};

const dayNumber =(date: string) => Date.parse(`${date}T00:00:00Z`) / 86_400_000;

/** Position of `date` between `from` and `to`, 0 to 100. */
export const timelinePosition = (date: string, from: string, to: string) => {
  const span = dayNumber(to) - dayNumber(from);
  if (span <= 0) return 0;
  return Math.min(100, Math.max(0, (100 * (dayNumber(date) - dayNumber(from))) / span));
};

export interface TimelineLabel {
  position: number;
  lane: 'above' | 'below';
  /** `end`: the text ends at the point (near the right edge). */
  anchor: 'start' | 'end';
}

/**
 * Puts the text of each point above or below the line so that no two texts overlap. The first point (the election
 * that passed) is above and the last one (the next election) is below, at the right. A text takes `width` percent of
 * the line. A point that has no free place gets `null`: the page shows its dot, and its text only in the list.
 */
export function layoutTimeline(positions: readonly number[], width = 18): (TimelineLabel | null)[] {
  const range = (position: number) => (position > 100 - width ? [position - width, position] : [position, position + width]);
  const anchorOf = (position: number) => (position > 100 - width ? 'end' : 'start') as TimelineLabel['anchor'];
  const used: Record<TimelineLabel['lane'], number[][]> = { above: [], below: [] };
  const free = (lane: TimelineLabel['lane'], [a, b]: number[]) => used[lane].every(([c, d]) => b <= c || a >= d);
  const last = positions.length - 1;
  const result: (TimelineLabel | null)[] = positions.map(() => null);
  const place = (index: number, lane: TimelineLabel['lane']) => {
    used[lane].push(range(positions[index]));
    result[index] = { position: positions[index], lane, anchor: anchorOf(positions[index]) };
  };
  if (positions.length > 0) place(0, 'above');
  if (last > 0) place(last, 'below');
  let prefer: TimelineLabel['lane'] = 'below';
  for (let index = 1; index < last; index += 1) {
    const span = range(positions[index]);
    const other: TimelineLabel['lane'] = prefer === 'below' ? 'above' : 'below';
    const lane: TimelineLabel['lane'] | null = free(prefer, span) ? prefer : free(other, span) ? other : null;
    if (!lane) continue;
    place(index, lane);
    prefer = lane === 'below' ? 'above' : 'below';
  }
  return result;
}
