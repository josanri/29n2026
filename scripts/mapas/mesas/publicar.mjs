// Copies the mesa map of some elections from the build (`.cache/mapa-mesas/site/`, `npm run mapas:mesas`) into
// `public/mapas/mesas/`, the folder that the results pages read: the results of each election, the geometry packs that
// they use, the names and the boxes of the towns (for the search) and an index with only these elections. The own base
// map (`fondo/`) is not copied: the site uses the OpenStreetMap tile server.
//
//   node scripts/mapas/mesas/publicar.mjs 02202307 03202307
//   node scripts/mapas/mesas/publicar.mjs --generales     (every Congress and Senate election: the «Histórico» of the map)
//   node scripts/mapas/mesas/publicar.mjs --todas        (every election with mesa data)
//
// The folder is written again from the start, so an election that leaves the list leaves the folder.
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

const root = resolve(import.meta.dirname, '../../..');
const source = join(root, '.cache/mapa-mesas/site');
const target = join(root, 'public/mapas/mesas');

const args = process.argv.slice(2);
const all = args.includes('--todas');
const generales = args.includes('--generales');
const ids = args.filter((arg) => !arg.startsWith('--'));
if (!ids.length && !all && !generales) {
  console.error('Uso: node scripts/mapas/mesas/publicar.mjs --todas | --generales | <id de elección>…');
  process.exit(1);
}
if (!existsSync(join(source, 'elecciones/index.json'))) {
  console.error(`No está ${source}: ejecuta antes «npm run mapas:mesas».`);
  process.exit(1);
}

const index = JSON.parse(readFileSync(join(source, 'elecciones/index.json'), 'utf8'));
for (const item of index) {
  if ((all || (generales && ['Congreso', 'Senado'].includes(item.tipo))) && !ids.includes(item.id)) ids.push(item.id);
}
const chosen = ids.map((id) => {
  const entry = index.find((item) => item.id === id);
  if (!entry) throw new Error(`La elección ${id} no está en ${source}/elecciones/index.json`);
  return entry;
});

rmSync(target, { recursive: true, force: true });
mkdirSync(join(target, 'elecciones'), { recursive: true });
for (const entry of chosen) cpSync(join(source, 'elecciones', `${entry.id}.json.gz`), join(target, 'elecciones', `${entry.id}.json.gz`));
for (const name of new Set(chosen.map((entry) => entry.geometria))) {
  cpSync(join(source, 'geometria', name), join(target, 'geometria', name), { recursive: true });
}
for (const name of ['municipios.json', 'municipios-zonas.json']) cpSync(join(source, name), join(target, name));
writeFileSync(join(target, 'elecciones/index.json'), `${JSON.stringify(chosen)}\n`);

console.log(`public/mapas/mesas: ${chosen.map((entry) => `${entry.id} (${entry.geometria})`).join(', ')}`);
