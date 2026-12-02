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
export const ELECTION_DATE = '2008-03-09';

export const calendarEvents: CalendarEvent[] = [
  {
    id: 'convocatoria',
    date: '2008-01-15',
    title: 'Convocatoria de las elecciones',
    description: 'El BOE publica el Real Decreto 33/2008, de 14 de enero, de disolución del Congreso de los Diputados y del Senado y de convocatoria de elecciones.',
    source: 'official',
  },
  {
    id: 'publicacion-proclamadas',
    date: '2008-02-12',
    title: 'Candidaturas proclamadas en el BOE',
    description: 'El BOE publica las candidaturas proclamadas al Congreso y al Senado.',
    source: 'official',
    officialUrl: 'https://www.boe.es/buscar/doc.php?id=BOE-A-2008-2481',
  },
  {
    id: 'campana',
    date: '2008-02-22',
    endDate: '2008-03-07',
    title: 'Campaña electoral',
    description: 'Quince días de campaña electoral.',
    source: 'derived',
    basis: 'LOREG, art. 51: la campaña dura quince días y termina a las 0 horas del día anterior a la jornada de reflexión.',
  },
  {
    id: 'reflexion',
    date: '2008-03-08',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'LOREG, art. 53.',
  },
  {
    id: 'votacion',
    date: '2008-03-09',
    title: 'Día de la votación (9M)',
    description: 'Los colegios electorales abren de 9:00 a 20:00.',
    source: 'official',
    schedule: ELECTION_DAY_SCHEDULE,
  },
  {
    id: 'constitucion-cortes',
    date: '2008-04-01',
    title: 'Constitución de las Cortes Generales',
    description: 'Sesión constitutiva del Congreso y del Senado de la IX Legislatura.',
    source: 'official',
  },
];
