import { describe, expect, it, vi } from 'vitest';
import { pollingStationCoverage, townsWithStations } from './hub-stations';
import { SECTIONS_FORMAT, type SectionFeed } from './results_mesas';

const feed = {
  format: SECTIONS_FORMAT,
  municipality: '28079',
  kind: 'definitivo',
  areas: [{ mesas: [{ code: 'A', voters: 32, parties: [{ acronym: 'A', votes: 32 }] }] }],
} as SectionFeed;

describe('reclamo del 29N por mesa', () => {
  it('solo publica los municipios con mesas disponibles y evita duplicados', () => {
    const load = vi.fn(() => feed);
    expect(townsWithStations(['28079', '28079', '08', '../', 3, null, '29067'], load)).toEqual(['28079']);
    expect(load).toHaveBeenCalledTimes(2);
    expect(townsWithStations(['28079'], () => ({ ...feed, kind: 'provisional' }))).toEqual(['28079']);
  });

  it('descarta simulacros, ficheros ausentes, vacíos o de otro formato', () => {
    for (const data of [null, { ...feed, kind: 'simulacion' }, { ...feed, areas: [] },
      { ...feed, areas: [{ mesas: [] }] }, { ...feed, format: 'otro' }]) {
      expect(townsWithStations(['28079'], () => data as SectionFeed | null)).toEqual([]);
    }
    expect(pollingStationCoverage('sin-datos', { sectionIndexUrl: '/indice.json', sectionFeedUrl: '/secciones-{municipio}.json' })).toBeNull();
  });

  it('reconoce el mapa publicado de la convocatoria configurada, no los de otras elecciones', () => {
    expect(pollingStationCoverage('2023/generales', { mesaMap: { congreso: '02202307' } })).toBe('map');
    expect(pollingStationCoverage('sin-datos', { mesaMap: { congreso: '02000000' } })).toBeNull();
  });
});
