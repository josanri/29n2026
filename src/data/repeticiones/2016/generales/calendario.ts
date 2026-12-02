/**
 * Electoral calendar of the general election of 26 June 2016 (26J), the repetition of 20D 2015.
 *
 * No candidate won the investiture after 20D, so the Cortes were dissolved automatically two months after the first
 * vote (art. 99.5 CE). The ordinary LOREG calendar applies: the shorter calendar of a repeated election (disposición
 * adicional séptima) came later, with the Ley Orgánica 2/2016 of October 2016. A derived date counts the days of the
 * LOREG from the publication of the decree in the BOE (3 May 2016): its basis says which article.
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

export const ELECTION_DATE = '2016-06-26';

const events: CalendarEvent[] = [
  {
    id: 'investidura-fallida-sanchez',
    date: '2016-03-02',
    endDate: '2016-03-04',
    title: 'Investidura fallida tras el 20D',
    description: 'Pedro Sánchez (PSOE) no obtiene la confianza del Congreso: 130 votos a favor y 219 en contra el 2 de marzo, y 131 a favor y 219 en contra el 4 de marzo. Empieza el plazo de dos meses del artículo 99.5 de la Constitución.',
    source: 'official',
  },
  {
    id: 'convocatoria',
    date: '2016-05-03',
    title: 'Disolución de las Cortes y convocatoria',
    description: 'El BOE publica el Real Decreto 184/2016, de 3 de mayo: disolución automática de las Cortes, porque ningún candidato ha sido investido, y convocatoria de las elecciones del 26 de junio.',
    source: 'official',
  },
  {
    id: 'constitucion-juntas',
    date: '2016-05-06',
    title: 'Constitución de las Juntas Electorales',
    description: 'Se constituyen las Juntas Electorales Provinciales y de Zona.',
    source: 'derived',
    basis: 'LOREG, arts. 14 y 15: tercer día después de la convocatoria.',
  },
  {
    id: 'presentacion-candidaturas',
    date: '2016-05-18',
    endDate: '2016-05-23',
    title: 'Presentación de candidaturas',
    description: 'Los partidos, federaciones, coaliciones y agrupaciones de electores presentan sus listas ante las Juntas Electorales Provinciales.',
    source: 'derived',
    basis: 'LOREG, art. 45: del día 15 al 20 después de la convocatoria.',
  },
  {
    id: 'publicacion-candidaturas',
    date: '2016-05-25',
    title: 'Publicación de las candidaturas presentadas',
    description: 'El BOE publica las candidaturas presentadas al Congreso y al Senado.',
    source: 'derived',
    basis: 'LOREG, art. 47.1: día 22 después de la convocatoria.',
  },
  {
    id: 'proclamacion-candidaturas',
    date: '2016-05-30',
    title: 'Proclamación de las candidaturas',
    description: 'Las Juntas Electorales Provinciales proclaman las candidaturas.',
    source: 'derived',
    basis: 'LOREG, art. 47.4: día 27 después de la convocatoria.',
  },
  {
    id: 'publicacion-proclamadas',
    date: '2016-05-31',
    title: 'Candidaturas proclamadas en el BOE',
    description: 'El BOE publica las candidaturas proclamadas al Congreso y al Senado.',
    source: 'derived',
    basis: 'LOREG, art. 47.5: día siguiente a la proclamación.',
    officialUrl: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2016-5186',
  },
  {
    id: 'campana',
    date: '2016-06-10',
    endDate: '2016-06-24',
    title: 'Campaña electoral',
    description: 'Quince días de campaña, desde las 00:00 del 10 de junio hasta las 24:00 del 24 de junio.',
    source: 'official',
    basis: 'LOREG, art. 51.',
  },
  {
    id: 'debate-a-cuatro',
    date: '2016-06-13',
    title: 'Debate a cuatro',
    description: 'Mariano Rajoy (PP), Pedro Sánchez (PSOE), Pablo Iglesias (Unidos Podemos) y Albert Rivera (Ciudadanos) debaten en televisión.',
    source: 'official',
  },
  {
    id: 'prohibicion-encuestas',
    date: '2016-06-21',
    endDate: '2016-06-25',
    title: 'Prohibición de publicar encuestas',
    description: 'Los cinco días anteriores a la votación no se pueden publicar ni difundir sondeos electorales.',
    source: 'derived',
    basis: 'LOREG, art. 69.7.',
  },
  {
    id: 'reflexion',
    date: '2016-06-25',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'LOREG, art. 53.',
  },
  {
    id: 'votacion',
    date: '2016-06-26',
    title: 'Día de la votación (26J)',
    description: 'Los colegios electorales abren de 9:00 a 20:00. Es la primera vez que se repiten unas elecciones generales en España.',
    source: 'official',
    schedule: ELECTION_DAY_SCHEDULE,
  },
  {
    id: 'escrutinio-general',
    date: '2016-06-29',
    title: 'Inicio del escrutinio general',
    description: 'Las Juntas Electorales Provinciales hacen el escrutinio general, con el voto de los residentes en el extranjero (CERA).',
    source: 'derived',
    basis: 'LOREG, art. 103: tercer día después de la votación.',
  },
  {
    id: 'constitucion-cortes',
    date: '2016-07-19',
    title: 'Constitución de las Cortes Generales',
    description: 'Sesión constitutiva del Congreso y del Senado de la XII Legislatura, a las 10:00.',
    source: 'official',
  },
  {
    id: 'investidura-fallida-rajoy',
    date: '2016-08-31',
    endDate: '2016-09-02',
    title: 'Investidura fallida de Mariano Rajoy',
    description: 'Rajoy (PP) obtiene 170 votos a favor y 180 en contra el 31 de agosto (mayoría absoluta) y el 2 de septiembre (mayoría simple). Empieza el plazo de dos meses del artículo 99.5.',
    source: 'official',
  },
  {
    id: 'investidura-rajoy',
    date: '2016-10-29',
    title: 'Investidura de Mariano Rajoy',
    description: 'En la segunda votación, Rajoy es investido por mayoría simple: 170 votos a favor, 111 en contra y 68 abstenciones, la mayoría del PSOE. El 27 de octubre no había obtenido la mayoría absoluta.',
    source: 'official',
  },
];

export const calendarEvents: CalendarEvent[] = [...events].sort((a, b) => a.date.localeCompare(b.date));
