/**
 * Indexes for the AI agents of the browser (WebMCP) of the whole archive: every election with results and every
 * legislature of the Congress with votes. The tools «consultar_resultados» and «consultar_votaciones»
 * (`src/lib/webmcp/tools.ts`) read an index first, and then only the data file of the election or the year that
 * the agent asks for. The data files are the ones that the pages already load: no data is written twice.
 */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { elections } from '@/lib/elections';
import { legislatureTotals } from '@/lib/congress-totals-data';
import { legislatureVotes } from '@/lib/congress-votes-data';
import { regionalHrefOf, type RegionalCatalogEntry } from '@/lib/regional-archive';
import { routes, withSiteBase } from '@/lib/routes';
import { INFOELECTORAL_LICENSE } from '@/lib/structured-data';

const absolute = (path: string, site: URL | undefined) => (site ? new URL(path, site).href : path);
const publicFile = (path: string) => join(process.cwd(), 'public', path.replace(/^\//, ''));
const readJson = <T>(path: string): T => JSON.parse(readFileSync(publicFile(path), 'utf8').replace(/^﻿/, '')) as T;

/**
 * How the tool reads the data file of an election:
 * - `provincias`: `electosfera-resultados/1`, the Congress by province, with the votes and seats of each party.
 * - `senado`: `electosfera-senado/1`, the candidates of the Senate by constituency, with the elected ones.
 * - `autonomica`: the summary of a regional election (`/archivo/autonomicas/<comunidad>/<año>/resumen.json`).
 * - `archivo`: the summary of the Infoelectoral archive of an European or municipal election (parties and provinces).
 * - `referendum`: the summary of a referendum (yes, no, blank, by province).
 * - `cabildos`: the summary of the Canary island councils (parties by island).
 */
export type ResultsFormat = 'provincias' | 'senado' | 'autonomica' | 'archivo' | 'referendum' | 'cabildos';

export interface ElectionIndexEntry {
  /** The id of the election in the site: `2023/generales`, `repeticiones/2019/generales`, `2022/autonomicas/andalucia`. */
  id: string;
  tipo: string;
  fecha: string;
  nombre: string;
  /** The community of a regional election. */
  comunidad?: string;
  /** The data of each chamber: `congreso` and `senado` for a general election, `resultados` for the others. */
  datos: Partial<Record<'congreso' | 'senado' | 'resultados', { formato: ResultsFormat; url: string }>>;
  url: string;
  fuente: string;
  licencia: string | null;
}

interface ArchiveCatalog {
  elections: { kind: string; ym: string; date: string; name: string; summaryUrl: string }[];
  license?: { url: string };
}

const ARCHIVE_FORMATS: Record<string, ResultsFormat> = {
  europeas: 'archivo',
  municipales: 'archivo',
  referendum: 'referendum',
  cabildos: 'cabildos',
};

const ARCHIVE_NAMES: Record<string, string> = {
  europeas: 'Elecciones al Parlamento Europeo',
  municipales: 'Elecciones municipales',
  referendum: 'Referéndum',
  cabildos: 'Elecciones a los cabildos insulares',
};

function generalElections(site: URL | undefined): ElectionIndexEntry[] {
  return elections
    .filter((election) => election.kind === 'generales')
    .flatMap((election) => {
      const base = `/${election.id}/resultados/datos`;
      if (!existsSync(publicFile(`${base}/espana.json`))) return [];
      const datos: ElectionIndexEntry['datos'] = { congreso: { formato: 'provincias', url: absolute(withSiteBase(`${base}/espana.json`), site) } };
      if (existsSync(publicFile(`${base}/senado.json`))) {
        datos.senado = { formato: 'senado', url: absolute(withSiteBase(`${base}/senado.json`), site) };
      }
      return [
        {
          id: election.id,
          tipo: 'generales',
          fecha: election.date,
          nombre: `${election.name} del ${election.longDate}`,
          datos,
          url: absolute(withSiteBase(`/${election.id}/resultados/`), site),
          fuente: 'Ministerio del Interior (Infoelectoral) y Junta Electoral Central',
          licencia: INFOELECTORAL_LICENSE,
        },
      ];
    });
}

function archiveElections(site: URL | undefined): ElectionIndexEntry[] {
  if (!existsSync(publicFile('/archivo/catalogo.json'))) return [];
  const catalog = readJson<ArchiveCatalog>('/archivo/catalogo.json');
  return catalog.elections.flatMap((entry) => {
    const formato = ARCHIVE_FORMATS[entry.kind];
    if (!formato) return [];
    const year = entry.date.slice(0, 4);
    return [
      {
        id: `${year}/${entry.kind}`,
        tipo: entry.kind,
        fecha: entry.date,
        nombre: entry.kind === 'referendum' ? entry.name : `${ARCHIVE_NAMES[entry.kind]} de ${year}`,
        datos: { resultados: { formato, url: absolute(withSiteBase(entry.summaryUrl), site) } },
        url: absolute(withSiteBase(`/${year}/${entry.kind}/resultados/`), site),
        fuente: 'Ministerio del Interior (Infoelectoral)',
        licencia: INFOELECTORAL_LICENSE,
      },
    ];
  });
}

function regionalElections(site: URL | undefined): ElectionIndexEntry[] {
  const path = '/archivo/autonomicas/catalogo.json';
  if (!existsSync(publicFile(path))) return [];
  const catalog = readJson<{ elections: (RegionalCatalogEntry & { communityName: string; name: string; sourceName: string })[] }>(path);
  return catalog.elections.map((entry) => {
    const href = regionalHrefOf(entry);
    // The license is in the summary of each election, not in the catalog.
    const summary = readJson<{ license?: { url: string } }>(entry.summaryUrl);
    return {
      id: href.replace(/^\//, '').replace(/\/resultados\/$/, ''),
      tipo: 'autonomicas',
      fecha: entry.date,
      nombre: entry.name,
      comunidad: entry.communityName,
      datos: { resultados: { formato: 'autonomica' as const, url: absolute(withSiteBase(entry.summaryUrl), site) } },
      url: absolute(withSiteBase(href), site),
      fuente: entry.sourceName,
      licencia: summary.license?.url ?? null,
    };
  });
}

/** Every election with results in the site, the newest first. */
export function electionsIndexData(site: URL | undefined) {
  const list = [...generalElections(site), ...archiveElections(site), ...regionalElections(site)].sort(
    (a, b) => b.fecha.localeCompare(a.fecha) || a.id.localeCompare(b.id),
  );
  return {
    total: list.length,
    tipos: [...new Set(list.map((entry) => entry.tipo))],
    elecciones: list,
    aviso:
      'Resultados oficiales. Las generales, europeas, municipales y referéndums vienen del Ministerio del Interior (Infoelectoral, CC BY 4.0); ' +
      'las autonómicas, del organismo de cada comunidad (ver «fuente» y «licencia»). Un recuento «provisional» puede cambiar en el escrutinio.',
  };
}

export interface LegislatureIndexEntry {
  id: string;
  numero: string;
  anios: string;
  /** The general election that made this Congress. */
  eleccion: string;
  /**
   * `por-partido`: the open data of the Congress, with the vote of each party and of each deputy (X to XV).
   * `totales`: only the totals of each vote, read from the «Diario de Sesiones» (I to IX), with OCR errors before 1990.
   */
  detalle: 'por-partido' | 'totales';
  votaciones: number;
  /** The years with votes, and the JSON file of each one. */
  datos: { anio: string; votaciones: number; url: string; diputados: string | null }[];
  /** The parties in which the site counts the votes, in the order of `b` of each vote. */
  bloques: { id: string; siglas: string; partido: string | null }[];
  url: string;
  fuente: string;
  /** The day the site downloaded the data. */
  descargado: string;
  /** I to IX: the URL of a «Diario de Sesiones», with `{n}` for its number in three digits (`PL_001.PDF`). */
  diario: string | null;
}

/** Every legislature of the Congress with votes, the newest first. */
export function legislaturesIndexData(site: URL | undefined) {
  const withParties: LegislatureIndexEntry[] = legislatureVotes.map(({ config, file, years }) => ({
    id: config.id,
    numero: config.roman,
    anios: config.years,
    eleccion: config.electionId,
    detalle: 'por-partido',
    votaciones: file.votaciones.length,
    datos: years.map((year) => ({
      anio: year,
      votaciones: file.votaciones.filter((vote) => vote.fecha.startsWith(year)).length,
      url: absolute(routes.legislatureVotesData(config.id, year), site),
      diputados: absolute(routes.legislatureDeputiesData(config.id, year), site),
    })),
    bloques: file.bloques.map((id) => {
      const bloc = config.blocs.find((candidate) => candidate.id === id);
      return { id, siglas: bloc?.acronym ?? id, partido: bloc?.partyId ?? null };
    }),
    url: absolute(routes.legislature(config.id), site),
    fuente: file.fuente,
    descargado: file.descargado,
    diario: null,
  }));
  const totalsOnly: LegislatureIndexEntry[] = legislatureTotals.map(({ config, file, years }) => ({
    id: config.id,
    numero: config.roman,
    anios: config.years,
    eleccion: config.electionId,
    detalle: 'totales',
    votaciones: file.votaciones.length,
    datos: years.map((year) => ({
      anio: year,
      votaciones: file.votaciones.filter((vote) => vote.fecha.startsWith(year)).length,
      url: absolute(routes.legislatureVotesData(config.id, year), site),
      diputados: null,
    })),
    bloques: [],
    url: absolute(routes.legislature(config.id), site),
    fuente: 'Diario de Sesiones del Congreso de los Diputados',
    descargado: file.descargado,
    diario: file.diario,
  }));
  return {
    total: withParties.length + totalsOnly.length,
    legislaturas: [...withParties, ...totalsOnly],
    aviso:
      'Votaciones del Pleno del Congreso. De la X a la XV, datos abiertos del Congreso: el voto de cada diputado, y la suma por partido que hace Electosfera ' +
      '(en el Grupo Mixto, cada diputado cuenta con el partido de su lista). De la I a la IX, solo los totales del Diario de Sesiones; ' +
      'antes de 1990 el texto viene de un OCR y puede tener errores (las votaciones con «revisar» no suman bien).',
  };
}
