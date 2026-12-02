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
export const ELECTION_DATE = '1982-10-28';

export const calendarEvents: CalendarEvent[] = [
  {
    id: 'convocatoria',
    date: '1982-08-30',
    title: 'Convocatoria de las elecciones',
    description: 'El BOE publica el Real Decreto 2057/1982, de 27 de agosto, de disolución de las Cortes Generales y convocatoria de elecciones.',
    source: 'official',
  },
  {
    id: 'publicacion-proclamadas',
    date: '1982-10-02',
    title: 'Candidaturas proclamadas en el BOE',
    description: 'El BOE publica las candidaturas proclamadas al Congreso y al Senado.',
    source: 'official',
    officialUrl: 'https://www.boe.es/buscar/doc.php?id=BOE-A-1982-25721',
  },
  {
    id: 'campana',
    date: '1982-10-06',
    endDate: '1982-10-26',
    title: 'Campaña electoral',
    description: 'Veintiún días de campaña electoral.',
    source: 'derived',
    basis: 'Real Decreto-ley 20/1977, art. 37: la campaña dura veintiún días y termina a las 0 horas del día anterior a la votación.',
  },
  {
    id: 'reflexion',
    date: '1982-10-27',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'Real Decreto-ley 20/1977, art. 37.',
  },
  {
    id: 'votacion',
    date: '1982-10-28',
    title: 'Día de la votación (28O)',
    description: 'Los colegios electorales abren de 9:00 a 20:00.',
    source: 'official',
    schedule: ELECTION_DAY_SCHEDULE,
  },
  {
    id: 'constitucion-cortes',
    date: '1982-11-18',
    title: 'Constitución de las Cortes Generales',
    description: 'Sesión constitutiva del Congreso y del Senado de la II Legislatura.',
    source: 'official',
  },
];
