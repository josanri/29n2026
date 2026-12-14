import { describe, expect, it } from 'vitest';
import { allUnifiedParties, unifiedPartyById } from './all-parties';

describe('allUnifiedParties', () => {
  it('distinguishes Partido Proverista from AP-PDP and the later Partido Popular', () => {
    const at1982 = (id: string) =>
      unifiedPartyById(id)?.appearances.find((a) => a.kind === 'generales' && a.year === 1982);
    // «PP» in the results of 1982 is the Partido Proverista (`src/data/identidades-partidos.json`): its 168 votes
    // are not the votes of AP-PDP. The rule itself is tested in `party-identity.test.ts`.
    expect(at1982('pp')?.seats).toBe(107);
    expect(at1982('pp')?.votes).toBe(5548107);
    expect(unifiedPartyById('pp')?.appearances.some((a) => a.kind === 'generales' && a.year === 1989)).toBe(true);
  });
  it('merges PDeCAT-E-CiU (2023 results) with its program `pdecat-espai-ciu`', () => {
    const pdecat = unifiedPartyById('pdecat-espai-ciu');
    expect(pdecat).toBeDefined();
    expect(allUnifiedParties().parties.filter((p) => p.acronym.toUpperCase().startsWith('PDECAT'))).toHaveLength(1);
  });

  it('merges SALF (2026 general) and AGRUPACIÓN DE ELECTORES "SE ACABÓ LA FIESTA" (2024 European)', () => {
    const { parties } = allUnifiedParties();
    const salf = unifiedPartyById('salf');

    expect(salf).toBeDefined();
    expect(salf!.acronym).toBe('SALF');
    expect(salf!.kinds).toContain('generales');
    expect(salf!.kinds).toContain('europeas');
    expect(salf!.appearances.some((a) => a.kind === 'europeas' && a.year === 2024 && a.seats === 3)).toBe(true);
    expect(salf!.appearances.some((a) => a.kind === 'generales' && a.year === 2026)).toBe(true);

    const duplicates = parties.filter(
      (p) => p.id !== 'salf' && `${p.id} ${p.acronym} ${p.name}`.toUpperCase().includes('FIESTA'),
    );
    expect(duplicates).toHaveLength(0);
  });

  it('merges ESQUERRA, ESQUERRA-AM, and ERFN into ERC', () => {
    const erc = unifiedPartyById('erc');
    expect(erc).toBeDefined();
    expect(erc!.acronym).toBe('ERC');
    expect(erc!.appearances.some((a) => a.kind === 'generales' && a.year === 1979 && a.seats === 1)).toBe(true);
    expect(erc!.appearances.some((a) => a.kind === 'generales' && a.year === 2008 && a.seats === 3)).toBe(true);
    expect(erc!.appearances.some((a) => a.kind === 'generales' && a.year === 2011 && a.seats === 3)).toBe(true);
    expect(erc!.appearances.some((a) => a.kind === 'municipales' && a.year === 2007)).toBe(true);
    expect(erc!.appearances.some((a) => a.kind === 'municipales' && a.year === 2011)).toBe(true);

    expect(unifiedPartyById('esquerra')).toBeUndefined();
    expect(unifiedPartyById('esquerra-am')).toBeUndefined();
    expect(unifiedPartyById('erfn')).toBeUndefined();
  });

  it('merges renamed and equivalent parties across elections', () => {
    // Geroa Bai (gbai + geroa-bai)
    const gbai = unifiedPartyById('gbai');
    expect(gbai).toBeDefined();
    expect(unifiedPartyById('geroa-bai')).toBe(gbai);
    expect(gbai!.years).toContain(2011);
    expect(gbai!.years).toContain(2026);

    // UPN + Navarra Suma
    const upn = unifiedPartyById('upn');
    expect(upn).toBeDefined();
    expect(unifiedPartyById('navarra-suma')).toBe(upn);
    expect(upn!.appearances.some((a) => a.kind === 'generales' && a.year === 2019 && a.historyEntry)).toBe(true);

    // Ahora Repúblicas (2019 + 2024 European)
    const ar = unifiedPartyById('ahora-republicas');
    expect(ar).toBeDefined();
    expect(ar!.appearances.filter((a) => a.kind === 'europeas')).toHaveLength(2);

    // Escaños en Blanco (eb + escanos-en-blanco)
    const eb = unifiedPartyById('escanos-en-blanco');
    expect(eb).toBeDefined();
    expect(unifiedPartyById('eb')).toBe(eb);
    expect(eb!.kinds).toContain('europeas');
    expect(eb!.years).toContain(2026);

    // Por un Mundo Más Justo (pum-j + mundo-mas-justo)
    const mmj = unifiedPartyById('mundo-mas-justo');
    expect(mmj).toBeDefined();
    expect(unifiedPartyById('pum-j')).toBe(mmj);
    expect(mmj!.years).toContain(2019);
    expect(mmj!.years).toContain(2026);

    // FE de las JONS (fe-de-las-jons + fe-jons)
    const fe = unifiedPartyById('fe-jons');
    expect(fe).toBeDefined();
    expect(unifiedPartyById('fe-de-las-jons')).toBe(fe);

    // Nueva Canarias (nca + nc-bc + NC-FA/NC-FAC)
    const nc = unifiedPartyById('nc');
    expect(nc).toBeDefined();
    expect(unifiedPartyById('nca')).toBe(nc);
    expect(unifiedPartyById('nc-bc')).toBe(nc);
    expect(nc!.kinds).toContain('cabildos');

    // Andecha Astur, Convergents, Por Ávila, FIA
    expect(unifiedPartyById('andecha')).toBe(unifiedPartyById('andecha-astur'));
    expect(unifiedPartyById('cnv')).toBe(unifiedPartyById('convergents'));
    expect(unifiedPartyById('xav')).toBe(unifiedPartyById('por-avila'));
    expect(unifiedPartyById('independientes-fia')).toBe(unifiedPartyById('fia'));

    // Canonical metadata wins over regional alias on same election date (PSOE vs PSC)
    const psoe = unifiedPartyById('psoe');
    expect(psoe).toBeDefined();
    expect(psoe!.acronym).toBe('PSOE');
  });

  it('separates Falange Auténtica (FA before 2026) from Frente Amplio (FA 2026)', () => {
    const frenteAmplio = unifiedPartyById('fa');
    const falangeAutentica = unifiedPartyById('falange-autentica');

    expect(frenteAmplio).toBeDefined();
    expect(frenteAmplio!.name).toBe('Frente Amplio');
    expect(frenteAmplio!.years.every((y) => y >= 2026)).toBe(true);

    expect(falangeAutentica).toBeDefined();
    expect(falangeAutentica!.acronym).toBe('FA');
    expect(falangeAutentica!.name).toBe('Falange Auténtica');
    expect(falangeAutentica!.appearances.some((a) => a.kind === 'europeas' && a.year === 2004)).toBe(true);
    expect(falangeAutentica!.appearances.some((a) => a.kind === 'europeas' && a.year === 2009)).toBe(true);
  });

  it('assigns non-placeholder colors to all seat-winning parties', () => {
    const { parties } = allUnifiedParties();
    const placeholders = new Set(['#525252', '#8c8c8c', '#808080', '#6b7280', '']);
    const missing = parties.filter((p) => p.hasSeats && placeholders.has((p.color || '').toLowerCase()));
    expect(missing.map((p) => p.id)).toEqual([]);
  });
});
