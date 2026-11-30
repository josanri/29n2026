/**
 * The result files of the election (`public/2026/generales/resultados/datos/`), read when the site is built: the party
 * pages and the Markdown of /resultados/ are static, and they show the data of the last push. A file of a rehearsal
 * (`kind: 'simulacion'`) is never read.
 */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

export const readResultsFile = <T extends { kind?: string }>(name: string, electionId = '2026/generales'): T | null => {
  const path = join(process.cwd(), 'public', ...electionId.split('/'), 'resultados', 'datos', name);
  if (!existsSync(path)) return null;
  try {
    const data = JSON.parse(readFileSync(path, 'utf8')) as T;
    return data.kind === 'simulacion' ? null : data;
  } catch {
    return null;
  }
};
