/**
 * The votes of the legislatures before the open data (I to IX, 1979–2011): only the totals of each vote, read from the
 * «Diario de Sesiones» (`src/data/congreso/<id>/totales.json`, made by `scripts/congreso/diarios.ts`).
 */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { TOTALS_LEGISLATURES, type TotalsLegislatureConfig } from '@/lib/congress-legislatures';
import type { CongressTotalsFile, TotalsVote } from '@/lib/congress-session-text';

function loadTotalsFile(id: string): CongressTotalsFile | undefined {
  const file = join(process.cwd(), 'src', 'data', 'congreso', id, 'totales.json');
  if (!existsSync(file)) return undefined;
  return JSON.parse(readFileSync(file, 'utf8').replace(/^\uFEFF/, '')) as CongressTotalsFile;
}

export interface LegislatureTotals {
  config: TotalsLegislatureConfig;
  file: CongressTotalsFile;
  years: string[];
}

/** The legislatures with totals, the newest first. */
export const legislatureTotals: LegislatureTotals[] = TOTALS_LEGISLATURES.flatMap((config) => {
  const file = loadTotalsFile(config.id);
  if (!file || file.votaciones.length === 0) return [];
  const years = [...new Set(file.votaciones.map((vote) => vote.fecha.slice(0, 4)))].sort();
  return [{ config, file, years }];
}).reverse();

export const legislatureTotalsById = (id: string) => legislatureTotals.find((legislature) => legislature.config.id === id);

/** One vote for the browser: the heading of its item written out, not its index. */
export type TotalsVoteOut = Omit<TotalsVote, 'm'> & { materia?: string };

/** The votes of one year of one legislature, for the JSON file that the browser loads. */
export const totalsOfYear = (legislature: LegislatureTotals, year: string): TotalsVoteOut[] =>
  legislature.file.votaciones
    .filter((vote) => vote.fecha.startsWith(year))
    .map(({ m, ...vote }) => (m === undefined ? vote : { ...vote, materia: legislature.file.materias[m] }));

/** The approved and rejected votes, as the President said them, and the votes whose totals do not add up. */
export function totalsSummary(file: CongressTotalsFile) {
  let aprobada = 0;
  let rechazada = 0;
  let revisar = 0;
  for (const vote of file.votaciones) {
    if (vote.resultado === 'aprobada') aprobada++;
    if (vote.resultado === 'rechazada') rechazada++;
    if (vote.revisar) revisar++;
  }
  return { votes: file.votaciones.length, aprobada, rechazada, revisar, sessions: new Set(file.votaciones.map((vote) => vote.sesion)).size };
}
