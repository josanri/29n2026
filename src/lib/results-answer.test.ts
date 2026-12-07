import { describe, expect, it } from 'vitest';
import { resultsAnswer } from './results-answer';
import type { AreaResult } from './results';

const area = (parties: [string, number, number][]): AreaResult => ({
  code: '28',
  name: 'Madrid',
  seats: parties.reduce((sum, [, , seats]) => sum + seats, 0),
  counted: 100,
  census: 1000,
  voters: 800,
  null: 0,
  blank: 0,
  parties: parties.map(([acronym, votes, seats]) => ({ id: acronym.toLowerCase(), acronym, name: acronym, votes, seats })),
});

describe('resultsAnswer', () => {
  it('says who won, with how many seats, and the second party', () => {
    const feed = { kind: 'definitivo' as const, counted: 100, areas: [area([['PP', 400, 4], ['PSOE', 300, 3], ['VOX', 100, 1]])] };
    expect(resultsAnswer({ feed, electionText: 'elecciones generales del 23 de julio de 2023', seats: 8 })).toBe(
      'PP ganó las elecciones generales del 23 de julio de 2023: 4 de los 8 escaños del Congreso y el 50,0 % de los votos. PSOE quedó en segundo lugar, con 3 escaños.',
    );
  });

  it('names an absolute majority', () => {
    const feed = { kind: 'definitivo' as const, counted: 100, areas: [area([['UCD', 600, 6], ['PSOE', 200, 2]])] };
    expect(resultsAnswer({ feed, electionText: 'elecciones', seats: 8 })).toContain('ganó las elecciones, con mayoría absoluta: 6 de los 8');
  });

  it('uses the present and the count while the count goes on', () => {
    const feed = { kind: 'provisional' as const, counted: 99.99, areas: [area([['PP', 400, 4], ['PSOE', 300, 3]])] };
    expect(resultsAnswer({ feed, electionText: 'elecciones', seats: 7 })).toMatch(/^Con el 99,99 % escrutado, PP gana .* PSOE queda en segundo lugar/);
  });

  it('is empty without seats', () => {
    const feed = { kind: 'provisional' as const, counted: 0, areas: [area([['PP', 0, 0]])] };
    expect(resultsAnswer({ feed, electionText: 'elecciones', seats: 7 })).toBe('');
  });
});
