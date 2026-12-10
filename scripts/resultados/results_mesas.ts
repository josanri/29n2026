/**
 * Imports official Ministerio del Interior (Infoelectoral) polling-station results (`02202611_MESA.zip`) and writes
 * normalized per-municipality census-section feeds (`secciones-<municipio>.json`) plus an index of available
 * municipalities (`secciones-indice.json`) into `public/<ELECTION>/resultados/datos/`.
 *
 * Official source (published after the general count):
 *   https://infoelectoral.interior.gob.es/
 *   (Elecciones celebradas -> Congreso -> Noviembre 2026 -> Descargar resultados por mesa -> `02202611_MESA.zip`)
 *
 * Usage:
 *   npm run resultados:mesas -- [.cache/interior/02202611_MESA.zip] [--min-secciones 2] [--municipio 28079]
 *                               [--provisional] [--dry-run]
 */
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { inflateRawSync } from 'node:zlib';
import { buildSectionFeedsFromDat } from '../../src/lib/results_mesas.ts';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const election = process.env.ELECTION || '2026/generales';
const { resultsParties } = await import(`../src/data/${election}/resultados.ts`);

const args = process.argv.slice(2);
const option = (name: string) => {
  const index = args.indexOf(name);
  return index >= 0 ? args[index + 1] : undefined;
};
const positional = args.filter((arg, index) => !arg.startsWith('--') && !['--min-secciones', '--municipio', '--out'].includes(args[index - 1] ?? ''));

const zipPath = positional[0] ?? join(root, '.cache', 'interior', '02202611_MESA.zip');
const outDir = option('--out') ?? join(root, 'public', ...election.split('/'), 'resultados', 'datos');
const minSections = Math.max(1, Number(option('--min-secciones') ?? 2) || 2);
const onlyMunicipality = option('--municipio');
const kind = args.includes('--provisional') ? 'provisional' : 'definitivo';
const dryRun = args.includes('--dry-run');

/** Minimal pure-Node ZIP reader (stored and deflate entries) for Infoelectoral archives. */
const readZipEntries = (buffer: Buffer, filter: (name: string) => boolean): Map<string, Buffer> => {
  // Locate End of Central Directory (EOCD) signature 0x06054b50 from the end of the file.
  let eocd = -1;
  for (let offset = buffer.length - 22; offset >= Math.max(0, buffer.length - 65557); offset -= 1) {
    if (buffer.readUInt32LE(offset) === 0x06054b50) {
      eocd = offset;
      break;
    }
  }
  if (eocd < 0) throw new Error('Archivo ZIP no válido: no se encuentra el directorio central.');

  const totalEntries = buffer.readUInt16LE(eocd + 10);
  let cursor = buffer.readUInt32LE(eocd + 16);
  const result = new Map<string, Buffer>();

  for (let index = 0; index < totalEntries; index += 1) {
    if (buffer.readUInt32LE(cursor) !== 0x02014b50) break;
    const method = buffer.readUInt16LE(cursor + 10);
    const compressedSize = buffer.readUInt32LE(cursor + 20);
    const nameLength = buffer.readUInt16LE(cursor + 28);
    const extraLength = buffer.readUInt16LE(cursor + 30);
    const commentLength = buffer.readUInt16LE(cursor + 32);
    const localHeaderOffset = buffer.readUInt32LE(cursor + 42);
    const name = buffer.toString('utf8', cursor + 46, cursor + 46 + nameLength);
    cursor += 46 + nameLength + extraLength + commentLength;

    if (!filter(name)) continue;
    const localNameLength = buffer.readUInt16LE(localHeaderOffset + 26);
    const localExtraLength = buffer.readUInt16LE(localHeaderOffset + 28);
    const dataStart = localHeaderOffset + 30 + localNameLength + localExtraLength;
    const slice = buffer.subarray(dataStart, dataStart + compressedSize);
    if (method === 0) result.set(name, Buffer.from(slice));
    else if (method === 8) result.set(name, inflateRawSync(slice));
    else throw new Error(`Método de compresión ZIP no soportado (${method}) en ${name}`);
  }
  return result;
};

const writeAtomicJson = (filePath: string, payload: unknown) => {
  if (dryRun) return;
  mkdirSync(dirname(filePath), { recursive: true });
  writeFileSync(`${filePath}.tmp`, JSON.stringify(payload));
  renameSync(`${filePath}.tmp`, filePath);
};

if (!existsSync(zipPath)) {
  console.error(`No existe el archivo oficial ${zipPath}.`);
  console.error('Descarga el ZIP oficial por mesa (por ejemplo 02202611_MESA.zip) desde https://infoelectoral.interior.gob.es/ y vuelve a ejecutar este comando.');
  process.exit(1);
}

console.log(`Leyendo ${zipPath}…`);
const archive = readZipEntries(readFileSync(zipPath), (name) => /^(?:.*\/)?(?:03|09|10)02\d{4}\.DAT$/i.test(name));

const findDat = (prefix: string) => {
  const entry = [...archive.entries()].find(([name]) => new RegExp(`(?:^|/)${prefix}02\\d{4}\\.DAT$`, 'i').test(name));
  if (!entry) throw new Error(`Falta el fichero ${prefix}02aamm.DAT dentro de ${zipPath}`);
  return entry[1].toString('latin1');
};

const candidaturas = findDat('03');
const mesasCommon = findDat('09');
const mesasParties = findDat('10');

const feeds = buildSectionFeedsFromDat(
  { candidaturas, mesasCommon, mesasParties },
  { catalog: resultsParties, kind, minSections },
);

const available: string[] = [];
let totalSections = 0;
let totalMesas = 0;

for (const [municipality, feed] of feeds) {
  if (onlyMunicipality && municipality !== onlyMunicipality) continue;
  available.push(municipality);
  totalSections += feed.areas.length;
  totalMesas += feed.areas.reduce((sum, area) => sum + area.mesas.length, 0);
  writeAtomicJson(join(outDir, `secciones-${municipality}.json`), feed);
}

if (!onlyMunicipality) {
  writeAtomicJson(join(outDir, 'secciones-indice.json'), available);
}

console.log(
  `${available.length} municipios, ${totalSections} secciones censales, ${totalMesas} mesas electorales${dryRun ? ' (dry-run)' : ` escritos en ${outDir}`}.`,
);
