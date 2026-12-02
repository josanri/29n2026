/**
 * Electoral calendar of the general election of 28 April 2019 (28A).
 *
 * Pedro Sánchez called the election early, after the Congress rejected his budget for 2019. The ordinary LOREG
 * calendar applies. A derived date counts the days of the LOREG from the publication of the decree in the BOE
 * (5 March 2019): its basis says which article.
 */
import type { CalendarEvent, ScheduleItem } from '@/lib/election-data';

/** Official download area of the Ministry of the Interior for past elections. */
export const OFFICIAL_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';
/** Official results of past elections (Ministry of the Interior). */
export const OFFICIAL_RESULTS_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';

export const ELECTION_DAY_SCHEDULE: ScheduleItem[] = [
  { time: '08:00', label: 'Constitución de las Mesas' },
  { time: '09:00', label: 'Apertura de los colegios' },
  { time: '14:00', label: 'Primer avance de participación' },
  { time: '18:00', label: 'Segundo avance de participación' },
  { time: '20:00', label: 'Cierre de los colegios e inicio del escrutinio' },
];
export const OFFICIAL_EMAIL = 'infoelectoral@interior.es';

export const ELECTION_DATE = '2019-04-28';

const events: CalendarEvent[] = [
  {
    id: 'anuncio',
    date: '2019-02-15',
    title: 'Sánchez anuncia elecciones anticipadas',
    description: 'Dos días después de que el Congreso rechace los Presupuestos Generales del Estado para 2019, el presidente del Gobierno anuncia elecciones generales para el 28 de abril.',
    source: 'official',
  },
  {
    id: 'convocatoria',
    date: '2019-03-05',
    title: 'Disolución de las Cortes y convocatoria',
    description: 'El BOE publica el Real Decreto 129/2019, de 4 de marzo, de disolución del Congreso y del Senado y de convocatoria de las elecciones.',
    source: 'official',
  },
  {
    id: 'constitucion-juntas',
    date: '2019-03-08',
    title: 'Constitución de las Juntas Electorales',
    description: 'Se constituyen las Juntas Electorales Provinciales y de Zona.',
    source: 'derived',
    basis: 'LOREG, arts. 14 y 15: tercer día después de la convocatoria.',
  },
  {
    id: 'presentacion-candidaturas',
    date: '2019-03-20',
    endDate: '2019-03-25',
    title: 'Presentación de candidaturas',
    description: 'Los partidos, federaciones, coaliciones y agrupaciones de electores presentan sus listas ante las Juntas Electorales Provinciales.',
    source: 'derived',
    basis: 'LOREG, art. 45: del día 15 al 20 después de la convocatoria.',
  },
  {
    id: 'publicacion-candidaturas',
    date: '2019-03-27',
    title: 'Publicación de las candidaturas presentadas',
    description: 'El BOE publica las candidaturas presentadas al Congreso y al Senado.',
    source: 'derived',
    basis: 'LOREG, art. 47.1: día 22 después de la convocatoria.',
  },
  {
    id: 'proclamacion-candidaturas',
    date: '2019-04-01',
    title: 'Proclamación de las candidaturas',
    description: 'Las Juntas Electorales Provinciales proclaman las candidaturas.',
    source: 'derived',
    basis: 'LOREG, art. 47.4: día 27 después de la convocatoria.',
  },
  {
    id: 'publicacion-proclamadas',
    date: '2019-04-02',
    title: 'Candidaturas proclamadas en el BOE',
    description: 'El BOE publica las candidaturas proclamadas al Congreso y al Senado.',
    source: 'derived',
    basis: 'LOREG, art. 47.5: día siguiente a la proclamación.',
    officialUrl: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-4902',
  },
  {
    id: 'campana',
    date: '2019-04-12',
    endDate: '2019-04-26',
    title: 'Campaña electoral',
    description: 'Quince días de campaña, desde las 00:00 del 12 de abril hasta las 24:00 del 26 de abril.',
    source: 'official',
    basis: 'LOREG, art. 51.',
  },
  {
    id: 'debate-rtve',
    date: '2019-04-22',
    title: 'Primer debate a cuatro (RTVE)',
    description: 'Pedro Sánchez (PSOE), Pablo Casado (PP), Albert Rivera (Ciudadanos) y Pablo Iglesias (Unidas Podemos) debaten en RTVE. Vox no participa.',
    source: 'official',
  },
  {
    id: 'debate-atresmedia',
    date: '2019-04-23',
    title: 'Segundo debate a cuatro (Atresmedia)',
    description: 'Los mismos cuatro candidatos debaten en Atresmedia.',
    source: 'official',
  },
  {
    id: 'prohibicion-encuestas',
    date: '2019-04-23',
    endDate: '2019-04-27',
    title: 'Prohibición de publicar encuestas',
    description: 'Los cinco días anteriores a la votación no se pueden publicar ni difundir sondeos electorales.',
    source: 'derived',
    basis: 'LOREG, art. 69.7.',
  },
  {
    id: 'reflexion',
    date: '2019-04-27',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'LOREG, art. 53.',
  },
  {
    id: 'votacion',
    date: '2019-04-28',
    title: 'Día de la votación (28A)',
    description: 'Los colegios electorales abren de 9:00 a 20:00. Vox entra por primera vez en el Congreso.',
    source: 'official',
    schedule: ELECTION_DAY_SCHEDULE,
  },
  {
    id: 'escrutinio-general',
    date: '2019-05-01',
    title: 'Inicio del escrutinio general',
    description: 'Las Juntas Electorales Provinciales hacen el escrutinio general, con el voto de los residentes en el extranjero (CERA).',
    source: 'derived',
    basis: 'LOREG, art. 103: tercer día después de la votación.',
  },
  {
    id: 'constitucion-cortes',
    date: '2019-05-21',
    title: 'Constitución de las Cortes Generales',
    description: 'Sesión constitutiva del Congreso y del Senado de la XIII Legislatura.',
    source: 'official',
  },
  {
    id: 'investidura-fallida-sanchez',
    date: '2019-07-23',
    endDate: '2019-07-25',
    title: 'Investidura fallida de Pedro Sánchez',
    description: 'Sánchez (PSOE) obtiene 124 votos a favor, 170 en contra y 52 abstenciones el 23 de julio, y 124 a favor, 155 en contra y 67 abstenciones el 25 de julio. Empieza el plazo de dos meses del artículo 99.5.',
    source: 'official',
  },
  {
    id: 'disolucion',
    date: '2019-09-24',
    title: 'Disolución automática y nuevas elecciones',
    description: 'Ningún candidato es investido en dos meses: el BOE publica el Real Decreto 551/2019, que disuelve las Cortes y convoca las elecciones del 10 de noviembre.',
    source: 'official',
  },
];

export const calendarEvents: CalendarEvent[] = [...events].sort((a, b) => a.date.localeCompare(b.date));
