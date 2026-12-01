/** Resultados por defecto: «Próximamente» hasta el cierre de los colegios, sin candidaturas todavía. */
import { OFFICIAL_RESULTS_SITE } from '@eleccion/calendario';
import { election } from '@eleccion/eleccion';
import type { ResultsParty, ResultsStatus, SenateConstituency } from '@/lib/election-data';

export const resultsConfig = {
  status: 'proximamente' as ResultsStatus,
  /** Cierre de los colegios: las 20:00 en la península (hora de verano de abril a octubre). */
  opensAt: `${election.date}T20:00:00${Number(election.date.slice(5, 7)) >= 4 && Number(election.date.slice(5, 7)) <= 10 ? '+02:00' : '+01:00'}`,
  feedUrl: '/resultados/datos/espana.json',
  senateFeedUrl: '/resultados/datos/senado.json',
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  districtFeedUrl: '/resultados/datos/distritos-{municipio}.json',
  districtMapUrl: '/mapas/distritos/{municipio}.json',
  districtTowns: [] as string[],
  sectionFeedUrl: '/resultados/datos/secciones-{municipio}.json',
  sectionIndexUrl: '/resultados/datos/secciones-indice.json',
  sectionMapUrl: '/mapas/secciones/{municipio}.json',
  turnoutFeedUrl: '/resultados/datos/participacion.json',
  turnoutTownsFeedUrl: '/resultados/datos/participacion-{provincia}.json',
  evolutionFeedUrl: '/resultados/datos/evolucion.json',
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
};

export const constituencySeats: Record<string, number> = {};
/** Escaños de cada partido en cada circunscripción en las elecciones anteriores: vacío si no hay comparación. */
/** El nombre de un partido en algunas circunscripciones, cuando allí se presenta con otro. */
export const regionalAcronyms: Record<string, Record<string, string>> = {};
export const constituencySeatsPrevious: Record<string, Record<string, number>> = {};
/** Porcentaje de voto de cada partido en cada circunscripción y en España en las elecciones anteriores: vacío si no hay comparación. */
export const constituencySharesPrevious: Record<string, Record<string, number>> = {};
export const spainSharesPrevious: Record<string, number> = {};
export const senateConstituencies: SenateConstituency[] = [];
export const senateElectedSeats = 0;
export const resultsParties: ResultsParty[] = [];
export const OTHER_PARTY_COLOR = '#8a857a';
