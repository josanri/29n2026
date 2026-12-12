import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { electionsIndexData, legislaturesIndexData } from './agent-archive';
import {
  archiveResults,
  congressResults,
  deputiesOfVote,
  matchElections,
  senateResults,
  type CongressFeed,
  type SenateFeed,
} from './webmcp/archive-tools';

const SITE = new URL('https://electosfera.es');
const publicJson = <T>(path: string): T => JSON.parse(readFileSync(join(process.cwd(), 'public', path), 'utf8')) as T;

describe('electionsIndexData', () => {
  const { elecciones } = electionsIndexData(SITE);

  it('lists the general elections with their chambers, the repeats and the regional elections', () => {
    const general2023 = elecciones.find((entry) => entry.id === '2023/generales');
    expect(general2023?.datos.congreso?.url).toBe('https://electosfera.es/2023/generales/resultados/datos/espana.json');
    expect(general2023?.datos.senado?.formato).toBe('senado');
    expect(elecciones.find((entry) => entry.id === '1977/generales')?.datos.senado).toBeUndefined();
    expect(elecciones.some((entry) => entry.id === 'repeticiones/2019/generales')).toBe(true);
    expect(elecciones.some((entry) => entry.id === '2026/generales')).toBe(true);
    const andalucia = elecciones.find((entry) => entry.id === '2026/autonomicas/andalucia');
    expect(andalucia?.comunidad).toBe('Andalucía');
    expect(andalucia?.licencia).toContain('creativecommons.org');
  });

  it('keeps the ids unique, so that an exact id always finds one election', () => {
    const ids = elecciones.map((entry) => entry.id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it('matchElections finds by exact id, by words, and asks for more when a year has two general elections', () => {
    expect(matchElections(elecciones, '2023/generales')).toHaveLength(1);
    expect(matchElections(elecciones, 'andalucia 2022').map((entry) => entry.id)).toEqual(['2022/autonomicas/andalucia']);
    expect(matchElections(elecciones, '2019', 'generales')).toHaveLength(2);
    expect(matchElections(elecciones, '2023', 'generales')).toHaveLength(1);
  });
});

describe('legislaturesIndexData', () => {
  const { legislaturas } = legislaturesIndexData(SITE);

  it('puts the newest legislature first and separates the data by party from the totals', () => {
    expect(legislaturas[0].id).toBe('xv');
    expect(legislaturas[0].detalle).toBe('por-partido');
    expect(legislaturas[0].datos[0].diputados).toMatch(/-diputados\.json$/);
    const first = legislaturas.find((legislature) => legislature.id === 'i');
    expect(first?.detalle).toBe('totales');
    expect(first?.diario).toContain('{n}');
    expect(first?.datos.every((year) => year.diputados === null)).toBe(true);
  });
});

describe('results of one election', () => {
  it('congressResults adds the provinces up to 350 seats and keeps one province apart', () => {
    const feed = publicJson<CongressFeed>('2023/generales/resultados/datos/espana.json');
    const spain = congressResults(feed, null);
    expect(spain.escanosEnJuego).toBe(350);
    expect(spain.partidos.reduce((sum, party) => sum + (party.escanos ?? 0), 0)).toBe(350);
    expect(spain.partidos[0]).toMatchObject({ id: 'pp', escanos: 137 });
    const teruel = congressResults(feed, { codigo: '44', nombre: 'Teruel', comunidad: '' });
    expect(teruel.escanosEnJuego).toBe(3);
  });

  it('senateResults counts the elected senators of each party, and lists the candidates of one province', () => {
    const feed = publicJson<SenateFeed>('2023/generales/resultados/datos/senado.json');
    const spain = senateResults(feed, null);
    expect(spain.partidos.reduce((sum, party) => sum + (party.escanos ?? 0), 0)).toBe(spain.escanosEnJuego);
    expect(spain.escanosEnJuego).toBe(208);
    const madrid = senateResults(feed, { codigo: '28', nombre: 'Madrid', comunidad: '' });
    expect(madrid.circunscripciones?.[0].candidatos.filter((candidate) => candidate.electo)).toHaveLength(4);
  });

  it('archiveResults reads the referendum, European and island council summaries', () => {
    const referendum = archiveResults('referendum', publicJson('archivo/referendum/200502/resumen.json'), undefined);
    expect(referendum).toMatchObject({ si: 10804745, porcentajeSi: 76.72 });
    const europeasAlava = archiveResults('archivo', publicJson('archivo/europeas/202406/resumen.json'), 'Álava') as { provincia: string };
    expect(europeasAlava.provincia).toContain('Álava');
    expect(() => archiveResults('archivo', publicJson('archivo/municipales/202305/resumen.json'), 'Teruel')).toThrow(/sin «provincia»/);
    const grandCanary = archiveResults('cabildos', publicJson('archivo/cabildos/202305/resumen.json'), 'Gran Canaria') as { isla: string };
    expect(grandCanary.isla).toBe('Gran Canaria');
  });
});

describe('deputiesOfVote', () => {
  it('gives the vote, the group and the party of each deputy of the vote, and skips who was not a deputy', () => {
    const file = {
      ids: ['v1', 'v2'],
      diputados: [
        { n: 'Uno, Ana', c: 'Madrid', t: [[0, 'GP', 'pp', '1'], [1, 'GMx', 'otros', '2']] as [number, string, string, string][] },
        { n: 'Dos, Juan', t: [[0, 'GS', 'psoe', '3']] as [number, string, string, string][] },
      ],
      votos: ['SN', 'A.'],
    };
    expect(deputiesOfVote(file, 'v1')).toEqual([
      { nombre: 'Uno, Ana', circunscripcion: 'Madrid', grupo: 'GP', partido: 'pp', voto: 'si' },
      { nombre: 'Dos, Juan', grupo: 'GS', partido: 'psoe', voto: 'no' },
    ]);
    expect(deputiesOfVote(file, 'v2')).toEqual([{ nombre: 'Uno, Ana', circunscripcion: 'Madrid', grupo: 'GMx', partido: 'otros', voto: 'abstencion' }]);
  });
});
