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
export const ELECTION_DATE = '1979-03-01';

export const calendarEvents: CalendarEvent[] = [
  {
    id: 'convocatoria',
    date: '1979-01-01',
    title: 'Convocatoria de las elecciones',
    description: 'El BOE publica el Real Decreto 3073/1978, de 29 de diciembre, de disolución del Congreso de los Diputados y del Senado y de convocatoria de elecciones generales.',
    source: 'official',
  },
  {
    id: 'publicacion-proclamadas',
    date: '1979-02-03',
    title: 'Candidaturas proclamadas en el BOE',
    description: 'El BOE publica las candidaturas admitidas al Congreso y al Senado.',
    source: 'official',
    officialUrl: 'https://www.boe.es/boe/dias/1979/02/03/',
  },
  {
    id: 'campana',
    date: '1979-02-07',
    endDate: '1979-02-27',
    title: 'Campaña electoral',
    description: 'Veintiún días de campaña electoral.',
    source: 'derived',
    basis: 'Real Decreto-ley 20/1977, art. 37: la campaña dura veintiún días y termina a las 0 horas del día anterior a la votación.',
  },
  {
    id: 'reflexion',
    date: '1979-02-28',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'Real Decreto-ley 20/1977, art. 37.',
  },
  {
    id: 'votacion',
    date: '1979-03-01',
    title: 'Día de la votación (1M)',
    description: 'Los colegios electorales abren de 9:00 a 20:00.',
    source: 'official',
    schedule: ELECTION_DAY_SCHEDULE,
  },
  {
    id: 'constitucion-cortes',
    date: '1979-03-23',
    title: 'Constitución de las Cortes Generales',
    description: 'Sesión constitutiva del Congreso y del Senado de la I Legislatura.',
    source: 'official',
  },
];
