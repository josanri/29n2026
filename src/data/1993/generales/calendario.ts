import type { CalendarEvent, ScheduleItem } from '@/lib/election-data';

export const OFFICIAL_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';
export const OFFICIAL_RESULTS_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';
export const ELECTION_DAY_SCHEDULE: ScheduleItem[] = [
  { time: '09:00', label: 'Apertura de los colegios electorales' },
  { time: '14:00', label: 'Primer avance de participación' },
  { time: '18:00', label: 'Segundo avance de participación' },
  { time: '20:00', label: 'Cierre de los colegios e inicio del escrutinio' },
];
export const OFFICIAL_EMAIL = 'infoelectoral@interior.es';
export const ELECTION_DATE = '1993-06-06';

export const calendarEvents: CalendarEvent[] = [
  {
    id: 'convocatoria',
    date: '1993-04-13',
    title: 'Convocatoria de las elecciones',
    description: 'El BOE publica el Real Decreto 534/1993, de 12 de abril, de disolución del Congreso de los Diputados y del Senado y de convocatoria de elecciones.',
    source: 'official',
  },
  {
    id: 'publicacion-proclamadas',
    date: '1993-05-11',
    title: 'Candidaturas proclamadas en el BOE',
    description: 'El BOE publica las candidaturas proclamadas al Congreso y al Senado.',
    source: 'official',
    officialUrl: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1993-12230',
  },
  {
    id: 'campana',
    date: '1993-05-21',
    endDate: '1993-06-04',
    title: 'Campaña electoral',
    description: 'Quince días de campaña electoral.',
    source: 'derived',
    basis: 'LOREG, art. 51: la campaña dura quince días y termina a las 0 horas del día anterior a la jornada de reflexión.',
  },
  {
    id: 'reflexion',
    date: '1993-06-05',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'LOREG, art. 53.',
  },
  {
    id: 'votacion',
    date: '1993-06-06',
    title: 'Día de la votación (6J)',
    description: 'Los colegios electorales abren de 9:00 a 20:00.',
    source: 'official',
    schedule: ELECTION_DAY_SCHEDULE,
  },
  {
    id: 'constitucion-cortes',
    date: '1993-06-29',
    title: 'Constitución de las Cortes Generales',
    description: 'Sesión constitutiva del Congreso y del Senado de la V Legislatura.',
    source: 'official',
  },
];
