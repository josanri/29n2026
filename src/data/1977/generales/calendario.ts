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
export const ELECTION_DATE = '1977-06-15';

export const calendarEvents: CalendarEvent[] = [
  {
    id: 'convocatoria',
    date: '1977-04-18',
    title: 'Convocatoria de las elecciones',
    description: 'El BOE publica el Real Decreto 679/1977, de 15 de abril, por el que se convocan elecciones generales a las Cortes Españolas.',
    source: 'official',
  },
  {
    id: 'publicacion-proclamadas',
    date: '1977-05-20',
    title: 'Candidaturas proclamadas en el BOE',
    description: 'El BOE publica las candidaturas admitidas al Congreso y al Senado.',
    source: 'official',
    officialUrl: 'https://www.boe.es/boe/dias/1977/05/20/',
  },
  {
    id: 'campana',
    date: '1977-05-24',
    endDate: '1977-06-13',
    title: 'Campaña electoral',
    description: 'Veintiún días de campaña electoral.',
    source: 'derived',
    basis: 'Real Decreto-ley 20/1977, art. 37: la campaña dura veintiún días y termina a las 0 horas del día anterior a la votación.',
  },
  {
    id: 'reflexion',
    date: '1977-06-14',
    title: 'Jornada de reflexión',
    description: 'Día previo a la votación sin actos de campaña.',
    source: 'derived',
    basis: 'Real Decreto-ley 20/1977, art. 37.',
  },
  {
    id: 'votacion',
    date: '1977-06-15',
    title: 'Día de la votación (15J)',
    description: 'Los colegios electorales abren de 9:00 a 20:00.',
    source: 'official',
    schedule: ELECTION_DAY_SCHEDULE,
  },
  {
    id: 'constitucion-cortes',
    date: '1977-07-13',
    title: 'Constitución de las Cortes',
    description: 'Sesión constitutiva de las Cortes Constituyentes.',
    source: 'official',
  },
];
