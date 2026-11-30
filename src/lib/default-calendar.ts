/**
 * Default electoral calendar derived from the voting date and LOREG deadlines.
 * Valid for any election called by decree (generales, autonómicas, municipales).
 */
import type { CalendarEvent, ScheduleItem } from '@/lib/election-data';

export const ELECTION_DAY_SCHEDULE: ScheduleItem[] = [
  { time: '09:00', label: 'Apertura de los colegios' },
  { time: '20:00', label: 'Cierre de los colegios e inicio del escrutinio' },
];

/** Date `days` after `date` (before if negative), in YYYY-MM-DD. */
const shift = (date: string, days: number) => {
  const time = new Date(`${date}T12:00:00Z`).getTime() + days * 86_400_000;
  return new Date(time).toISOString().slice(0, 10);
};

export function defaultCalendarEvents(electionDate: string): CalendarEvent[] {
  // LOREG, art. 42: decree published 54 days before voting. Art. 51: campaign starts 38 days after and lasts 15 days.
  const convocation = shift(electionDate, -54);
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
      endDate: shift(electionDate, -2),
      title: 'Campaña electoral',
      description: 'Los partidos piden el voto durante quince días. La campaña termina a las 00:00 del día anterior a la votación.',
      source: 'derived',
      basis: 'LOREG, art. 51: la campaña empieza el día trigésimo octavo posterior a la convocatoria y dura quince días.',
    },
    {
      id: 'reflexion',
      date: shift(electionDate, -1),
      title: 'Jornada de reflexión',
      description: 'No hay campaña electoral el día anterior a la votación.',
      source: 'derived',
      basis: 'LOREG, art. 53.',
    },
    {
      id: 'votacion',
      date: electionDate,
      schedule: ELECTION_DAY_SCHEDULE,
      title: 'Día de la votación',
      description: 'Los colegios abren a las 9:00 y cierran a las 20:00.',
      source: 'derived',
      basis: 'El decreto de convocatoria fija el día de la votación.',
    },
  ];
  return events.sort((a, b) => a.date.localeCompare(b.date) || (a.endDate ?? a.date).localeCompare(b.endDate ?? b.date));
}
