/**
 * Every election of Electosfera, for the main page (`/`): each folder of `src/data/` with an `eleccion.ts`.
 * The figures (programs, measures, debates) come from the files of each folder when the site is built.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { ElectionInfo } from '@/lib/election-data';

export interface ElectionSummary extends ElectionInfo {
  /** The address of its site: `/<id>/`, at the root of the domain. */
  href: string;
  /** Candidacies with a file in `programas/`. */
  parties: number;
  /** Candidacies whose program the site analyses. */
  programs: number;
  measures: number;
  debates: number;
  /** Municipalities of a municipal election. */
  municipalities: number;
}

const modules = import.meta.glob<{ election: ElectionInfo }>('/src/data/**/eleccion.ts', { eager: true });

const jsonFiles = (dir: string) => (existsSync(dir) ? readdirSync(dir).filter((name) => name.endsWith('.json')) : []);

function summarize(election: ElectionInfo): ElectionSummary {
  const dir = join(process.cwd(), 'src', 'data', ...election.id.split('/'));
  const programs = jsonFiles(join(dir, 'programas')).map(
    (name) => JSON.parse(readFileSync(join(dir, 'programas', name), 'utf8')) as { vacio?: boolean; medidas?: { oculta?: boolean }[] },
  );
  const towns = join(dir, 'municipios.json');
  return {
    ...election,
    href: `/${election.id}/`,
    parties: programs.length,
    programs: programs.filter((program) => !program.vacio).length,
    measures: programs.reduce((sum, program) => sum + (program.medidas?.filter((m) => !m.oculta).length ?? 0), 0),
    debates: jsonFiles(join(dir, 'debates')).length,
    municipalities: existsSync(towns) ? (JSON.parse(readFileSync(towns, 'utf8')) as { municipios: unknown[] }).municipios.length : 0,
  };
}

/** All the elections, the oldest first. */
export const elections: ElectionSummary[] = Object.values(modules)
  .map((module) => summarize(module.election))
  .sort((a, b) => a.date.localeCompare(b.date) || a.name.localeCompare(b.name));

/** The elections before `today` (AAAA-MM-DD), the newest first, and the next ones, the soonest first. */
export function splitByDate(today: string) {
  return {
    past: elections.filter((election) => election.date < today).reverse(),
    next: elections.filter((election) => election.date >= today),
  };
}
