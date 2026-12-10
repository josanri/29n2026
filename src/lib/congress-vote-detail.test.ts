import { describe, expect, it } from 'vitest';
import {
  buildHemicycleSeats,
  congressSeatPosition,
  describeSeat,
  formatDeputyName,
  partyArcSegments,
  resolveDeputyVotes,
  type YearDeputiesData,
} from './congress-vote-detail';
import { HEMICYCLE, hemicyclePositions } from './simulator';

describe('congress-vote-detail', () => {
  const blocIds = ['sumar', 'psoe', 'pp', 'otros'];
  const payload: YearDeputiesData = {
    ids: ['2026-09-30-s202-v19', '2026-09-30-s202-v20'],
    diputados: [
      { n: 'García Pérez, Ana', c: 'Madrid', t: [[0, 'GS', 'psoe']] },
      { n: 'López Ruiz, Juan', c: 'Sevilla', t: [[0, 'GS', 'psoe']] },
      { n: 'Martín Díaz, Eva', c: 'Valencia', t: [[0, 'GP', 'pp']] },
      { n: 'Sanz Gómez, Luis', c: 'Bilbao', t: [[0, 'GMx', 'otros']] },
    ],
    votos: ['SSNS', 'SNN.'],
  };

  it('resolves active deputies and flags dissenters against their party majority', () => {
    const vote = {
      id: '2026-09-30-s202-v20',
      b: [null, [1, 1, 0, 0] as [number, number, number, number], [0, 1, 0, 0] as [number, number, number, number], null],
    };
    const deputies = resolveDeputyVotes(vote, blocIds, payload);
    // Deputy 4 has '.' (not active on that vote)
    expect(deputies).toHaveLength(3);
    expect(deputies[0]).toMatchObject({ name: 'García Pérez, Ana', blocId: 'psoe', position: 'si', dissent: false });
    // Tie in PSOE: blocPosition picks 'si' first, so 'no' is flagged as dissent
    expect(deputies[1]).toMatchObject({ name: 'López Ruiz, Juan', blocId: 'psoe', position: 'no', dissent: true });
    expect(deputies[2]).toMatchObject({ name: 'Martín Díaz, Eva', blocId: 'pp', position: 'no', dissent: false });
  });

  it('orders hemicycle seats by party or by vote position', () => {
    const vote = {
      id: '2026-09-30-s202-v19',
      b: [null, [2, 0, 0, 0] as [number, number, number, number], [0, 1, 0, 0] as [number, number, number, number], [1, 0, 0, 0] as [number, number, number, number]],
    };
    const deputies = resolveDeputyVotes(vote, blocIds, payload);

    const byParty = buildHemicycleSeats(deputies, blocIds, [3, 1, 0, 0], 'party');
    expect(byParty.map((s) => s.blocId)).toEqual(['psoe', 'psoe', 'pp', 'otros']);

    const byVote = buildHemicycleSeats(deputies, blocIds, [3, 1, 0, 0], 'vote');
    expect(byVote.map((s) => s.position)).toEqual(['si', 'si', 'si', 'no']);
    expect(byVote.map((s) => s.blocId)).toEqual(['psoe', 'psoe', 'otros', 'pp']);
  });

  it('synthesizes seats from totals for secret votes', () => {
    const seats = buildHemicycleSeats([], blocIds, [3, 2, 1, 1], 'party');
    expect(seats.map((s) => s.position)).toEqual(['si', 'si', 'si', 'abstencion', 'no', 'no', 'ausente']);
  });

  it('formats Spanish deputy names into natural order', () => {
    expect(formatDeputyName('Palencia Rubio, Héctor')).toBe('Héctor Palencia Rubio');
    expect(formatDeputyName('Sin coma')).toBe('Sin coma');
  });

  it('computes outer arc segments for contiguous party wedges', () => {
    const seats = [
      ...Array.from({ length: 120 }, () => ({ position: 'si' as const, blocId: 'psoe' })),
      ...Array.from({ length: 137 }, () => ({ position: 'no' as const, blocId: 'pp' })),
    ];
    const { positions } = hemicyclePositions(seats.length, HEMICYCLE.rows);
    const arcs = partyArcSegments(seats, positions, HEMICYCLE.centerX, HEMICYCLE.centerY, 202, 216);
    expect(arcs).toHaveLength(2);
    expect(arcs[0].blocId).toBe('psoe');
    expect(arcs[0].count).toBe(120);
    expect(arcs[1].blocId).toBe('pp');
    expect(arcs[0].startAngle).toBeGreaterThan(arcs[1].startAngle);
    expect(arcs[0].path).toMatch(/^M /);
  });

  it('maps real Congress seat codes across sectors, Mesa, and remote votes', () => {
    const leftSeat = congressSeatPosition('1501')!;
    const centerSeat = congressSeatPosition('2508')!;
    const rightSeat = congressSeatPosition('3517')!;
    expect(leftSeat.x).toBeLessThan(centerSeat.x);
    expect(centerSeat.x).toBeLessThan(rightSeat.x);

    const mesaPres = congressSeatPosition('1')!;
    expect(mesaPres).toEqual({ x: 200, y: 214, kind: 'mesa', isPresidency: true });
    expect(congressSeatPosition('-1')).toBeNull();
    expect(describeSeat('1')).toContain('Presidencia');
    expect(describeSeat('-1')).toBe('Voto telemático');
  });
});
