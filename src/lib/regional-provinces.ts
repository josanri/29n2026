/**
 * The provinces (INE codes) of each territory with a regional election on 23 May 2027, by the slug of its folder in
 * `src/data/2027/autonomicas/`. The maps of the front page, of /2027/autonomicas/ and the link-preview card of the
 * 23M (`scripts/og_sections.ts`) read it. No path aliases: a Node script imports it as it is.
 */
export const REGION_PROVINCES: Readonly<Record<string, readonly string[]>> = {
  asturias: ['33'],
  baleares: ['07'],
  canarias: ['35', '38'],
  cantabria: ['39'],
  'castilla-la-mancha': ['02', '13', '16', '19', '45'],
  'comunitat-valenciana': ['03', '12', '46'],
  madrid: ['28'],
  murcia: ['30'],
  navarra: ['31'],
  'la-rioja': ['26'],
  ceuta: ['51'],
  melilla: ['52'],
};
