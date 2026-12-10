import type { APIContext, APIRoute } from 'astro';
import { describe, expect, it } from 'vitest';
import { getGeneralElection, HISTORICAL_ELECTION_IDS, isGeneralElection, type GeneralElectionId } from './general-election';
import { GET as get2026 } from '../pages/2026/generales/halftone-sphere.svg';
import { GET as get2023 } from '../pages/2023/generales/halftone-sphere.svg';
import { GET as get2019 } from '../pages/2019/generales/halftone-sphere.svg';
import { GET as get201911 } from '../pages/repeticiones/2019/generales/halftone-sphere.svg';
import { GET as get2016 } from '../pages/repeticiones/2016/generales/halftone-sphere.svg';
import { GET as get2015 } from '../pages/2015/generales/halftone-sphere.svg';
import { GET as get2011 } from '../pages/2011/generales/halftone-sphere.svg';
import { GET as get2008 } from '../pages/2008/generales/halftone-sphere.svg';
import { GET as get2004 } from '../pages/2004/generales/halftone-sphere.svg';
import { GET as get2000 } from '../pages/2000/generales/halftone-sphere.svg';
import { GET as get1996 } from '../pages/1996/generales/halftone-sphere.svg';
import { GET as get1993 } from '../pages/1993/generales/halftone-sphere.svg';
import { GET as get1989 } from '../pages/1989/generales/halftone-sphere.svg';
import { GET as get1986 } from '../pages/1986/generales/halftone-sphere.svg';
import { GET as get1982 } from '../pages/1982/generales/halftone-sphere.svg';
import { GET as get1979 } from '../pages/1979/generales/halftone-sphere.svg';
import { GET as get1977 } from '../pages/1977/generales/halftone-sphere.svg';

const SPHERE_ROUTES: Record<GeneralElectionId, APIRoute> = {
  '2026/generales': get2026,
  '2023/generales': get2023,
  '2019/generales': get2019,
  'repeticiones/2019/generales': get201911,
  'repeticiones/2016/generales': get2016,
  '2015/generales': get2015,
  '2011/generales': get2011,
  '2008/generales': get2008,
  '2004/generales': get2004,
  '2000/generales': get2000,
  '1996/generales': get1996,
  '1993/generales': get1993,
  '1989/generales': get1989,
  '1986/generales': get1986,
  '1982/generales': get1982,
  '1979/generales': get1979,
  '1977/generales': get1977,
};

const ALL_GENERAL_IDS: GeneralElectionId[] = ['2026/generales', '2023/generales', ...HISTORICAL_ELECTION_IDS];

describe('halftone sphere SVG per election', () => {
  it.each(ALL_GENERAL_IDS)('%s renders one dot per measure', async (id) => {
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

  it('an election only has the programs of its own folder', () => {
    expect(getGeneralElection('1977/generales').programs.map((program) => program.id)).toEqual(['pp', 'pce', 'psoe']);
    expect(getGeneralElection('1979/generales').programs.map((program) => program.id)).toEqual(['pp', 'pce', 'psoe']);
    expect(getGeneralElection('1982/generales').programs.map((program) => program.id)).toEqual(['pp', 'psoe']);
    expect(getGeneralElection('1986/generales').programs.map((program) => program.id)).toEqual(['pp', 'iu', 'psoe']);
    expect(getGeneralElection('1989/generales').programs.map((program) => program.id)).toEqual(['iu', 'pp', 'psoe']);
    expect(getGeneralElection('1993/generales').programs.map((program) => program.id)).toEqual(['iu', 'pp', 'psoe']);
    expect(getGeneralElection('1996/generales').programs.map((program) => program.id)).toEqual(['iu', 'pp', 'psoe']);
    expect(getGeneralElection('2000/generales').programs.map((program) => program.id)).toEqual(['bng', 'iu', 'pp', 'psoe']);
    expect(getGeneralElection('2004/generales').programs.map((program) => program.id)).toEqual(['bng', 'iu', 'pp', 'psoe']);
    expect(getGeneralElection('2008/generales').programs.map((program) => program.id)).toEqual(['bng', 'iu', 'pp', 'psoe', 'upyd']);
    expect(getGeneralElection('2011/generales').programs.map((program) => program.id)).toEqual(['iu', 'pacma', 'pp', 'psoe', 'upyd']);
  });
});
