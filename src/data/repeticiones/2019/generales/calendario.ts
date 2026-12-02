/**
 * Electoral calendar of the general election of 10 November 2019 (10N), the repetition of 28A.
 *
 * It is the first repeated election with the shorter calendar of the disposición adicional séptima of the LOREG
 * (Ley Orgánica 2/2016): eight days of campaign, not fifteen. The dates come from the calendar of the Basque
 * Government (euskadi.eus, «Calendario electoral general»), which cites the LOREG and the agreements of the JEC.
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

export const ELECTION_DATE = '2019-11-10';

const events: CalendarEvent[] = [
  {
    id: 'convocatoria',
    date: '2019-09-24',
    title: 'Disolución de las Cortes y convocatoria',
    description: 'Ningún candidato ha sido investido tras el 28A. El BOE publica el Real Decreto 551/2019, de 24 de septiembre, de disolución de las Cortes y de convocatoria de las elecciones.',
    source: 'official',
    basis: 'Constitución, art. 99.5; LOREG, disposición adicional séptima, 1.',
  },
  {
    id: 'constitucion-juntas',
    date: '2019-09-25',
    title: 'Constitución de las Juntas Electorales',
    description: 'Se constituyen las Juntas Electorales Provinciales y de Zona.',
    source: 'official',
    basis: 'LOREG, disposición adicional séptima, 2.a).',
  },
  {
    id: 'presentacion-candidaturas',
    date: '2019-10-02',
    endDate: '2019-10-07',
    title: 'Presentación de candidaturas',
    description: 'Los partidos, federaciones, coaliciones y agrupaciones de electores presentan sus listas ante las Juntas Electorales Provinciales.',
    source: 'official',
    basis: 'LOREG, disposición adicional séptima, 2.e).',
  },
  {
    id: 'publicacion-candidaturas',
    date: '2019-10-09',
    title: 'Publicación de las candidaturas presentadas',
    description: 'El BOE publica las candidaturas presentadas al Congreso y al Senado.',
    source: 'official',
    basis: 'LOREG, disposición adicional séptima, 2.f).',
  },
  {
    id: 'proclamacion-candidaturas',
    date: '2019-10-14',
    title: 'Proclamación de las candidaturas',
    description: 'Las Juntas Electorales Provinciales proclaman las candidaturas.',
    source: 'official',
    basis: 'LOREG, disposición adicional séptima, 2.g).',
  },
  {
    id: 'publicacion-proclamadas',
    date: '2019-10-15',
    title: 'Candidaturas proclamadas en el BOE',
    description: 'El BOE publica las candidaturas proclamadas al Congreso y al Senado.',
    source: 'official',
    basis: 'LOREG, disposición adicional séptima, 2.h).',
    officialUrl: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2019-14801',
  },
  {
    id: 'campana',
    date: '2019-11-01',
    endDate: '2019-11-08',
    title: 'Campaña electoral',
    description: 'Ocho días de campaña, no quince: es la primera repetición electoral con el calendario corto de la Ley Orgánica 2/2016.',
    source: 'official',
    basis: 'LOREG, disposición adicional séptima, 2.i).',
  },
  {
    id: 'debate-a-cinco',
    date: '2019-11-04',
    title: 'Debate a cinco',
    description: 'Pedro Sánchez (PSOE), Pablo Casado (PP), Albert Rivera (Ciudadanos), Pablo Iglesias (Unidas Podemos) y Santiago Abascal (Vox) debaten en televisión. Es el único debate de los candidatos.',
    source: 'official',
  },
  {
    id: 'prohibicion-encuestas',
    date: '2019-11-05',
    endDate: '2019-11-09',
    title: 'Prohibición de publicar encuestas',
    description: 'Los cinco días anteriores a la votación no se pueden publicar ni difundir sondeos electorales.',
    source: 'official',
    basis: 'LOREG, art. 69.7.',
  },
  {
    id: 'reflexion',
    date: '2019-11-09',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'LOREG, art. 53.',
  },
  {
    id: 'votacion',
    date: '2019-11-10',
    title: 'Día de la votación (10N)',
    description: 'Los colegios electorales abren de 9:00 a 20:00. Es la cuarta elección general en cuatro años.',
    source: 'official',
    basis: 'LOREG, art. 84.1.',
    schedule: ELECTION_DAY_SCHEDULE,
  },
  {
    id: 'escrutinio-general',
    date: '2019-11-13',
    endDate: '2019-11-16',
    title: 'Escrutinio general',
    description: 'Las Juntas Electorales Provinciales hacen el escrutinio general, con el voto de los residentes en el extranjero (CERA).',
    source: 'official',
    basis: 'LOREG, arts. 103.1 y 107.2.',
  },
  {
    id: 'proclamacion-electos',
    date: '2019-11-17',
    endDate: '2019-11-25',
    title: 'Proclamación de los electos',
    description: 'Las Juntas Electorales Provinciales proclaman los diputados y los senadores electos.',
    source: 'official',
    basis: 'LOREG, art. 108.4.',
  },
  {
    id: 'preacuerdo',
    date: '2019-11-12',
    title: 'Preacuerdo de gobierno de coalición',
    description: 'Pedro Sánchez (PSOE) y Pablo Iglesias (Unidas Podemos) firman un preacuerdo para un gobierno de coalición, dos días después de la votación.',
    source: 'official',
  },
  {
    id: 'constitucion-cortes',
    date: '2019-12-03',
    title: 'Constitución de las Cortes Generales',
    description: 'Sesión constitutiva del Congreso y del Senado de la XIV Legislatura, a las 10:00.',
    source: 'official',
    basis: 'Constitución, art. 68.6; Real Decreto 551/2019.',
  },
  {
    id: 'investidura-sanchez',
    date: '2020-01-05',
    endDate: '2020-01-07',
    title: 'Investidura de Pedro Sánchez',
    description: 'Sánchez no obtiene la mayoría absoluta el 5 de enero (166 votos a favor, 165 en contra y 18 abstenciones). El 7 de enero es investido por mayoría simple: 167 a favor, 165 en contra y 18 abstenciones. Es el primer gobierno de coalición desde 1977.',
    source: 'official',
  },
];

export const calendarEvents: CalendarEvent[] = [...events].sort((a, b) => a.date.localeCompare(b.date));
