/**
 * Writes the party catalog of the mesa map: for each general election the site knows, its `resultsParties`
 * (id, acronym, color, aliases), and a merged catalog for the other election types (municipales, europeas,
 * cabildos), so that one party has the same id and color in every election.
 *
 * Usage (called by `build.py`): node scripts/mapas/mesas/catalogo.ts <out.json>
 */
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

/** Infoelectoral period (YYYYMM) of each general election, and the folder of its data in `src/data`. */
const GENERALES: Record<string, string> = {
  '197706': '1977/generales',
  '197903': '1979/generales',
  '198210': '1982/generales',
  '198606': '1986/generales',
  '198910': '1989/generales',
  '199306': '1993/generales',
  '199603': '1996/generales',
  '200003': '2000/generales',
  '200403': '2004/generales',
  '200803': '2008/generales',
  '201111': '2011/generales',
  '201512': '2015/generales',
  '201606': 'repeticiones/2016/generales',
  '201904': '2019/generales',
  '201911': 'repeticiones/2019/generales',
  '202307': '2023/generales',
};

interface Party {
  id: string;
  acronym: string;
  name: string;
  color?: string;
  aliases: string[];
}

const pick = (p: Party) => ({ id: p.id, acronym: p.acronym, name: p.name, color: p.color ?? null, aliases: p.aliases });

const byPeriod: Record<string, ReturnType<typeof pick>[]> = {};
const merged = new Map<string, ReturnType<typeof pick>>();
for (const [period, folder] of Object.entries(GENERALES)) {
  const url = pathToFileURL(join(root, 'src', 'data', ...folder.split('/'), 'resultados.ts')).href;
  const { resultsParties } = (await import(url)) as { resultsParties: Party[] };
  byPeriod[period] = resultsParties.map(pick);
  // Later elections come last: their color wins, the aliases add up.
  for (const party of resultsParties) {
    const known = merged.get(party.id);
    merged.set(party.id, {
      ...pick(party),
      color: party.color ?? known?.color ?? null,
      aliases: [...new Set([...(known?.aliases ?? []), ...party.aliases])],
    });
  }
}

/**
 * Acronyms that the Infoelectoral files use in other elections (municipales, europeas) for parties of the catalog,
 * where the general-election data of the site has no alias (from 2015 the site matches by acronym only).
 */
const EXTRA_ALIASES: Record<string, string[]> = {
  cs: ['CS', "C'S", 'CIUDADANOS', 'C.S'],
  'unidas-podemos': ['PODEMOS', 'UNIDAS PODEMOS', 'UNIDOS PODEMOS', 'PODEMOS-IU', 'PODEMOS-IU-EQUO'],
};
for (const [id, aliases] of Object.entries(EXTRA_ALIASES)) {
  const party = merged.get(id);
  if (party) party.aliases = [...new Set([...party.aliases, ...aliases])];
}

const out = process.argv[2];
if (!out) throw new Error('Uso: node scripts/mapas/mesas/catalogo.ts <salida.json>');
writeFileSync(out, JSON.stringify({ generales: byPeriod, comun: [...merged.values()] }));
console.log(`${Object.keys(byPeriod).length} generales, ${merged.size} partidos en el catálogo común`);
