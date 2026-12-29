import type { APIContext } from 'astro';
import { describe, expect, it } from 'vitest';
import { getGeneralElection, HISTORICAL_ELECTION_IDS, isGeneralElection, type GeneralElectionId } from './general-election';
import { GET as get2026 } from '../pages/2026/generales/halftone-sphere.svg';
import { GET as get2023 } from '../pages/2023/generales/halftone-sphere.svg';
import { GET as getHistorical } from '../pages/[...election]/generales/halftone-sphere.svg';

const ALL_GENERAL_IDS: GeneralElectionId[] = ['2026/generales', '2023/generales', ...HISTORICAL_ELECTION_IDS];

async function fetchSphere(id: GeneralElectionId): Promise<Response> {
  if (id === '2026/generales') return get2026({} as APIContext);
  if (id === '2023/generales') return get2023({} as APIContext);
  return getHistorical({
    params: { election: id.replace(/\/generales$/, '') },
    props: { electionId: id },
  } as unknown as APIContext);
}

describe('halftone sphere SVG per election', () => {
  it.each(ALL_GENERAL_IDS)('%s renders one dot per measure', async (id) => {
    const response = await fetchSphere(id);
    const svg = await response.text();
    const dotCount = (svg.match(/h0/g) ?? []).length;
    const expected = getGeneralElection(id).sphere.total;
    expect(expected).toBeGreaterThan(0);
    expect(dotCount).toBe(expected);
  });
});

describe('general election contexts', () => {
  it.each(ALL_GENERAL_IDS)('%s resolves to its own election instead of falling back to 2026', (id) => {
    expect(isGeneralElection(id)).toBe(true);
    const ctx = getGeneralElection(id);
    expect(ctx.id).toBe(id);
    expect(ctx.election.id).toBe(id);
  });

  it('an election only has the programs of its own folder', () => {
    expect(getGeneralElection('1977/generales').programs.map((program) => program.id)).toEqual(['aet-alicante', 'pp', 'asdci', 'fdi', 'fut', 'pce', 'pcg', 'psc', 'psde', 'psoe', 'psoe-h', 'en-bloc', 'rse', 'ucd']);
    expect(getGeneralElection('1979/generales').programs.map((program) => program.id)).toEqual(['pp', 'mcc-oec', 'mcpv-oec', 'pce', 'psoe', 'pta', 'ptc', 'ucd']);
    expect(getGeneralElection('1982/generales').programs.map((program) => program.id)).toEqual(['pp', 'pce', 'psoe']);
    expect(getGeneralElection('1986/generales').programs.map((program) => program.id)).toEqual(['pp', 'iu', 'pcc', 'psoe']);
    expect(getGeneralElection('1989/generales').programs.map((program) => program.id)).toEqual(['cds', 'erc', 'iu', 'pp', 'psoe']);
    expect(getGeneralElection('1993/generales').programs.map((program) => program.id)).toEqual(['erc', 'iu', 'pp', 'psoe']);
    expect(getGeneralElection('1996/generales').programs.map((program) => program.id)).toEqual(['bng', 'erc', 'iu', 'pp', 'psoe']);
    expect(getGeneralElection('2000/generales').programs.map((program) => program.id)).toEqual(['bng', 'ciu', 'pnv', 'erc', 'iu', 'pp', 'psc', 'psoe']);
    expect(getGeneralElection('2004/generales').programs.map((program) => program.id)).toEqual(['bng', 'cc', 'ciu', 'ea', 'pnv', 'erc', 'iu', 'pp', 'psc', 'psoe']);
    expect(getGeneralElection('2008/generales').programs.map((program) => program.id)).toEqual(['bloc-ev', 'bng', 'cc', 'ciu', 'cs', 'ea', 'pnv', 'erc', 'iu', 'pp', 'psc', 'psoe', 'pum-j', 'upyd']);
    expect(getGeneralElection('2011/generales').programs.map((program) => program.id)).toEqual(['anticapitalistas', 'bng', 'cc-nc', 'ciu', 'pnv', 'equo', 'erc', 'fac', 'gbai', 'hd', 'icv-euia', 'iu', 'pacma', 'ph', 'pirata-cat', 'pp', 'psc', 'psoe', 'pum-j', 'uce', 'upyd']);
  });

  it('attributes the 1977 historical PSOE program to its author and the coalition results to its list', () => {
    const ctx = getGeneralElection('1977/generales');
    const coalition = ctx.getProgram('asdci');
    const historical = ctx.getProgram('psoe-h');
    const list = ctx.relations.jointListMembers(coalition);

    expect(list?.ownList).toBe(true);
    expect(list?.members.map((program) => program.id)).toEqual(['psoe-h', 'psde']);
    expect(coalition.hasProgram).toBe(false);
    expect(historical.measures.map((measure) => measure.number)).toEqual(Array.from({ length: 59 }, (_, index) => index + 2));
    expect(ctx.partyResults(coalition)?.votes).toBeGreaterThan(0);
    expect(ctx.partyResults(historical)).toBeNull();
  });

  it('makes all 50 numbered proposals of the 1982 PCE document available', () => {
    const ctx = getGeneralElection('1982/generales');
    expect(ctx.getProgram('pce')).toMatchObject({
      hasDocument: true,
      hasProgram: true,
      acknowledgement: expect.stringContaining('Archivo Histórico de CCOO de Andalucía'),
      pageCount: 50,
    });
    expect(ctx.publishedPrograms.map((program) => program.id)).toEqual(['pp', 'pce', 'psoe']);
    expect(ctx.getProgram('pce').measures.map((measure) => measure.number)).toEqual(
      Array.from({ length: 50 }, (_, index) => index + 1),
    );
  });
});
