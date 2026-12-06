/**
 * Regional elections of 23 May 2027 (`src/data/2027/autonomicas/<slug>/`).
 * Discovers every community folder automatically so pages stay data-driven.
 */
import type { CongressGroup, ElectionInfo } from '@/lib/election-data';
import type { RoomPlan } from '@/lib/room-plan';
import regionalRooms from '@/data/2027/autonomicas/salones.json';
import councilRooms from '@/data/2027/municipales/salones.json';
import currentCouncils from '@/data/2027/municipales/plenos-actuales.json';

/** The Assembly of Ceuta and the Assembly of Melilla are the councils of the two cities: one room, one data file. */
const CITY_COUNCIL: Record<string, string> = { ceuta: '51001', melilla: '52001' };

interface ChamberModule {
  CONGRESS_SEATS: number;
  ABSOLUTE_MAJORITY: number;
  congressGroups: CongressGroup[];
}

export interface RegionalElection2027 {
  slug: string;
  election: ElectionInfo;
  congressSeats: number;
  absoluteMajority: number;
  congressGroups: CongressGroup[];
  /** The plan of the room, when there is one. */
  room: RoomPlan | null;
  /** The chamber after the changes of the term, when the data has them. */
  current: { fecha: string; fuente: { nombre: string; url: string }; groups: CongressGroup[] } | null;
}

const electionModules = import.meta.glob<{ election: ElectionInfo }>('/src/data/2027/autonomicas/*/eleccion.ts', {
  eager: true,
});
const chamberModules = import.meta.glob<ChamberModule>('/src/data/2027/autonomicas/*/congreso.ts', {
  eager: true,
});

export const regionalElections2027: RegionalElection2027[] = Object.entries(electionModules)
  .map(([path, mod]) => {
    const slug = mod.election.id.split('/').at(-1)!;
    const chamberPath = path.replace(/eleccion\.ts$/, 'congreso.ts');
    const chamber = chamberModules[chamberPath];
    const council = CITY_COUNCIL[slug];
    const room = ((council ? councilRooms : regionalRooms) as unknown as Record<string, RoomPlan>)[council ?? slug] ?? null;
    const now = (currentCouncils as unknown as Record<string, { fecha: string; fuente: { nombre: string; url: string }; grupos: [string, number, string][] }>)[council ?? ''];
    return {
      slug,
      room,
      current: now
        ? {
            fecha: now.fecha,
            fuente: now.fuente,
            groups: now.grupos.map(([acronym, seats, color]) => ({ id: acronym.toLowerCase(), acronym, name: acronym, seatsNow: seats, seats2023: seats, color })),
          }
        : null,
      election: mod.election,
      congressSeats: chamber?.CONGRESS_SEATS ?? 0,
      absoluteMajority: chamber?.ABSOLUTE_MAJORITY ?? 0,
      congressGroups: chamber?.congressGroups ?? [],
    };
  })
  .sort((a, b) => a.election.place.localeCompare(b.election.place, 'es'));
