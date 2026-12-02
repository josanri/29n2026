/**
 * How many parties ran for the Congress in one election, read when the site is built.
 *
 * The `programas/` folder of a past election holds only the parties the site analyses (20D 2015 has three), so its
 * size is not the number of candidacies. The official results (`public/<id>/generales/resultados/datos/espana.json`)
 * list every candidacy of each province, grouped by party id, as the program files of 2016, 2019 and 2023 are.
 * The count is the larger of the two: before an election day the results file can be partial or empty.
 */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

interface ResultsFile {
  areas?: { parties?: { id: string }[] }[];
}

/** The party ids with votes in any province of the official results of `electionId` (e.g. `2015/generales`). */
export function resultsPartyCount(electionId: string): number {
  const file = join(process.cwd(), 'public', ...electionId.split('/'), 'resultados', 'datos', 'espana.json');
  if (!existsSync(file)) return 0;
  const data = JSON.parse(readFileSync(file, 'utf8')) as ResultsFile;
  const ids = new Set<string>();
  for (const area of data.areas ?? []) for (const party of area.parties ?? []) ids.add(party.id);
  return ids.size;
}

/** The parties that ran: the program files or the parties of the results, whichever is larger. */
export function runningPartyCount(electionId: string, programFiles: number): number {
  return Math.max(programFiles, resultsPartyCount(electionId));
}
