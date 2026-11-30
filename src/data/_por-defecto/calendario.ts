/**
 * El calendario por defecto: las fechas que salen del día de la votación y de los plazos de la LOREG. Sirve para
 * cualquier elección convocada por decreto (generales, autonómicas y municipales). Todas son `derived`: cuando el
 * decreto de convocatoria se publica, la elección pone su propio `calendario.ts` con las fechas oficiales.
 */
import { election } from '@eleccion/eleccion';
import type { CalendarEvent, ScheduleItem } from '@/lib/election-data';

/** Información electoral del Ministerio del Interior, mientras la elección no tiene web oficial. */
export const OFFICIAL_SITE = 'https://infoelectoral.interior.gob.es';
export const OFFICIAL_RESULTS_SITE = 'https://infoelectoral.interior.gob.es';
export const OFFICIAL_EMAIL = 'infoelectoral@interior.es';

export const ELECTION_DATE: string = election.date;

export const ELECTION_DAY_SCHEDULE: ScheduleItem[] = [
  { time: '09:00', label: 'Apertura de los colegios' },
  { time: '20:00', label: 'Cierre de los colegios e inicio del escrutinio' },
];

/** La fecha `days` días después de `date` (antes, si es negativo), AAAA-MM-DD. */
const shift = (date: string, days: number) => {
  const time = new Date(`${date}T12:00:00Z`).getTime() + days * 86_400_000;
  return new Date(time).toISOString().slice(0, 10);
};

// LOREG, art. 42: el decreto se publica el día 54 antes de la votación. Art. 51: la campaña empieza el día 38 después
// de la convocatoria, dura 15 días y termina a las 00:00 del día anterior a la votación.
const convocation = shift(ELECTION_DATE, -54);

const events: CalendarEvent[] = [
  {
    id: 'convocatoria',
    date: convocation,
    title: 'Convocatoria de las elecciones',
    description: 'El boletín oficial publica el decreto de convocatoria. Empieza el calendario electoral.',
    source: 'derived',
    basis: 'LOREG, art. 42: el decreto se expide el día quincuagésimo quinto anterior a las elecciones y se publica al día siguiente.',
  },
  {
    id: 'campana',
    date: shift(convocation, 38),
    endDate: shift(ELECTION_DATE, -2),
    title: 'Campaña electoral',
    description: 'Los partidos piden el voto durante quince días. La campaña termina a las 00:00 del día anterior a la votación.',
    source: 'derived',
    basis: 'LOREG, art. 51: la campaña empieza el día trigésimo octavo posterior a la convocatoria y dura quince días.',
  },
  {
    id: 'reflexion',
    date: shift(ELECTION_DATE, -1),
    title: 'Jornada de reflexión',
    description: 'No hay campaña electoral el día anterior a la votación.',
    source: 'derived',
    basis: 'LOREG, art. 53.',
  },
  {
    id: 'votacion',
    date: ELECTION_DATE,
    schedule: ELECTION_DAY_SCHEDULE,
    title: 'Día de la votación',
    description: 'Los colegios abren a las 9:00 y cierran a las 20:00.',
    source: 'derived',
    basis: 'El decreto de convocatoria fija el día de la votación.',
  },
];

export const calendarEvents: CalendarEvent[] = [...events].sort(
  (a, b) => a.date.localeCompare(b.date) || (a.endDate ?? a.date).localeCompare(b.endDate ?? b.date),
);
