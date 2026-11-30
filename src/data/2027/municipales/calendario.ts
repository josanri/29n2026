/**
 * Electoral calendar of the municipal elections of 23 May 2027.
 *
 * Includes the official INE deadlines for the foreign resident electoral census (EU citizens and reciprocity
 * agreements) together with the derived LOREG deadlines until the official decree is published.
 */
import type { CalendarEvent } from '@/lib/election-data';
import { defaultCalendarEvents } from '@/lib/default-calendar';
import { election } from './eleccion';

export const ELECTION_DATE = election.date;

const INE_FOREIGN_CENSUS_URL = 'https://www.ine.es/dyngs/CEL/index.htm?cid=383';

const officialEvents: CalendarEvent[] = [
  {
    id: 'censo-ue',
    date: '2026-10-01',
    endDate: '2026-12-30',
    title: 'Censo electoral de ciudadanos de la UE: voluntad de voto',
    description:
      'Los ciudadanos de países de la Unión Europea residentes en España (mayores de edad el 23 de mayo de 2027) pueden inscribirse en el Padrón municipal y manifestar su voluntad de votar en las elecciones municipales. El trámite puede hacerse por internet con Cl@ve (acceso permanente) o con la clave de tramitación telemática (CTT) enviada por la OCE del 1 de octubre al 30 de diciembre de 2026, por correo postal sin franqueo o en el Ayuntamiento (modelo DFA).',
    source: 'official',
    basis:
      'Oficina del Censo Electoral (INE). Plazo límite para que tenga efecto en el censo del 23M: 30 de diciembre de 2026. Sede Electrónica con Cl@ve: https://sede.ine.gob.es/tramite/manifestacion_voluntad_voto/ · Con CTT: https://sede.ine.gob.es/manifestacionVotoUECTT',
    officialUrl: INE_FOREIGN_CENSUS_URL,
  },
  {
    id: 'censo-reciprocidad',
    date: '2026-12-01',
    endDate: '2027-01-15',
    title: 'Censo electoral de países con acuerdo de reciprocidad: solicitud',
    description:
      'Plazo de solicitud de inscripción en el censo electoral municipal para residentes en España nacionales de Bolivia, Cabo Verde, Chile, Colombia, Corea, Ecuador, Islandia, Noruega, Nueva Zelanda, Paraguay, Perú, Reino Unido y Trinidad y Tobago. Quienes se inscribieron en 2023 deben volver a solicitarlo; las solicitudes fuera de plazo serán desestimadas.',
    source: 'official',
    basis:
      'Oficina del Censo Electoral (INE): el censo electoral de nacionales de países con acuerdo de reciprocidad de voto se forma para cada elección municipal.',
    officialUrl: INE_FOREIGN_CENSUS_URL,
  },
];

export const calendarEvents: CalendarEvent[] = [...officialEvents, ...defaultCalendarEvents(ELECTION_DATE)].sort(
  (a, b) => a.date.localeCompare(b.date) || (a.endDate ?? a.date).localeCompare(b.endDate ?? b.date),
);
