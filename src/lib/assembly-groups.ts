/**
 * The groups of the Assembly of Ceuta or Melilla, from the result of 2023 of its council. The two autonomous cities
 * vote the Assembly and the council with the same ballot, so the regional page and the municipal page use one source.
 */
import type { CongressGroup } from '@/lib/election-data';
import councils from '@/data/2027/municipales/concejales-2023.json';

type Row = [acronym: string, seats: number, color: string];

export const assemblyGroups = (ine: string, names: Record<string, [id: string, name: string]>): CongressGroup[] =>
  ((councils.municipios as unknown as Record<string, Row[]>)[ine] ?? []).map(([acronym, seats, color]) => {
    const [id, name] = names[acronym] ?? [acronym.toLowerCase(), acronym];
    return { id, acronym, name, seatsNow: seats, seats2023: seats, color };
  });
