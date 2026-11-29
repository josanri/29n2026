import { describe, expect, it } from 'vitest';
import { buildTurnoutFeed, buildTurnoutTownsFeed, extractNationalScope, type OfficialDayScope } from './results_official';
import { classOf, isTurnoutFeed, isTurnoutTownsFeed, latestUpdate, publishedUpdates, turnoutChange, turnoutClasses } from './turnout';

const update = (orden: number, hora: string, participacion: number, votos: number, previous: number) => ({
  orden,
  hora,
  votos: { pro: votos, def: votos },
  participacion: { pro: participacion, def: participacion },
  porcentajeMesas: { pro: votos ? 99.98 : 0, def: votos ? 99.98 : 0 },
  avancesAnt: [{ convocatoria: '07-23', orden, votos: { pro: 1, def: 1 }, participacion: { pro: previous, def: previous } }],
});

// The shape of the real response of 29N at 14:45 (Spain, first update published, second not yet).
const scope = (codigo: string, nombre: string, first: number): OfficialDayScope => ({
  codigo,
  nombre,
  censoNoche: 1000,
  apertura: { porcMesasAbiertas: { pro: 100, def: 100 } },
  avances: {
    fecha: { pro: '2026-11-29T13:40:03.012+00:00', def: '2026-11-29T13:40:03.012+00:00' },
    avances: [update(2, '18:00', 0, 0, 53.13), update(1, '14:00', first, 450, 40.48)],
  },
});

describe('buildTurnoutFeed', () => {
  const feed = buildTurnoutFeed(
    { scope: scope('1', 'ESPAÑA', 45.75), mapa: [scope('29', 'MÁLAGA', 42.86), scope('15', 'A CORUÑA', 43.76)] },
    { mapa: [scope('09', 'CATALUNYA', 45.22)] },
    { names: { '29': 'Málaga', '15': 'A Coruña' }, source: 'pro' },
  );

  it('keeps the updates in order and marks the update that is not published', () => {
    expect(isTurnoutFeed(feed)).toBe(true);
    expect(feed.national.updates.map((item) => item.time)).toEqual(['14:00', '18:00']);
    expect(feed.national.updates[0]).toMatchObject({ turnout: 45.75, voters: 450, stations: 99.98, previous: { turnout: 40.48 } });
    expect(feed.national.updates[1].turnout).toBeNull();
    expect(latestUpdate(feed.national)?.order).toBe(1);
    expect(turnoutChange(feed.national.updates[0])).toBe(5.27);
    expect(turnoutChange(feed.national.updates[1])).toBeNull();
  });

  it('uses the names of the site and sorts by code', () => {
    expect(feed.provinces.map((area) => `${area.code} ${area.name}`)).toEqual(['15 A Coruña', '29 Málaga']);
    expect(feed.communities[0].name).toBe('Cataluña');
    expect(feed).toMatchObject({ previousLabel: '2023', opened: 100, kind: 'provisional', updatedAt: '2026-11-29T13:40:03.012Z' });
  });

  it('finds the scope of Spain of the Congress', () => {
    const scopeRef = { i: 0, c: 'abc', co: '1', n: 'España', l: 1 };
    expect(extractNationalScope({ amb: [{ elec: 3, ord: 2, ambitos: [] }, { elec: 2, ord: 1, ambitos: [scopeRef] }] })).toBe(scopeRef);
  });
});

describe('buildTurnoutTownsFeed', () => {
  it('keeps the municipalities (five digits) of the province', () => {
    const feed = buildTurnoutTownsFeed(
      '29',
      { scope: scope('29', 'MÁLAGA', 42.86), mapa: [scope('29067', 'MÁLAGA', 43.1), scope('29001', 'ALAMEDA', 41.47), scope('29', 'MÁLAGA', 42.86)] },
      { source: 'pro', previousLabel: '2023' },
    );
    expect(isTurnoutTownsFeed(feed)).toBe(true);
    expect(feed.towns.map((town) => town.code)).toEqual(['29001', '29067']);
    expect(feed.towns[0].updates[0]).toMatchObject({ turnout: 41.47, previous: { turnout: 40.48 } });
    expect(publishedUpdates(feed.towns[0])).toBe(1);
  });
});

describe('turnoutClasses', () => {
  it('makes five quantile classes on half points that contain every value', () => {
    // Two low outliers (Melilla, Las Palmas) and the peninsula between 42 and 52.
    const values = [34.13, 35.4, 42.1, 43.5, 44.2, 44.9, 45.6, 46.3, 47.2, 48.0, 49.1, 51.58];
    const classes = turnoutClasses(values);
    expect(classes).toHaveLength(5);
    expect(classes[0].from).toBe(34);
    expect(classes[4].to).toBe(52);
    for (const range of classes) expect((range.from * 2) % 1).toBe(0);
    const counts = [0, 0, 0, 0, 0];
    for (const value of values) counts[classOf(value, classes)] += 1;
    // The peninsula fills more than two classes.
    expect(counts.filter((count) => count > 0)).toHaveLength(5);
    expect(Math.max(...counts)).toBeLessThanOrEqual(4);
  });

  it('never ends after 100 %', () => {
    const classes = turnoutClasses([40, 45, 50, 60, 100]);
    expect(classes.at(-1)?.to).toBe(100);
    expect(classOf(100, classes)).toBe(classes.length - 1);
  });

  it('merges classes when values repeat', () => {
    const classes = turnoutClasses([40, 40, 40, 40, 45]);
    expect(classes.length).toBeLessThan(5);
    expect(classOf(45, classes)).toBe(classes.length - 1);
  });

  it('works with one value and with none', () => {
    expect(turnoutClasses([])).toEqual([]);
    const one = turnoutClasses([40]);
    expect(classOf(40, one)).toBe(0);
  });
});
