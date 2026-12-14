import { describe, expect, it } from 'vitest';
import { DESCRIPTION_MAX, electionPageTitle, electionTag, fitDescription, fitTitle, sentenceCase } from './seo';
import { TITLE_MAX } from './site';

describe('fitTitle', () => {
  it('takes the first title that fits with its suffix', () => {
    expect(fitTitle(['a'.repeat(70), 'Corto'], ' · 2015')).toBe('Corto · 2015');
    expect(fitTitle(['Cabe entero'], ' · 2015')).toBe('Cabe entero · 2015');
  });

  it('cuts the last title at a word, with «…», and keeps the suffix', () => {
    const title = fitTitle(['Una política económica al servicio de la ciudadanía y de un crecimiento justo y sostenible'], ' · 2023');
    expect(title.length).toBeLessThanOrEqual(TITLE_MAX);
    expect(title).toMatch(/\S… · 2023$/);
  });
});

describe('electionPageTitle', () => {
  const at = (shortName: string, year: number) => ({ shortName, year });

  it('ends with the short name and the year of the election', () => {
    expect(electionPageTitle('Debates electorales', at('20D', 2015))).toBe('Debates electorales · 20D 2015');
    expect(electionPageTitle('Debates electorales', at('26J', 2016))).toBe('Debates electorales · 26J 2016');
  });

  it('tells apart the two general elections of 2019', () => {
    expect(electionPageTitle('Debates', at('28A', 2019))).not.toBe(electionPageTitle('Debates', at('10N', 2019)));
  });

  it('names the current election too', () => {
    expect(electionPageTitle('Debates electorales', at('29N', 2026))).toBe('Debates electorales · 29N 2026');
  });

  it('takes the shorter title of the list when the long one does not fit', () => {
    const names = ['España Vaciada - Partido Castellano - Tierra Comunera (EV-PCAS-TC): medidas', 'EV-PCAS-TC: medidas'];
    expect(electionPageTitle(names, at('23J', 2023))).toBe('EV-PCAS-TC: medidas · 23J 2023');
  });
});

describe('electionTitleTag', () => {
  it('names a European or a municipal election, which can be on the same day', () => {
    const europeas = { shortName: '26M', year: 2019, kind: 'europeas' as const };
    const municipales = { shortName: '26M', year: 2019, kind: 'municipales' as const };
    expect(electionPageTitle('EAJ-PNV: programa electoral', europeas)).toBe('EAJ-PNV: programa electoral · Europeas 26M 2019');
    expect(electionPageTitle('EAJ-PNV: programa electoral', municipales)).not.toBe(electionPageTitle('EAJ-PNV: programa electoral', europeas));
    expect(electionPageTitle('Debates', { shortName: '29N', year: 2026, kind: 'generales' })).toBe('Debates · 29N 2026');
  });
});

describe('electionTag', () => {
  it('joins the short name and the year', () => {
    expect(electionTag({ shortName: '29N', year: 2026 })).toBe('29N 2026');
  });
});

describe('fitDescription', () => {
  it('keeps a description under the limit', () => {
    expect(fitDescription(['x '.repeat(120)]).length).toBeLessThanOrEqual(DESCRIPTION_MAX);
  });
});

describe('sentenceCase', () => {
  it('writes a title in capital letters with only the first letter in capital', () => {
    expect(sentenceCase('DEMOCRACIA E SOBERANÍA DIXITAL')).toBe('Democracia e soberanía dixital');
    expect(sentenceCase('Movilidad')).toBe('Movilidad');
  });
});
