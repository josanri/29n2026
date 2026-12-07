import { describe, expect, it } from 'vitest';
import { DESCRIPTION_MAX, electionPageTitle, fitDescription, fitTitle, sentenceCase } from './seo';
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
  const at = (id: string, longDate: string) => ({ id, longDate });

  it('adds only the year of an old general election', () => {
    expect(electionPageTitle('Categorías', at('2015/generales', '20 de diciembre de 2015'))).toBe('Categorías · 2015');
    expect(electionPageTitle('Categorías', at('repeticiones/2016/generales', '26 de junio de 2016'))).toBe('Categorías · 2016');
  });

  it('names the month in 2019, which had two general elections', () => {
    expect(electionPageTitle('Debates', at('2019/generales', '28 de abril de 2019'))).toBe('Debates · abril 2019');
    expect(electionPageTitle('Debates', at('repeticiones/2019/generales', '10 de noviembre de 2019'))).toBe('Debates · noviembre 2019');
  });

  it('adds nothing to the current election', () => {
    expect(electionPageTitle('Debates', at('2026/generales', '29 de noviembre de 2026'))).toBe('Debates');
  });

  it('takes the shorter title of the list when the long one does not fit', () => {
    const names = ['España Vaciada - Partido Castellano - Tierra Comunera (EV-PCAS-TC): medidas', 'EV-PCAS-TC: medidas'];
    expect(electionPageTitle(names, at('2023/generales', '23 de julio de 2023'))).toBe('EV-PCAS-TC: medidas · 2023');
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
