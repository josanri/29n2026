import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { APIRoute } from 'astro';
import { municipalities, municipalSource, provinceByCode } from '@/lib/municipalities';
import currentCouncils from '@/data/2027/municipales/plenos-actuales.json';
import rooms from '@/data/2027/municipales/salones.json';

type PartySeat = [acronym: string, seats: number, color: string];
const seats2023Path = join(process.cwd(), 'src', 'data', '2027', 'municipales', 'concejales-2023.json');

const loadSeats2023 = (): Record<string, PartySeat[]> =>
  existsSync(seats2023Path)
    ? (JSON.parse(readFileSync(seats2023Path, 'utf8')) as { municipios: Record<string, PartySeat[]> }).municipios
    : {};

/**
 * The data of the page of each municipality, for the Worker (`worker/municipality.ts`). One line for each
 * municipality, and each line starts with its slug: the Worker finds `\n["<slug>",` and parses only that line.
 * `[slug, ine, nombre, provincia, slug de la provincia, población, concejales, concejales2023?, plenoActual?, salon?]`.
 * The first line is the source.
 */
export const GET: APIRoute = () => {
  const seats2023 = loadSeats2023();
  const lines = municipalities.map((town) => {
    const province = provinceByCode.get(town.provinceCode)!;
    const council2023 = seats2023[town.code];
    const current = (currentCouncils as Record<string, unknown>)[town.code];
    const row: unknown[] = [town.slug, town.code, town.name, province.name, province.slug, town.population, town.councillors];
    const room = (rooms as Record<string, unknown>)[town.code];
    if (council2023 || current || room) row.push(council2023 ?? []);
    if (current || room) row.push(current ?? null);
    if (room) row.push(room);
    return JSON.stringify(row);
  });
  const body = `[\n${JSON.stringify(municipalSource)},\n${lines.join(',\n')}\n]\n`;
  return new Response(body, { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
};
