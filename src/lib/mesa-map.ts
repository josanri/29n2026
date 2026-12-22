/**
 * The map by census section and polling station (mesa) of the results pages: the data part, with no MapLibre and no
 * DOM, so the tests can check it. The files come from `scripts/mapas/mesas/` (`npm run mapas:mesas`, then
 * `npm run mapas:mesas:publicar`), in `public/mapas/mesas/`.
 *
 * - The vector tiles of the shapes come in packs (`paquetes.py`), not in a PMTiles archive: Cloudflare static assets
 *   ignore the HTTP `Range` header. A pack is one static file with the tiles of one zoom inside one ancestor tile.
 * - The results of an election are columns, one value for each mesa, sorted by section (`electosfera-mesas/2`).
 */

/** The manifest of a pack folder (`<dir>/paquetes.json`): for each zoom, the packs `[k, ax, ay]`. */
export interface PackManifest {
  minzoom: number;
  maxzoom: number;
  bounds: [number, number, number, number];
  paquetes: Record<string, [number, number, number][]>;
}

/** The keys `k/ax/ay` of the packs of each zoom, for a fast search. */
export type PackRoots = Record<string, Set<string>>;

export const packRoots = (manifest: PackManifest): PackRoots =>
  Object.fromEntries(
    Object.entries(manifest.paquetes).map(([zoom, list]) => [zoom, new Set(list.map(([k, ax, ay]) => `${k}/${ax}/${ay}`))]),
  );

/** The file name (no folder, no `.bin`) of the pack that holds tile `z/x/y`, or null when no pack holds it. */
export function packName(roots: PackRoots, z: number, x: number, y: number): string | null {
  const set = roots[z];
  if (!set) return null;
  // The smallest ancestor first: a pack of a lower level holds more tiles, so it is the one that `paquetes.py` wrote.
  for (let k = Math.min(z, 7); k >= 0; k -= 1) {
    if (set.has(`${k}/${x >> k}/${y >> k}`)) return `${z}-${k}-${x >> k}-${y >> k}`;
  }
  return null;
}

/** A pack: `EPK1`, `u32 n`, `n x (u32 x, u32 y, u32 offset, u32 length)`, then the gzip tiles (little endian). */
export interface Pack {
  tiles: Map<string, [number, number]>;
  bytes: Uint8Array;
}

export function parsePack(buffer: ArrayBuffer): Pack {
  const bytes = new Uint8Array(buffer);
  const view = new DataView(buffer);
  const magic = String.fromCharCode(...bytes.subarray(0, 4));
  if (magic !== 'EPK1') throw new Error(`Paquete de teselas no válido (${magic})`);
  const count = view.getUint32(4, true);
  const start = 8 + 16 * count;
  const tiles = new Map<string, [number, number]>();
  for (let i = 0, offset = 8; i < count; i += 1, offset += 16) {
    tiles.set(`${view.getUint32(offset, true)}/${view.getUint32(offset + 4, true)}`, [
      start + view.getUint32(offset + 8, true),
      view.getUint32(offset + 12, true),
    ]);
  }
  return { tiles, bytes };
}

/** The gzip bytes of tile `x/y` in a pack, or null. */
export function packTile(pack: Pack, x: number, y: number): Uint8Array | null {
  const hit = pack.tiles.get(`${x}/${y}`);
  return hit ? pack.bytes.subarray(hit[0], hit[0] + hit[1]) : null;
}

/** A party of the results file: id of the site (or `x-…`), acronym, name, color, and `local` for a local list. */
export interface MesaParty {
  id: string;
  a: string;
  n?: string;
  c?: string;
  local?: number;
}

/** The results file of one election (`electosfera-mesas/2`). */
export interface MesaElectionFile {
  formato: string;
  id: string;
  tipo: string;
  titulo: string;
  partidos: MesaParty[];
  municipiosPequenos: string[];
  /** Section codes (10 digits), and the number of mesas of each. */
  s: string[];
  ms: number[];
  /** One value for each mesa: label, census, voters, blank votes, null votes, number of parties with votes. */
  l: string[];
  c: number[];
  v: number[];
  b: number[];
  n: number[];
  o: number[];
  /** Pairs (party index, votes), `o[m]` pairs for mesa `m`. */
  pv: number[];
}

/** An area (a section or a town): census, voters, blank, null, and (party index, votes) from the most voted. */
export interface AreaResult {
  census: number;
  voters: number;
  blank: number;
  nulls: number;
  votes: [number, number][];
}

/** One mesa of a section: label, census, voters, blank, null, and the votes of each party index. */
export interface MesaRow {
  label: string;
  census: number;
  voters: number;
  blank: number;
  nulls: number;
  votes: Map<number, number>;
}

export interface MesaElection {
  file: MesaElectionFile;
  sections: Map<string, AreaResult>;
  towns: Map<string, AreaResult>;
  mesasOf: (section: string) => MesaRow[] | null;
}

const toArea = (totals: number[], votes: Map<number, number>): AreaResult => ({
  census: totals[0],
  voters: totals[1],
  blank: totals[2],
  nulls: totals[3],
  votes: [...votes].sort((a, b) => b[1] - a[1]),
});

/** Adds the mesas up by section and by town (the first five digits of the section code). */
export function decodeElection(file: MesaElectionFile): MesaElection {
  const sections = new Map<string, AreaResult>();
  const townTotals = new Map<string, { totals: number[]; votes: Map<number, number> }>();
  const firstMesa = new Int32Array(file.s.length);
  const firstVote = new Int32Array(file.l.length + 1);
  let mesa = 0;
  let pair = 0;
  file.s.forEach((code, i) => {
    firstMesa[i] = mesa;
    const totals = [0, 0, 0, 0];
    const votes = new Map<number, number>();
    for (let j = 0; j < file.ms[i]; j += 1, mesa += 1) {
      totals[0] += file.c[mesa];
      totals[1] += file.v[mesa];
      totals[2] += file.b[mesa];
      totals[3] += file.n[mesa];
      firstVote[mesa] = pair;
      for (let q = 0; q < file.o[mesa]; q += 1, pair += 2) {
        votes.set(file.pv[pair], (votes.get(file.pv[pair]) ?? 0) + file.pv[pair + 1]);
      }
    }
    sections.set(code, toArea(totals, votes));
    const townCode = code.slice(0, 5);
    let town = townTotals.get(townCode);
    if (!town) townTotals.set(townCode, (town = { totals: [0, 0, 0, 0], votes: new Map() }));
    totals.forEach((value, n) => (town.totals[n] += value));
    for (const [party, count] of votes) town.votes.set(party, (town.votes.get(party) ?? 0) + count);
  });
  firstVote[mesa] = pair;
  const towns = new Map([...townTotals].map(([code, town]) => [code, toArea(town.totals, town.votes)]));
  const position = new Map(file.s.map((code, i) => [code, i]));
  const mesasOf = (section: string): MesaRow[] | null => {
    const i = position.get(section);
    if (i === undefined) return null;
    const rows: MesaRow[] = [];
    for (let j = 0, m = firstMesa[i]; j < file.ms[i]; j += 1, m += 1) {
      const votes = new Map<number, number>();
      for (let p = firstVote[m]; p < firstVote[m + 1]; p += 2) votes.set(file.pv[p], file.pv[p + 1]);
      rows.push({ label: file.l[m], census: file.c[m], voters: file.v[m], blank: file.b[m], nulls: file.n[m], votes });
    }
    return rows;
  };
  return { file, sections, towns, mesasOf };
}

/** Valid votes: the votes of the parties and the blank votes (null votes are not valid). */
export const validVotes = (area: Pick<AreaResult, 'votes' | 'blank'>) =>
  area.votes.reduce((sum, [, count]) => sum + count, 0) + area.blank;

/** The share of the valid votes, in percent. */
export const shareOf = (votes: number, valid: number) => (valid ? (100 * votes) / valid : 0);

/** A color between the paper and `hex`: `t` 0 is the paper, 1 is the color. */
export function mixColor(hex: string, t: number, paper: [number, number, number] = [255, 255, 255]): string {
  const value = Number.parseInt(hex.slice(1), 16);
  const channels = [value >> 16, (value >> 8) & 255, value & 255];
  const amount = Math.max(0, Math.min(1, t));
  const [r, g, b] = channels.map((channel, i) => Math.round(paper[i] + (channel - paper[i]) * amount));
  return `rgb(${r},${g},${b})`;
}

/** The section code as a person reads it: the town, then «distrito 01 · sección 001». */
export function sectionLabel(code: string, townName?: string): string {
  return `${townName ?? code.slice(0, 5)} · distrito ${code.slice(5, 7)} · sección ${code.slice(7)}`;
}

/** Reads a gzip JSON file. A server can already decompress it (`Content-Encoding`), so the gzip header decides. */
export async function readGzipJson<T>(response: Response): Promise<T> {
  const bytes = new Uint8Array(await response.arrayBuffer());
  if (bytes[0] !== 0x1f || bytes[1] !== 0x8b) return JSON.parse(new TextDecoder().decode(bytes)) as T;
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  return JSON.parse(await new Response(stream).text()) as T;
}

/** The parts of Spain of the quick buttons of the map: [west, south, east, north]. */
export const MAP_REGIONS = [
  { id: 'peninsula', name: 'Península', box: [-9.6, 35.9, 4.4, 43.9] },
  { id: 'canarias', name: 'Canarias', box: [-18.2, 27.6, -13.3, 29.5] },
  { id: 'baleares', name: 'Baleares', box: [1.1, 38.6, 4.4, 40.1] },
  { id: 'ceuta', name: 'Ceuta', box: [-5.39, 35.86, -5.27, 35.92] },
  { id: 'melilla', name: 'Melilla', box: [-2.97, 35.26, -2.92, 35.32] },
] as const satisfies readonly { id: string; name: string; box: readonly [number, number, number, number] }[];

export type Box = readonly [number, number, number, number];

/** Tight [west, south, east, north] bounds for each autonomous community and city (from `municipios-zonas.json`). */
export const TERRITORY_BOUNDS: Record<string, Box> = {
  andalucia: [-7.52, 36.0, -1.63, 38.73],
  aragon: [-2.17, 39.85, 0.77, 42.92],
  asturias: [-7.18, 42.88, -4.51, 43.66],
  baleares: [1.19, 38.64, 4.33, 40.1],
  canarias: [-18.16, 27.64, -13.42, 29.29],
  cantabria: [-4.85, 42.76, -3.15, 43.51],
  'castilla-la-mancha': [-5.41, 38.02, -0.92, 41.33],
  'castilla-y-leon': [-7.08, 40.08, -1.77, 43.24],
  cataluna: [0.16, 40.52, 3.33, 42.86],
  'comunitat-valenciana': [-1.53, 37.84, 0.69, 40.79],
  extremadura: [-7.54, 37.94, -4.65, 40.49],
  galicia: [-9.3, 41.81, -6.73, 43.79],
  madrid: [-4.58, 39.89, -3.05, 41.17],
  murcia: [-2.34, 37.37, -0.69, 38.76],
  navarra: [-2.5, 41.91, -0.73, 43.32],
  'pais-vasco': [-3.45, 42.47, -1.73, 43.46],
  'la-rioja': [-3.13, 41.92, -1.68, 42.64],
  ceuta: [-5.38, 35.87, -5.28, 35.92],
  melilla: [-2.97, 35.27, -2.92, 35.32],
};

export interface ProvinceMapResult {
  code: string;
  name: string;
  color: string;
  opacity?: number;
  subtitle?: string;
  rows: readonly { label: string; color: string; share: string; votes?: string }[];
}

/** The box around the towns whose code starts with `prefix` (a province: its two digits), or null. */
export function boxOfTowns(boxes: Record<string, Box>, prefix: string): Box | null {
  let box: [number, number, number, number] | null = null;
  for (const [code, [west, south, east, north]] of Object.entries(boxes)) {
    if (!code.startsWith(prefix)) continue;
    box = box
      ? [Math.min(box[0], west), Math.min(box[1], south), Math.max(box[2], east), Math.max(box[3], north)]
      : [west, south, east, north];
  }
  return box;
}

/** The votes of a group of parties (indexes of the file) in an area. */
export const groupVotes = (area: Pick<AreaResult, 'votes'>, group: ReadonlySet<number>) =>
  area.votes.reduce((sum, [index, count]) => (group.has(index) ? sum + count : sum), 0);

/**
 * A duel between two groups of parties: the side with more votes and its lead, in points of the valid votes. `side`
 * is null when neither group has a vote there.
 */
export function duelResult(
  area: Pick<AreaResult, 'votes' | 'blank'>,
  a: ReadonlySet<number>,
  b: ReadonlySet<number>,
): { side: 'a' | 'b' | 'tie' | null; lead: number } {
  const votesA = groupVotes(area, a);
  const votesB = groupVotes(area, b);
  if (!votesA && !votesB) return { side: null, lead: 0 };
  const lead = shareOf(Math.abs(votesA - votesB), validVotes(area));
  return { side: votesA === votesB ? 'tie' : votesA > votesB ? 'a' : 'b', lead };
}

/**
 * «Compartir el mapa» with the map on OpenStreetMap: the page fires this event on `#explore` with a `MesaImageRequest`,
 * and the map replies with its image. With no reply, the page uses its SVG maps.
 */
export const MESA_IMAGE_EVENT = 'territorio:imagen';
export interface MesaImage {
  /** The shapes of the map as the reader sees them, with no OSM tiles and no paper (transparent). */
  image: HTMLCanvasElement;
  /**
   * The same picture with each shape in its own solid color: #000001 is the first shape, #000002 the second… (0 and a
   * transparent pixel: no shape). The video and the GIF show the shapes one by one with it.
   */
  order?: HTMLCanvasElement;
  /** The legend of the map, as the image of the map draws it. */
  legend: import('./map-image').MapLegendItem[];
  /** «Partido más votado», «PP contra PSOE»… */
  title: string;
  /** What one shape of the image is. */
  unit: 'municipios' | 'secciones censales';
  /** The election of the map: «Congreso · julio de 2023». */
  election: string;
}
export interface MesaImageRequest {
  reply: (image: Promise<MesaImage | null>) => void;
}
