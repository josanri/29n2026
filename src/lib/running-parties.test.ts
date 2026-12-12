import { describe, expect, it } from 'vitest';
import { getGeneralElection, HISTORICAL_ELECTION_IDS, type GeneralElectionId } from './general-election';
import { elections } from './elections';
import { resultsPartyCount } from './running-parties';
import { findPartyHistory } from './party-history';

const ALL_GENERAL_IDS: GeneralElectionId[] = ['2026/generales', '2023/generales', ...HISTORICAL_ELECTION_IDS];

// «Se presentan N partidos y M tienen programa analizado»: N counts every candidacy, not only the analysed programs.
describe('parties that ran in each general election', () => {
  for (const id of ALL_GENERAL_IDS) {
    it(`${id}: counts every party of the results and every program`, () => {
      const ctx = getGeneralElection(id);
      expect(ctx.partiesRunning).toBeGreaterThanOrEqual(resultsPartyCount(id));
      expect(ctx.partiesRunning).toBeGreaterThanOrEqual(ctx.programs.length);
      expect(ctx.partiesRunning).toBeGreaterThanOrEqual(ctx.publishedPrograms.length);
      if (ctx.programs.length > 0) expect(ctx.partiesRunning).toBeGreaterThan(0);
    });
  }

  it('20D 2015: 53 parties ran, not only those with a program', () => {
    const ctx = getGeneralElection('2015/generales');
    expect(ctx.publishedPrograms.map((program) => program.id)).toEqual(expect.arrayContaining(['eb', 'podemos', 'pp', 'psoe']));
    expect(ctx.partiesRunning).toBe(53);
  });

  // The menu and the party lists read `programs`: every party of the results needs a program file, empty or not.
  it('the program lists of the past elections match the parties of the results', () => {
    const ids = ['2015/generales', 'repeticiones/2016/generales', '2019/generales', 'repeticiones/2019/generales', '2023/generales'] as const;
    for (const id of ids) {
      // A program that ran inside a coalition (IU in Unidas Podemos) has no results of its own: it links to them in `resultados`.
      const programs = getGeneralElection(id).programs;
      const own = programs.filter((program) => program.resultsIds.length === 0).length;
      expect(own, id).toBeLessThanOrEqual(resultsPartyCount(id));
      expect(programs.length, id).toBeGreaterThanOrEqual(resultsPartyCount(id));
    }
  });

  // 20D 2015 cut the acronyms of the results («RECORTES CE»): the programs that keep the id of 26J list it in `resultados`.
  it('20D 2015: every party finds its results and its history', () => {
    const ctx = getGeneralElection('2015/generales');
    for (const program of ctx.programs) {
      expect(ctx.partyResults(program), program.id).not.toBeNull();
      expect(findPartyHistory(program.id)?.ranIn['2015/generales'], program.id).toBeTruthy();
    }
    expect(findPartyHistory('recortes-cero')?.entries.map((entry) => entry.ctx.election.shortName)).toContain('26J');
  });

  it('the summary of the main page uses the same count', () => {
    for (const id of ALL_GENERAL_IDS) {
      const summary = elections.find((election) => election.id === id);
      expect(summary?.parties, id).toBe(getGeneralElection(id).partiesRunning);
    }
  });
});
