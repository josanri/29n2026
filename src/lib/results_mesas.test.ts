import { describe, expect, it } from 'vitest';
import {
  buildSectionFeedsFromDat,
  parseCandidaturasDat,
  parseMesasCommonDat,
  parseMesasPartiesDat,
  SECTIONS_FORMAT,
} from './results_mesas.ts';
import type { PartyRef } from './results.ts';

const padNum = (value: number, width: number) => String(value).padStart(width, '0');
const padText = (value: string, width: number) => value.padEnd(width, ' ').slice(0, width);

const makeCandidaturaLine = (code: string, acronym: string, name: string) =>
  `02202611${padText(code, 6)}${padText(acronym, 50)}${padText(name, 150)}`;

const makeCommonLine = (input: {
  province: string;
  town: string;
  district: string;
  section: string;
  mesa: string;
  census: number;
  blank: number;
  nullVotes: number;
  partyVotes: number;
  official?: boolean;
}) =>
  [
    '02',
    '2026',
    '11',
    '1',
    '12', // CCAA
    input.province,
    input.town,
    input.district,
    padText(input.section, 4),
    input.mesa,
    padNum(input.census, 7), // INE census
    padNum(input.census, 7), // scrutiny census
    padNum(0, 7),
    padNum(0, 7),
    padNum(0, 7),
    padNum(0, 7),
    padNum(input.blank, 7),
    padNum(input.nullVotes, 7),
    padNum(input.partyVotes, 7),
    padNum(0, 7),
    padNum(0, 7),
    input.official === false ? 'N' : 'S',
  ].join('');

const makePartyLine = (input: {
  province: string;
  town: string;
  district: string;
  section: string;
  mesa: string;
  partyCode: string;
  votes: number;
}) =>
  [
    '02',
    '2026',
    '11',
    '1',
    '12',
    input.province,
    input.town,
    input.district,
    padText(input.section, 4),
    input.mesa,
    padText(input.partyCode, 6),
    padNum(input.votes, 7),
  ].join('');

const catalog: PartyRef[] = [
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', aliases: ['PP'] },
  { id: 'psoe', acronym: 'PSOE', name: 'Partido Socialista Obrero Español', aliases: ['PSOE', 'PSC'] },
  { id: 'vox', acronym: 'VOX', name: 'Vox', aliases: ['VOX'] },
];

describe('results_mesas (Infoelectoral fixed-width parser)', () => {
  it('parses 03, 09, and 10 DAT files, filters CERA, and aggregates mesas by CUSEC', () => {
    const candidaturas = [
      makeCandidaturaLine('000001', 'PP', 'PARTIDO POPULAR'),
      makeCandidaturaLine('000002', 'PSOE', 'PARTIDO SOCIALISTA OBRERO ESPAÑOL'),
      makeCandidaturaLine('000003', 'PACMA', 'PARTIDO ANIMALISTA'),
    ].join('\r\n');

    const mesasCommon = [
      // Madrid, district 01, section 001, mesas A and B
      makeCommonLine({ province: '28', town: '079', district: '01', section: '001 ', mesa: 'A', census: 600, blank: 5, nullVotes: 3, partyVotes: 450 }),
      makeCommonLine({ province: '28', town: '079', district: '01', section: '001 ', mesa: 'B', census: 550, blank: 4, nullVotes: 2, partyVotes: 400 }),
      // Madrid, district 01, section 002, single mesa U
      makeCommonLine({ province: '28', town: '079', district: '01', section: '002 ', mesa: 'U', census: 400, blank: 2, nullVotes: 1, partyVotes: 300 }),
      // CERA row (municipality 999) — must be skipped
      makeCommonLine({ province: '28', town: '999', district: '09', section: '0000', mesa: 'U', census: 50000, blank: 100, nullVotes: 50, partyVotes: 10000 }),
    ].join('\r\n');

    const mesasParties = [
      makePartyLine({ province: '28', town: '079', district: '01', section: '001 ', mesa: 'A', partyCode: '000001', votes: 250 }),
      makePartyLine({ province: '28', town: '079', district: '01', section: '001 ', mesa: 'A', partyCode: '000002', votes: 180 }),
      makePartyLine({ province: '28', town: '079', district: '01', section: '001 ', mesa: 'A', partyCode: '000003', votes: 20 }),
      makePartyLine({ province: '28', town: '079', district: '01', section: '001 ', mesa: 'B', partyCode: '000001', votes: 210 }),
      makePartyLine({ province: '28', town: '079', district: '01', section: '001 ', mesa: 'B', partyCode: '000002', votes: 190 }),
      makePartyLine({ province: '28', town: '079', district: '01', section: '002 ', mesa: 'U', partyCode: '000002', votes: 200 }),
      makePartyLine({ province: '28', town: '079', district: '01', section: '002 ', mesa: 'U', partyCode: '000001', votes: 100 }),
      makePartyLine({ province: '28', town: '999', district: '09', section: '0000', mesa: 'U', partyCode: '000001', votes: 5000 }),
    ].join('\r\n');

    expect(parseCandidaturasDat(candidaturas).size).toBe(3);
    expect(parseMesasCommonDat(mesasCommon)).toHaveLength(3);
    expect(parseMesasPartiesDat(mesasParties)).toHaveLength(7);

    const feeds = buildSectionFeedsFromDat(
      { candidaturas, mesasCommon, mesasParties },
      { catalog, kind: 'definitivo', updatedAt: '2026-12-20T12:00:00Z' },
    );

    expect(feeds.size).toBe(1);
    const madrid = feeds.get('28079')!;
    expect(madrid.format).toBe(SECTIONS_FORMAT);
    expect(madrid.municipality).toBe('28079');
    expect(madrid.areas).toHaveLength(2);

    const sec1 = madrid.areas[0];
    expect(sec1.code).toBe('2807901001');
    expect(sec1.district).toBe('2807901');
    expect(sec1.census).toBe(1150);
    expect(sec1.blank).toBe(9);
    expect(sec1.null).toBe(5);
    expect(sec1.voters).toBe(864);
    expect(sec1.parties.map((p) => [p.id, p.votes])).toEqual([
      ['pp', 460],
      ['psoe', 370],
      ['x-pacma', 20],
    ]);
    expect(sec1.mesas.map((m) => m.code)).toEqual(['A', 'B']);
    expect(sec1.mesas[0].parties[0]).toEqual({ id: 'pp', acronym: 'PP', votes: 250 });

    const sec2 = madrid.areas[1];
    expect(sec2.code).toBe('2807901002');
    expect(sec2.parties[0]).toMatchObject({ id: 'psoe', votes: 200 });
    expect(sec2.mesas).toHaveLength(1);
  });

  it('respects minSections when filtering single-section municipalities', () => {
    const candidaturas = makeCandidaturaLine('000001', 'PP', 'PARTIDO POPULAR');
    const mesasCommon = makeCommonLine({ province: '28', town: '001', district: '01', section: '001 ', mesa: 'U', census: 100, blank: 1, nullVotes: 0, partyVotes: 80 });
    const mesasParties = makePartyLine({ province: '28', town: '001', district: '01', section: '001 ', mesa: 'U', partyCode: '000001', votes: 80 });

    const feeds = buildSectionFeedsFromDat({ candidaturas, mesasCommon, mesasParties }, { catalog, minSections: 2 });
    expect(feeds.size).toBe(0);
  });
});
