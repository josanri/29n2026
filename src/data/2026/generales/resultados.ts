/**
 * Resultados del 29N: el estado de la página /resultados/, la fuente de los datos y las candidaturas.
 *
 * Estados (`resultsConfig.status`):
 * - `proximamente`: antes de `opensAt`, la cuenta atrás y el enlace a la web oficial. Desde `opensAt`, la página lee `feedUrl` cada
 *   `refreshSeconds` segundos y muestra los datos en cuanto existen. No hace falta cambiar nada ni compilar la noche.
 * - `provisional`: lee `feedUrl` cada `refreshSeconds` segundos, sin esperar a `opensAt`.
 * - `definitivo`: el escrutinio general ha terminado. La página lee `feedUrl` una vez.
 *
 * Los archivos tienen el formato normalizado de Electosfera (`electosfera-resultados/1`, ver `src/lib/results.ts`):
 * `espana.json` (las 52 circunscripciones) y `municipios-<provincia>.json` (los municipios de una provincia).
 * `npm run resultados:importar` convierte los datos del Ministerio del Interior a ese formato y los escribe en
 * `public/<elección>/resultados/datos/`: son archivos estáticos, que se publican con una compilación. Ver el README.
 */
// With the extension: `scripts/results_import.ts` loads this file with plain Node.
import { OFFICIAL_RESULTS_SITE } from './calendario.ts';
import type { ResultsStatus, SenateConstituency, ResultsParty } from '@/lib/election-data';

export const resultsConfig = {
  // The night of 29 November is over: the page shows the provisional results of the Ministry. 'definitivo' after the
  // general count (4-7 December).
  status: 'provisional' as ResultsStatus,
  /** Hora de cierre de los colegios (20:00 en la península; en Canarias, a las 20:00 hora canaria). */
  opensAt: '2026-11-29T20:00:00+01:00',
  /** Resultados por circunscripción, en la ruta de la elección. */
  feedUrl: '/resultados/datos/espana.json',
  /** Resultados del Senado: los candidatos de las 60 circunscripciones (`senateConstituencies`). */
  senateFeedUrl: '/resultados/datos/senado.json',
  /** Resultados por municipio de una provincia: `{provincia}` es su código INE de dos cifras. */
  municipalFeedUrl: '/resultados/datos/municipios-{provincia}.json',
  /** Resultados por distrito de las grandes ciudades: `{municipio}` es su código INE de cinco cifras. */
  districtFeedUrl: '/resultados/datos/distritos-{municipio}.json',
  /** El mapa de los distritos de una ciudad (`scripts/district_maps.py`, secciones censales del INE). */
  districtMapUrl: '/mapas/distritos/{municipio}.json',
  /** Los municipios con distritos en los datos del Ministerio (nivel 100 del nomenclátor). */
  districtTowns: ['08019', '28079', '29067', '41091', '46250', '48020', '50297'],
  /** Resultados por sección censal y mesa electoral (`npm run resultados:mesas`, Infoelectoral). */
  sectionFeedUrl: '/resultados/datos/secciones-{municipio}.json',
  /** Lista de municipios que ya tienen resultados por sección censal y mesa electoral. */
  sectionIndexUrl: '/resultados/datos/secciones-indice.json',
  /** El mapa de las secciones censales de un municipio (`npm run mapas:secciones`, INE). */
  sectionMapUrl: '/mapas/secciones/{municipio}.json',
  /** Participación de la jornada: los avances de las 14:00 y las 18:00 (`npm run resultados:oficial -- --solo-participacion`). */
  turnoutFeedUrl: '/resultados/datos/participacion.json',
  /** Participación de los municipios de una provincia: `{provincia}` es su código INE de dos cifras. */
  turnoutTownsFeedUrl: '/resultados/datos/participacion-{provincia}.json',
  /** Evolución del recuento (instantáneas tomadas durante la noche electoral). */
  evolutionFeedUrl: '/resultados/datos/evolucion.json',
  /** Mapa de los municipios de una provincia (`scripts/municipal_maps.py`). */
  municipalMapUrl: '/mapas/municipios/{provincia}.json',
  /** Cada cuántos segundos la página vuelve a leer los datos en la noche electoral. */
  refreshSeconds: 60,
  source: { name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE },
} as const;

/**
 * Escaños de cada circunscripción en el Congreso (código INE de la provincia). Es el número de candidatos titulares
 * de cada lista proclamada (`public/2026/generales/datos-electorales/candidaturas.json`). La suma es 350.
 */
export const constituencySeats: Record<string, number> = {
  '01': 4, '02': 4, '03': 12, '04': 6, '05': 3, '06': 5, '07': 8, '08': 32, '09': 4, '10': 4,
  '11': 8, '12': 5, '13': 5, '14': 6, '15': 8, '16': 3, '17': 6, '18': 7, '19': 3, '20': 6,
  '21': 5, '22': 3, '23': 5, '24': 4, '25': 4, '26': 4, '27': 4, '28': 38, '29': 11, '30': 10,
  '31': 5, '32': 4, '33': 7, '34': 3, '35': 8, '36': 7, '37': 4, '38': 7, '39': 5, '40': 3,
  '41': 12, '42': 2, '43': 6, '44': 3, '45': 6, '46': 16, '47': 5, '48': 8, '49': 3, '50': 7,
  '51': 1, '52': 1,
};

/**
 * Escaños de cada partido en cada circunscripción en las generales del 23 de julio de 2023 (código INE de la
 * provincia), con los ids de `resultsParties`: Sumar es `fa` (en Baleares, `arames`) y el PSC cuenta con el PSOE, como en `seats2023`.
 * Fuente: resultados de la Junta Electoral Central, BOE-A-2023-18907 (1 de septiembre de 2023). La suma es 350.
 * El mapa de /resultados/ los usa para colorear los escaños ganados o perdidos de cada partido.
 */
/**
 * El nombre de un partido en algunas circunscripciones, cuando allí se presenta con otro: el PSOE es el PSC en
 * Cataluña. Los datos lo cuentan con el PSOE (`aliases`); el mapa de /resultados/ escribe este nombre en esas provincias.
 */
export const regionalAcronyms: Record<string, Record<string, string>> = {
  psoe: { '08': 'PSC', '17': 'PSC', '25': 'PSC', '43': 'PSC' },
};

export const constituencySeatsPrevious: Record<string, Record<string, number>> = {
  '01': { pp: 1, psoe: 1, bildu: 1, pnv: 1 },
  '02': { pp: 2, psoe: 2 },
  '03': { pp: 5, psoe: 4, vox: 2, fa: 1 },
  '04': { pp: 3, psoe: 2, vox: 1 },
  '05': { pp: 2, psoe: 1 },
  '06': { pp: 2, psoe: 2, vox: 1 },
  '07': { pp: 3, psoe: 3, vox: 1, arames: 1 },
  '08': { psoe: 13, pp: 5, fa: 5, erc: 4, junts: 3, vox: 2 },
  '09': { pp: 2, psoe: 2 },
  '10': { pp: 2, psoe: 2 },
  '11': { pp: 4, psoe: 3, vox: 1, fa: 1 },
  '12': { pp: 2, psoe: 2, vox: 1 },
  '13': { pp: 2, psoe: 2, vox: 1 },
  '14': { pp: 2, psoe: 2, vox: 1, fa: 1 },
  '15': { pp: 4, psoe: 2, fa: 1, bng: 1 },
  '16': { pp: 2, psoe: 1 },
  '17': { psoe: 2, junts: 2, fa: 1, erc: 1 },
  '18': { pp: 3, psoe: 2, vox: 1, fa: 1 },
  '19': { pp: 1, psoe: 1, vox: 1 },
  '20': { psoe: 2, bildu: 2, pnv: 2 },
  '21': { pp: 2, psoe: 2, vox: 1 },
  '22': { pp: 2, psoe: 1 },
  '23': { pp: 2, psoe: 2, vox: 1 },
  '24': { pp: 2, psoe: 2 },
  '25': { psoe: 2, erc: 1, junts: 1 },
  '26': { pp: 2, psoe: 2 },
  '27': { pp: 3, psoe: 1 },
  '28': { pp: 16, psoe: 10, fa: 6, vox: 5 },
  '29': { pp: 5, psoe: 3, vox: 2, fa: 1 },
  '30': { pp: 4, psoe: 3, vox: 2, fa: 1 },
  '31': { psoe: 2, pp: 1, bildu: 1, upn: 1 },
  '32': { pp: 3, psoe: 1 },
  '33': { pp: 3, psoe: 2, vox: 1, fa: 1 },
  '34': { pp: 2, psoe: 1 },
  '35': { pp: 3, psoe: 3, vox: 1, fa: 1 },
  '36': { pp: 3, psoe: 3, fa: 1 },
  '37': { pp: 3, psoe: 1 },
  '38': { pp: 3, psoe: 3, cc: 1 },
  '39': { pp: 2, psoe: 2, vox: 1 },
  '40': { pp: 2, psoe: 1 },
  '41': { psoe: 5, pp: 4, fa: 2, vox: 1 },
  '42': { pp: 1, psoe: 1 },
  '43': { psoe: 2, pp: 1, fa: 1, erc: 1, junts: 1 },
  '44': { pp: 2, psoe: 1 },
  '45': { pp: 3, psoe: 2, vox: 1 },
  '46': { pp: 6, psoe: 5, fa: 3, vox: 2 },
  '47': { pp: 2, psoe: 2, vox: 1 },
  '48': { psoe: 2, bildu: 2, pnv: 2, pp: 1, fa: 1 },
  '49': { pp: 2, psoe: 1 },
  '50': { pp: 3, psoe: 2, vox: 1, fa: 1 },
  '51': { pp: 1 },
  '52': { pp: 1 },
};

/**
 * Porcentaje de voto de cada partido en cada circunscripción en las generales del 23 de julio de 2023 (sobre los votos
 * válidos, con el voto en blanco), con los ids de `resultsParties`: Sumar es `fa` y el PSC cuenta con el PSOE, como en
 * `constituencySeatsPrevious`. En Navarra, UPN y PP fueron por separado en 2023 y juntos (UPN-PP) el 29N: `upn` suma
 * los dos. Solo los partidos del catálogo. Fuente: escrutinio general de 2023 (`escrutinioAnt`) de la API de difusión
 * del Ministerio del Interior. El mapa de /resultados/ los usa para colorear el porcentaje ganado o perdido.
 */
export const constituencySharesPrevious: Record<string, Record<string, number>> = {
  '01': { psoe: 27.66, bildu: 19.51, pp: 17.87, pnv: 16.6, fa: 12.75, vox: 3.89 },
  '02': { pp: 39.92, psoe: 34.51, vox: 16.61, fa: 7.16 },
  '03': { pp: 36.73, psoe: 32, vox: 16.25, fa: 12.88 },
  '04': { pp: 40.94, psoe: 29.04, vox: 21.28, fa: 6.69 },
  '05': { pp: 43.25, psoe: 27.39, vox: 15.38, fa: 5.13 },
  '06': { psoe: 39.21, pp: 37.82, vox: 13.66, fa: 6.84 },
  '07': { pp: 35.63, psoe: 30.16, arames: 16.59, vox: 15.21 },
  '08': { psoe: 35.7, fa: 15.22, pp: 13.78, erc: 12.32, junts: 9.68, vox: 7.56 },
  '09': { pp: 40.64, psoe: 34.45, vox: 12.77, fa: 8.64 },
  '10': { psoe: 38.88, pp: 38, vox: 13.6, fa: 6.93 },
  '11': { pp: 34.8, psoe: 33.15, vox: 15.18, fa: 12.89, adelante: 1.44 },
  '12': { pp: 35.17, psoe: 32.65, vox: 15.88, fa: 14.35 },
  '13': { pp: 40.54, psoe: 35.37, vox: 16.27, fa: 6.15 },
  '14': { pp: 37.89, psoe: 32.12, vox: 13.94, fa: 13.73 },
  '15': { pp: 43.13, psoe: 28.17, fa: 12.19, bng: 9.98, vox: 5.08 },
  '16': { pp: 39.76, psoe: 37.37, vox: 15.55, fa: 5.56 },
  '17': { psoe: 28.93, junts: 19.58, erc: 14.72, fa: 10.94, pp: 9.7, vox: 7.03 },
  '18': { pp: 36.99, psoe: 32.98, vox: 16.12, fa: 11.65 },
  '19': { pp: 36.33, psoe: 32.98, vox: 19.25, fa: 9.16 },
  '20': { bildu: 31.15, psoe: 23.29, pnv: 22.58, fa: 10.64, pp: 8.69, vox: 2.09 },
  '21': { pp: 36.43, psoe: 35.95, vox: 14.63, fa: 10.42 },
  '22': { pp: 38.19, psoe: 33.62, vox: 12.64, fa: 11.49 },
  '23': { pp: 37.32, psoe: 36.29, vox: 14.75, fa: 7.99 },
  '24': { pp: 36.92, psoe: 33.64, vox: 12.88, fa: 6.75 },
  '25': { psoe: 29.49, erc: 18.6, junts: 18.01, pp: 12.84, fa: 7.89, vox: 6.81 },
  '26': { pp: 45.64, psoe: 35.68, vox: 9.77, fa: 6.57 },
  '27': { pp: 50.24, psoe: 30.3, bng: 8.66, fa: 5.18, vox: 4.35 },
  '28': { pp: 40.55, psoe: 27.84, fa: 15.46, vox: 14.03 },
  '29': { pp: 38.31, psoe: 30.34, vox: 16.46, fa: 12.26 },
  '30': { pp: 41.18, psoe: 25.3, vox: 21.81, fa: 9.57 },
  '31': { upn: 31.98, psoe: 27.37, bildu: 17.25, fa: 12.85, vox: 5.7 },
  '32': { pp: 50.02, psoe: 30.08, bng: 8.22, fa: 5.46, vox: 4.87 },
  '33': { pp: 35.65, psoe: 34.34, fa: 14.85, vox: 12.49 },
  '34': { pp: 41.98, psoe: 34.67, vox: 12.9, fa: 6.06 },
  '35': { psoe: 33.19, pp: 25.85, vox: 14.61, fa: 10.27, cc: 6.34 },
  '36': { pp: 39.72, psoe: 31.36, fa: 13.19, bng: 9.39, vox: 4.81 },
  '37': { pp: 46.87, psoe: 30.49, vox: 14.67, fa: 5.53 },
  '38': { pp: 35.35, psoe: 33.49, cc: 16.75, fa: 10.85 },
  '39': { pp: 42.08, psoe: 33.3, vox: 14.06, fa: 8.49 },
  '40': { pp: 45.02, psoe: 30.6, vox: 14.12, fa: 8.05 },
  '41': { psoe: 36.6, pp: 33.38, fa: 14.04, vox: 13.32 },
  '42': { pp: 37.22, psoe: 29.48, vox: 9.81, fa: 3.37 },
  '43': { psoe: 32.91, erc: 15.07, pp: 13.87, fa: 11.34, junts: 11.08, vox: 10.34 },
  '44': { pp: 35.02, psoe: 29.28, vox: 13.08, fa: 5.44 },
  '45': { pp: 37.84, psoe: 32.56, vox: 19.64, fa: 8.23 },
  '46': { pp: 33.64, psoe: 32.1, fa: 16.9, vox: 15.21 },
  '47': { pp: 40.84, psoe: 32.75, vox: 15.16, fa: 8.87 },
  '48': { pnv: 26.93, psoe: 25.82, bildu: 20.64, pp: 11.57, fa: 10.92, vox: 2.64 },
  '49': { pp: 44.67, psoe: 32.49, vox: 13.2, fa: 5.65 },
  '50': { pp: 36.01, psoe: 30.82, vox: 15.3, fa: 13.48 },
  '51': { pp: 38.77, psoe: 34.01, vox: 23.26, fa: 2.46 },
  '52': { pp: 49.16, psoe: 25.39, vox: 15.94, fa: 3.02 },
};

/** El mismo porcentaje en toda España (2023). En Navarra, aquí PP y UPN van por separado, como se presentaron. */
export const spainSharesPrevious: Record<string, number> = { pp: 33.06, psoe: 31.68, vox: 12.38, fa: 11.99, erc: 1.89, junts: 1.6, bildu: 1.36, pnv: 1.12, bng: 0.62, cc: 0.47, upn: 0.21, arames: 0.34, adelante: 0.04 };

/**
 * Circunscripciones del Senado (LOREG, art. 165): 209 senadores elegidos. Cada provincia peninsular elige 4; Ceuta y
 * Melilla, 2; en Baleares y Canarias cada isla o agrupación de islas es una circunscripción. Desde el 29N, Eivissa y
 * Formentera eligen un senador cada una (en 2023, uno entre las dos): así lo publica la API oficial de difusión. `share` es la parte del
 * censo de su provincia que vota en la isla (aproximada, solo para el ensayo del script de importación).
 */
const ISLANDS: SenateConstituency[] = [
  { code: 'mallorca', name: 'Mallorca', province: '07', seats: 3, share: 0.77 },
  { code: 'menorca', name: 'Menorca', province: '07', seats: 1, share: 0.085 },
  { code: 'ibiza', name: 'Ibiza', province: '07', seats: 1, share: 0.135, aliases: ['Eivissa'] },
  { code: 'formentera', name: 'Formentera', province: '07', seats: 1, share: 0.01 },
  { code: 'gran-canaria', name: 'Gran Canaria', province: '35', seats: 3, share: 0.76 },
  { code: 'lanzarote', name: 'Lanzarote', province: '35', seats: 1, share: 0.14, aliases: ['Lanzarote-La Graciosa'] },
  { code: 'fuerteventura', name: 'Fuerteventura', province: '35', seats: 1, share: 0.1 },
  { code: 'tenerife', name: 'Tenerife', province: '38', seats: 3, share: 0.89 },
  { code: 'la-palma', name: 'La Palma', province: '38', seats: 1, share: 0.08 },
  { code: 'la-gomera', name: 'La Gomera', province: '38', seats: 1, share: 0.02 },
  { code: 'el-hierro', name: 'El Hierro', province: '38', seats: 1, share: 0.01 },
];
const ISLAND_PROVINCES = new Set(ISLANDS.map((island) => island.province));

/**
 * Las 60 circunscripciones del Senado: las 47 provincias con 4 senadores, Ceuta y Melilla con 2 y las 11 islas o
 * agrupaciones de islas. La suma es 209 (`senateElectedSeats`). El nombre de una provincia sale de `provincias.json` en la página.
 */
export const senateConstituencies: SenateConstituency[] = [
  ...Object.keys(constituencySeats)
    .filter((code) => !ISLAND_PROVINCES.has(code))
    .map((code) => ({ code, name: code, province: code, seats: code === '51' || code === '52' ? 2 : 4 })),
  ...ISLANDS,
];

/** Los senadores que se eligen el 29N: 209. */
export const senateElectedSeats = senateConstituencies.reduce((sum, constituency) => sum + constituency.seats, 0);

const CATALONIA = ['08', '17', '25', '43'];
const BASQUE = ['01', '20', '48'];
const GALICIA = ['15', '27', '32', '36'];
const ANDALUSIA = ['04', '11', '14', '18', '21', '23', '29', '41'];

/** Las candidaturas con grupo o representación probable. El orden es el del hemiciclo, de izquierda a derecha. */
export const resultsParties: ResultsParty[] = [
  { id: 'fa', acronym: 'FA', name: 'Frente Amplio', color: '#f03c00', seats2023: 30, aliases: ['FA', 'FRENTE AMPLIO', 'SUMAR', 'COMUNS-FRONT AMPLI', 'C-DEM', 'FRENTE AMPLIO-FRONTE AMPLA', 'FRENTE AMPLIO - FRONTE AMPLA', 'FRENTE AMPLIO-FRONTE ZABALA', 'CHA-IU-MS-FRENTE AMPLIO'], programId: 'fa' },
  // Aramés-Front Ampli: the list of Més per Mallorca, Més per Menorca, Ara Eivissa, EUIB and Movimiento Sumar in the
  // Balearic Islands. It belongs to the group of Frente Amplio in the official data, but it is its own candidacy, with
  // its own program: it continues Sumar in Baleares, so the seat of Sumar there in 2023 is its comparison.
  { id: 'arames', acronym: 'Aramés', name: 'Aramés-Front Ampli', color: '#5a96b4', seats2023: 1, aliases: ['ARAMÉS-EU-MS', 'ARAMES-EU-MS', 'ARAMÉS-FRONT AMPLI', 'ARAMÉS', 'ARAMES'], territory: ['07'], programId: 'arames' },
  { id: 'podemos', acronym: 'Podemos', name: 'Podemos', color: '#6b2d8f', seats2023: 0, aliases: ['PODEMOS', 'PAZ,CASA Y TRABAJO'], programId: 'podemos' },
  { id: 'compromis', acronym: 'Compromís', name: 'Compromís: Front Valencià', color: '#f0861e', seats2023: 0, aliases: ['COMPROMIS-EUPV-PODEM-ERPV', 'COMPROMÍS: FRONT VALENCIÀ', 'COMPROMIS', 'COMPROMÍS'], territory: ['03', '12', '46'], programId: 'compromis-front-valencia' },
  { id: 'adelante', acronym: 'AA', name: 'Adelante Andalucía', color: '#00a35a', seats2023: 0, aliases: ['ADELANTE', 'ADELANTE ANDALUCIA'], territory: ANDALUSIA, programId: 'adelante' },
  { id: 'psoe', acronym: 'PSOE', name: 'Partido Socialista Obrero Español', color: '#e30613', seats2023: 121, aliases: ['PSOE', 'PSC-PSOE', 'PSC', 'PSDEG-PSOE', 'PSE-EE (PSOE)', 'PSE-EE', 'PSN-PSOE', 'PSIB-PSOE', 'PSOE-MÉS PER MENORCA-EM-EU-PODEMOS', 'PSOE-SUMAR-EUIB-ARA EIVISSA-PODEM', 'PSOE-GXF-M.SUMAR'], programId: 'psoe' },
  // Senado de Progreso: the list of PSOE with IU, Movimiento Sumar, Más Madrid, Compromís, CHA and Batzarre for the
  // Senate. It continues the Senate list of PSOE in 2023, so its 72 senators of 2023 are the comparison.
  { id: 'sdp', acronym: 'SDP', name: 'Senado de Progreso', color: '#df0022', seats2023: 0, senateSeats2023: 72, aliases: ['SDP', 'SENADO DE PROGRESO', 'SDP (PSOE, IU, MS, MM, COMPROMIS, CHA, BATZARRE)', 'SDP (PSOE-IU-MS)', 'SDP (PSOE-CHA-IU-MS)', 'SDP (PSOE-MS)', 'SDP (PSOE-EZAN IU-MS)', 'SDP (PSOE-COMPROMIS-EUPV)', 'SDP (PSOE-MM-IU-MS)', 'SDP (PSOE-IUN NEB-MS-BATZARRE)', 'PSOE-MS'], territory: [], programId: 'sdp' },
  // Acord de Progrés per Mallorca: the Senate list of PSIB-PSOE with Més per Mallorca, Sumar and EUIB.
  { id: 'apm', acronym: 'APM', name: 'Acord de Progrés per Mallorca', color: '#a8aa00', seats2023: 0, aliases: ['APM', 'PSIB-PSOE-MÉS PER MALLORCA-SUMAR-EUIB', 'ACORD DE PROGRÉS PER MALLORCA'], territory: [], programId: 'acord-progres-mallorca' },
  { id: 'erc', acronym: 'ERC', name: 'Esquerra Republicana de Catalunya', color: '#ffa51f', color2: '#f95735', seats2023: 7, senateSeats2023: 3, aliases: ['ERC', 'ERC-EH BILDU'], territory: CATALONIA, programId: 'erc' },
  { id: 'bildu', acronym: 'EH Bildu', name: 'Euskal Herria Bildu', color: '#00c1a2', seats2023: 6, senateSeats2023: 4, aliases: ['EH BILDU', 'BILDU', 'EH BILDU-ERC'], territory: [...BASQUE, '31'], programId: 'eh-bildu' },
  { id: 'bng', acronym: 'BNG', name: 'Bloque Nacionalista Galego', color: '#5bb5e6', seats2023: 1, aliases: ['BNG', 'B.N.G.'], territory: GALICIA, programId: 'bng' },
  { id: 'junts', acronym: 'Junts', name: 'Junts per Catalunya', color: '#00a99d', seats2023: 7, senateSeats2023: 1, aliases: ['JUNTS', 'JXCAT', 'JUNTS-JXCAT'], territory: CATALONIA, programId: 'jxcat' },
  { id: 'pnv', acronym: 'EAJ-PNV', name: 'Partido Nacionalista Vasco', color: '#2e8b57', seats2023: 5, senateSeats2023: 4, aliases: ['EAJ-PNV', 'PNV'], territory: BASQUE, programId: 'eaj-pnv' },
  { id: 'cc', acronym: 'CC', name: 'Coalición Canaria', color: '#f4d03f', seats2023: 1, aliases: ['CC', 'CCA', 'CC-NC', 'CCA-1ºCAN', '1ºCAN-CCA', '1.ºCAN-CCA'], territory: ['35', '38'], programId: 'cc' },
  { id: 'upn', acronym: 'UPN', name: 'Unión del Pueblo Navarro', color: '#1b4a8a', seats2023: 1, senateSeats2023: 1, aliases: ['UPN', 'UPN-PP', 'PP-UPN'], territory: ['31'], programId: 'upn' },
  { id: 'asg', acronym: 'ASG', name: 'Agrupación Socialista Gomera', color: '#d21a1a', seats2023: 0, senateSeats2023: 1, aliases: ['ASG'], territory: ['38'] },
  { id: 'ahi', acronym: 'AHI', name: 'Agrupación Herreña Independiente', color: '#009c4c', seats2023: 0, senateSeats2023: 1, aliases: ['AHI', 'A.H.I.'], territory: ['38'] },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', color: '#1d84ce', seats2023: 137, senateSeats2023: 120, aliases: ['PP'], programId: 'pp' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', color: '#63be21', seats2023: 33, aliases: ['VOX'], programId: 'vox' },
  { id: 'salf', acronym: 'SALF', name: 'Se Acabó La Fiesta', color: '#7d7468', seats2023: 0, aliases: ['SALF', 'SE ACABO LA FIESTA'], programId: 'salf' },
];

/** El color de una candidatura que no está en la lista. */
export const OTHER_PARTY_COLOR = '#8a857a';
