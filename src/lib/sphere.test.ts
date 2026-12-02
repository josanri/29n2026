import type { APIContext, APIRoute } from 'astro';
import { describe, expect, it } from 'vitest';
import { getGeneralElection, HISTORICAL_ELECTION_IDS, isGeneralElection, type GeneralElectionId } from './general-election';
import { GET as get2026 } from '../pages/2026/generales/halftone-sphere.svg';
import { GET as get2023 } from '../pages/2023/generales/halftone-sphere.svg';
import { GET as get2019 } from '../pages/2019/generales/halftone-sphere.svg';
import { GET as get201911 } from '../pages/repeticiones/2019/generales/halftone-sphere.svg';
import { GET as get2016 } from '../pages/repeticiones/2016/generales/halftone-sphere.svg';
import { GET as get2015 } from '../pages/2015/generales/halftone-sphere.svg';

type ProgramElectionId =
  | '2026/generales'
  | '2023/generales'
  | '2019/generales'
  | 'repeticiones/2019/generales'
  | 'repeticiones/2016/generales'
  | '2015/generales';

const SPHERE_ROUTES: Record<ProgramElectionId, APIRoute> = {
  '2026/generales': get2026,
  '2023/generales': get2023,
  '2019/generales': get2019,
  'repeticiones/2019/generales': get201911,
  'repeticiones/2016/generales': get2016,
  '2015/generales': get2015,
};

const PROGRAM_ELECTION_IDS = Object.keys(SPHERE_ROUTES) as ProgramElectionId[];
const ALL_GENERAL_IDS: GeneralElectionId[] = ['2026/generales', '2023/generales', ...HISTORICAL_ELECTION_IDS];

describe('halftone sphere SVG per election', () => {
  it.each(PROGRAM_ELECTION_IDS)('%s renders one dot per measure', async (id) => {
    const response = await SPHERE_ROUTES[id]({} as APIContext);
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

  it('pre-2015 elections have no 2026 programs attached', () => {
    expect(getGeneralElection('1977/generales').programs).toEqual([]);
    expect(getGeneralElection('2011/generales').programs).toEqual([]);
  });
});
