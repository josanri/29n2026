/**
 * Regional elections of 23 May 2027 (`src/data/2027/autonomicas/<slug>/`).
 * Discovers every community folder automatically so pages stay data-driven.
 */
import type { CongressGroup, ElectionInfo } from '@/lib/election-data';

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
    return {
      slug,
      election: mod.election,
      congressSeats: chamber?.CONGRESS_SEATS ?? 0,
      absoluteMajority: chamber?.ABSOLUTE_MAJORITY ?? 0,
      congressGroups: chamber?.congressGroups ?? [],
    };
  })
  .sort((a, b) => a.election.place.localeCompare(b.election.place, 'es'));
