import { describe, expect, it } from 'vitest';
import { MAP_REGIONS, boxOfTowns, decodeElection, duelResult, groupVotes, mixColor, packName, packRoots, packTile, parsePack, sectionLabel, shareOf, validVotes, type MesaElectionFile } from './mesa-map';

/** A pack as `paquetes.py` writes it: `EPK1`, the count, the index of tiles, then the bytes. */
function buildPack(tiles: [number, number, number[]][]): ArrayBuffer {
  const head = 8 + 16 * tiles.length;
  const size = head + tiles.reduce((sum, [, , bytes]) => sum + bytes.length, 0);
  const buffer = new ArrayBuffer(size);
  const view = new DataView(buffer);
  const bytes = new Uint8Array(buffer);
  bytes.set([...'EPK1'].map((c) => c.charCodeAt(0)));
  view.setUint32(4, tiles.length, true);
  let offset = 0;
  tiles.forEach(([x, y, data], i) => {
    view.setUint32(8 + 16 * i, x, true);
    view.setUint32(12 + 16 * i, y, true);
    view.setUint32(16 + 16 * i, offset, true);
    view.setUint32(20 + 16 * i, data.length, true);
    bytes.set(data, head + offset);
    offset += data.length;
  });
  return buffer;
}

describe('packs of vector tiles', () => {
  const roots = packRoots({ minzoom: 3, maxzoom: 11, bounds: [-18, 27, 4, 44], paquetes: { '10': [[4, 30, 23]], '5': [[5, 0, 0]] } });

  it('finds the pack of a tile by its ancestor', () => {
    // Tile 10/485/370 is inside tile 6/30/23 (shift 4).
    expect(packName(roots, 10, 485, 370)).toBe('10-4-30-23');
    expect(packName(roots, 5, 15, 12)).toBe('5-5-0-0');
  });

  it('gives null outside the packs', () => {
    expect(packName(roots, 10, 0, 0)).toBeNull();
    expect(packName(roots, 12, 0, 0)).toBeNull();
  });

  it('reads the tiles of a pack', () => {
    const pack = parsePack(buildPack([[1, 2, [9, 8, 7]], [3, 4, [6]]]));
    expect([...packTile(pack, 1, 2)!]).toEqual([9, 8, 7]);
    expect([...packTile(pack, 3, 4)!]).toEqual([6]);
    expect(packTile(pack, 5, 5)).toBeNull();
  });

  it('refuses a file that is not a pack', () => {
    expect(() => parsePack(new TextEncoder().encode('<!DOCTYPE html>').buffer as ArrayBuffer)).toThrow();
  });
});

describe('results by mesa', () => {
  // Two sections of one town: the first has two mesas, the second one mesa.
  const file: MesaElectionFile = {
    formato: 'electosfera-mesas/2',
    id: '02202307',
    tipo: '02',
    titulo: 'Congreso',
    partidos: [{ id: 'pp', a: 'PP' }, { id: 'psoe', a: 'PSOE' }],
    municipiosPequenos: [],
    s: ['2807901001', '2807901002'],
    ms: [2, 1],
    l: ['A', 'B', 'U'],
    c: [100, 200, 50],
    v: [70, 150, 40],
    b: [1, 2, 0],
    n: [1, 0, 2],
    o: [2, 1, 2],
    pv: [0, 40, 1, 28, 1, 148, 0, 20, 1, 18],
  };
  const election = decodeElection(file);

  it('adds the mesas up by section, the most voted first', () => {
    expect(election.sections.get('2807901001')).toEqual({ census: 300, voters: 220, blank: 3, nulls: 1, votes: [[1, 176], [0, 40]] });
  });

  it('adds the sections up by town', () => {
    expect(election.towns.get('28079')).toEqual({ census: 350, voters: 260, blank: 3, nulls: 3, votes: [[1, 194], [0, 60]] });
  });

  it('keeps each mesa of a section', () => {
    const rows = election.mesasOf('2807901001')!;
    expect(rows.map((row) => row.label)).toEqual(['A', 'B']);
    expect([...rows[0].votes]).toEqual([[0, 40], [1, 28]]);
    expect([...rows[1].votes]).toEqual([[1, 148]]);
    expect([...election.mesasOf('2807901002')![0].votes]).toEqual([[0, 20], [1, 18]]);
    expect(election.mesasOf('9999999999')).toBeNull();
  });

  it('counts blank votes as valid and null votes as not valid', () => {
    const area = election.sections.get('2807901002')!;
    expect(validVotes(area)).toBe(38);
    expect(shareOf(20, 40)).toBe(50);
    expect(shareOf(1, 0)).toBe(0);
  });
});

describe('helpers', () => {
  it('mixes a color with the paper', () => {
    expect(mixColor('#e30613', 0)).toBe('rgb(255,255,255)');
    expect(mixColor('#e30613', 1)).toBe('rgb(227,6,19)');
    expect(mixColor('#e30613', 2, [0, 0, 0])).toBe('rgb(227,6,19)');
    expect(mixColor('#ffffff', 0.5, [0, 0, 0])).toBe('rgb(128,128,128)');
  });

  it('names a section', () => {
    expect(sectionLabel('2807901001', 'Madrid')).toBe('Madrid · distrito 01 · sección 001');
  });
});

describe('places', () => {
  it('joins the boxes of the towns of a province', () => {
    const boxes = { '29067': [-4.6, 36.6, -4.3, 36.9], '29001': [-5.0, 36.5, -4.8, 36.7], '28079': [-3.9, 40.3, -3.5, 40.6] } as const;
    expect(boxOfTowns(boxes, '29')).toEqual([-5.0, 36.5, -4.3, 36.9]);
    expect(boxOfTowns(boxes, '28079')).toEqual([-3.9, 40.3, -3.5, 40.6]);
    expect(boxOfTowns(boxes, '01')).toBeNull();
  });

  it('keeps the quick regions inside Spain', () => {
    for (const { box } of MAP_REGIONS) {
      expect(box[0]).toBeLessThan(box[2]);
      expect(box[1]).toBeLessThan(box[3]);
      expect(box[0]).toBeGreaterThan(-19);
      expect(box[2]).toBeLessThan(5);
    }
  });
});

describe('duels', () => {
  // PP 0, PSOE 1, VOX 2, SUMAR 3: 100 valid votes with 4 blank.
  const area = { blank: 4, votes: [[0, 40], [1, 30], [2, 15], [3, 11]] as [number, number][] };

  it('adds the votes of a group', () => {
    expect(groupVotes(area, new Set([0, 2]))).toBe(55);
  });

  it('gives the side with more votes and its lead in points', () => {
    expect(duelResult(area, new Set([0, 2]), new Set([1, 3]))).toEqual({ side: 'a', lead: 14 });
    expect(duelResult(area, new Set([1]), new Set([0]))).toEqual({ side: 'b', lead: 10 });
    expect(duelResult(area, new Set([2, 3]), new Set([1]))).toEqual({ side: 'b', lead: 4 });
    expect(duelResult({ blank: 0, votes: [[0, 5], [1, 5]] }, new Set([0]), new Set([1]))).toEqual({ side: 'tie', lead: 0 });
  });

  it('has no side where neither group has votes', () => {
    expect(duelResult(area, new Set([7]), new Set([8]))).toEqual({ side: null, lead: 0 });
  });
});
