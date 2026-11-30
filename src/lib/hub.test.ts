import { describe, expect, it } from 'vitest';
import type { CalendarEvent } from '@/lib/election-data';
import type { ResultsFeed, SenateFeed } from '@/lib/results';
import { HEMICYCLE, hemicyclePositions } from './simulator';
import { congressSnapshot, countedText, layoutTimeline, milestones, seatCells, senateSnapshot, timelinePosition } from './hub';

const catalog = [
  { id: 'psoe', acronym: 'PSOE', color: '#e30613', seats2023: 3 },
  { id: 'pp', acronym: 'PP', color: '#1d84ce', seats2023: 1 },
];

const feed = {
  areas: [
    {
      code: '01',
      name: 'A',
      seats: 4,
      counted: 100,
      census: 100,
      voters: 80,
      null: 0,
      blank: 0,
      parties: [
        // D'Hondt with 4 seats: PP 2, PSOE 1, NEW 1.
        { id: 'pp', acronym: 'PP', votes: 40 },
        { id: 'psoe', acronym: 'PSOE', votes: 30 },
        { id: 'x-new', acronym: 'NEW', votes: 25 },
      ],
    },
  ],
} as unknown as ResultsFeed;

describe('congressSnapshot', () => {
  it('sums the seats, sorts by seats and keeps the catalog order for the hemicycle', () => {
    const snapshot = congressSnapshot(feed, catalog, '#888')!;
    expect(snapshot.totalSeats).toBe(4);
    expect(snapshot.parties.map((party) => party.id)).toEqual(['pp', 'psoe', 'x-new']);
    expect(snapshot.seatOrder.map((party) => party.id)).toEqual(['psoe', 'pp', 'x-new']);
    expect(snapshot.turnout).toBe(80);
  });

  it('compares with 2023 only the parties of the catalog', () => {
    const snapshot = congressSnapshot(feed, catalog, '#888')!;
    const change = Object.fromEntries(snapshot.parties.map((party) => [party.id, party.change]));
    expect(change).toEqual({ pp: 1, psoe: -2, 'x-new': null });
    expect(snapshot.parties.find((party) => party.id === 'x-new')?.color).toBe('#888');
  });

  it('returns null with no file or no seats', () => {
    expect(congressSnapshot(null, catalog, '#888')).toBeNull();
    expect(congressSnapshot({ areas: [] } as unknown as ResultsFeed, catalog, '#888')).toBeNull();
  });
});

describe('senateSnapshot', () => {
  it('counts the elected senators of each party', () => {
    const senate = {
      areas: [
        {
          code: '01',
          name: 'A',
          seats: 2,
          counted: 100,
          census: 1,
          voters: 1,
          null: 0,
          blank: 0,
          candidates: [
            { name: 'a', partyId: 'pp', acronym: 'PP', votes: 30, elected: true },
            { name: 'b', partyId: 'pp', acronym: 'PP', votes: 29, elected: true },
            { name: 'c', partyId: 'psoe', acronym: 'PSOE', votes: 10, elected: false },
          ],
        },
      ],
    } as unknown as SenateFeed;
    expect(senateSnapshot(senate, catalog, '#888')).toEqual({
      elected: 2,
      parties: [{ id: 'pp', acronym: 'PP', color: '#1d84ce', seats: 2 }],
    });
  });
});

describe('milestones', () => {
  const event = (id: string, date: string, endDate?: string): CalendarEvent => ({
    id,
    date,
    endDate,
    title: id,
    description: '',
    source: id === 'convocatoria' ? 'derived' : 'official',
  });

  it('takes the last day of a deadline and the first day of the convocation, inside the range', () => {
    const events = [
      event('convocatoria', '2027-03-30'),
      event('censo-ue', '2026-10-01', '2026-12-30'),
      event('censo-reciprocidad', '2026-12-01', '2027-01-15'),
      event('campana', '2027-05-07', '2027-05-21'),
    ];
    expect(milestones(events, '2026-11-29', '2027-05-23').map((item) => [item.id, item.date, item.estimated])).toEqual([
      ['censo-ue', '2026-12-30', false],
      ['censo-reciprocidad', '2027-01-15', false],
      ['convocatoria', '2027-03-30', true],
    ]);
    expect(milestones(events, '2027-01-01', '2027-05-23').map((item) => item.id)).toEqual(['censo-reciprocidad', 'convocatoria']);
  });
});

describe('seatCells', () => {
  const { positions } = hemicyclePositions(350);
  const { centerX, centerY, innerRadius, outerRadius, rows } = HEMICYCLE;
  const cells = seatCells(positions, { x: centerX, y: centerY }, (outerRadius - innerRadius) / (rows - 1));

  it('gives one closed area to each seat', () => {
    expect(cells).toHaveLength(350);
    expect(cells.every((cell) => cell.startsWith('M') && cell.endsWith('Z'))).toBe(true);
  });

  it('the areas of a row go from the left edge (angle π) to the right edge (angle 0) with no gap', () => {
    // The first cell of the outer row starts at the far left point, and the last one ends at the far right point.
    const outer = outerRadius + (outerRadius - innerRadius) / (rows - 1) / 2;
    expect(cells.some((cell) => cell.startsWith(`M${(centerX - outer).toFixed(2)} ${centerY.toFixed(2)}`))).toBe(true);
    expect(cells.some((cell) => cell.includes(`${(centerX + outer).toFixed(2)} ${centerY.toFixed(2)}L`))).toBe(true);
  });
});

describe('countedText', () => {
  it('never rounds up to 100 %', () => {
    expect(countedText(100)).toBe('100 %');
    expect(countedText(99.997)).toBe('99,99 %');
    expect(countedText(99.99)).toBe('99,99 %');
    expect(countedText(87.5)).toBe('87,5 %');
    expect(countedText(40)).toBe('40 %');
  });

  it('takes the official share of the file when it has one', () => {
    expect(congressSnapshot({ ...feed, counted: 99.99 } as ResultsFeed, catalog, '#888')!.counted).toBe(99.99);
  });
});

describe('timeline', () => {
  it('places a date between the two ends', () => {
    expect(timelinePosition('2026-11-29', '2026-11-29', '2027-05-23')).toBe(0);
    expect(timelinePosition('2027-05-23', '2026-11-29', '2027-05-23')).toBe(100);
    expect(timelinePosition('2026-01-01', '2026-11-29', '2027-05-23')).toBe(0);
  });

  it('puts the texts in two lanes with no overlap', () => {
    const labels = layoutTimeline([0, 17, 27, 69, 100]);
    expect(labels.map((label) => label?.lane)).toEqual(['above', 'below', 'above', 'above', 'below']);
    expect(labels[4]?.anchor).toBe('end');
  });

  it('leaves out a text with no free place', () => {
    expect(layoutTimeline([0, 5, 10, 100])[2]).toBeNull();
  });
});
