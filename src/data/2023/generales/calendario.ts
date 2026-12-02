/**
 * Electoral calendar of the general election of 23 July 2023 (23J).
 */
import type { CalendarEvent, ScheduleItem } from '@/lib/election-data';

/** Official site of the Ministry of the Interior for this election. */
export const OFFICIAL_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';
/** Official site of the provisional results (Ministry of the Interior). */
export const OFFICIAL_RESULTS_SITE = 'http://www.elecciones.mir.es/generales2023/';

export const ELECTION_DAY_SCHEDULE: ScheduleItem[] = [
  { time: '08:00', label: 'Constitución de las Mesas' },
  { time: '14:00', label: 'Primer avance de participación' },
  { time: '18:00', label: 'Segundo avance de participación' },
  { time: '20:00', label: 'Cierre de los colegios e inicio del escrutinio' },
  { time: '21:00', label: 'Resultados provisionales', url: OFFICIAL_RESULTS_SITE },
];
export const OFFICIAL_EMAIL = 'infoelectoral@interior.es';

export const ELECTION_DATE = '2023-07-23';

const events: CalendarEvent[] = [
  {
    id: 'convocatoria',
    date: '2023-05-30',
    title: 'Convocatoria de las elecciones',
    description: 'El BOE publica el Real Decreto 400/2023 de disolución de las Cortes Generales y de convocatoria de las elecciones.',
    source: 'official',
  },
  {
    id: 'fin-presentacion-candidaturas',
    date: '2023-06-19',
    title: 'Fin del plazo para presentar candidaturas',
    description: 'Último día para presentar listas ante las Juntas Electorales Provinciales.',
    source: 'derived',
    basis: 'LOREG, art. 45.',
  },
  {
    id: 'proclamacion-candidaturas',
    date: '2023-06-27',
    title: 'Candidaturas proclamadas',
    description: 'Publicación en el BOE de las candidaturas proclamadas al Congreso y al Senado.',
    source: 'official',
    documentPath: '/datos-electorales/candidaturas-proclamadas-2023.pdf',
  },
  {
    id: 'campana-inicio',
    date: '2023-07-07',
    title: 'Inicio de la campaña electoral',
    description: 'Empiezan los quince días de campaña electoral.',
    source: 'derived',
    basis: 'LOREG, art. 51.',
  },
  {
    id: 'campana-fin',
    date: '2023-07-21',
    title: 'Fin de la campaña electoral',
    description: 'Último día de actos electorales a las 24:00.',
    source: 'derived',
    basis: 'LOREG, art. 51.',
  },
  {
    id: 'reflexion',
    date: '2023-07-22',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'LOREG, art. 53.',
  },
  {
    id: 'votacion',
    date: '2023-07-23',
    title: 'Día de la votación (23J)',
    description: 'Los colegios electorales abren de 9:00 a 20:00.',
    source: 'official',
  },
  {
    id: 'escrutinio-general',
    date: '2023-07-28',
    title: 'Inicio del escrutinio general',
    description: 'Las Juntas Electorales Provinciales realizan el escrutinio general con el voto CERA.',
    source: 'derived',
    basis: 'LOREG, art. 103.',
  },
  {
    id: 'constitucion-cortes',
    date: '2023-08-17',
    title: 'Constitución de las Cortes Generales',
    description: 'Sesión constitutiva del Congreso y del Senado de la XV Legislatura.',
    source: 'official',
  },
  {
    id: 'resultados-oficiales',
    date: '2023-09-01',
    title: 'Resultados oficiales en el BOE',
    description: 'La Junta Electoral Central publica el resumen de los resultados generales (BOE-A-2023-18907).',
    source: 'official',
  },
];

export const calendarEvents: CalendarEvent[] = [...events].sort((a, b) => a.date.localeCompare(b.date));
