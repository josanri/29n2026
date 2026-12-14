import type { APIRoute } from 'astro';
import { geography } from '@/lib/geography';
import { municipalities } from '@/lib/municipalities';
import type { ResultsFeed } from '@/lib/results';
import { readResultsFile } from '@/lib/results-files';

/** Use the actual 29N results, including municipalities too small to appear in the SVG map index. */
export const GET: APIRoute = () => {
  const names = new Map(municipalities.map(town => [town.code, town.name]));
  const towns = geography.provinces.flatMap(province => {
    const feed = readResultsFile<ResultsFeed>(`municipios-${province.code}.json`);
    return (feed?.areas ?? []).map(town => [town.code, names.get(town.code) ?? town.name, province.name]);
  });
  return Response.json(towns);
};
