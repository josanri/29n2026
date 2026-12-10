/**
 * Builds the votes of the plenary of the Congress for each legislature (`src/lib/congress-legislatures.ts`):
 *   src/data/congreso/<legislatura>/votaciones.json   every vote, with the votes of each party (the pages read it)
 *   src/data/congreso/<legislatura>/diputados.json    the vote, group and seat of each deputy (to draw the Congress)
 *
 * Input, in `.cache/congreso/` (not in git; see `docs/votaciones-congreso.md` to download it again):
 *   votaciones-<legislatura>.json   every vote, with the vote, the group and the seat of each deputy
 *   diputados-xv.json               the deputies of the XV, with the list that elected them ({ activos, baja })
 *   diputados-x-xiv.json            the deputies of the X to XIV ({ X: [...], XI: [...] … })
 *
 *   node scripts/congreso/votaciones.ts [--legislatura xiv]
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { parseArgs } from 'node:util';
import { LEGISLATURES, type LegislatureConfig } from '../../src/lib/congress-legislatures.ts';
import { blocOfVote, type CongressDeputiesFile, type CongressVote, type CongressVotesFile, type VoteCounts } from '../../src/lib/congress-votes.ts';

const { values } = parseArgs({ options: { legislatura: { type: 'string' } } });

/** The browser saves the result of a script as a JSON string: the file can hold JSON inside a JSON string. */
const readJson = (path: string) => {
  const value = JSON.parse(readFileSync(path, 'utf8'));
  return typeof value === 'string' ? JSON.parse(value) : value;
};

interface RawVote {
  dia: string;
  sesion: number;
  numero: number;
  titulo: string;
  texto: string;
  subTitulo: string;
  subTexto: string;
  totales: { afavor: number; enContra: number; abstenciones: number; noVotan: number };
  /** Flat quads: deputy, group, vote and seat indexes (triples, without the seat, in the first download). */
  v: number[];
}

interface RawDump {
  fuente: string;
  descargado: string;
  completo: boolean;
  errores: string[];
  imagenes?: string[];
  diputados: string[];
  grupos: string[];
  votos: string[];
  asientos?: string[];
  votaciones: RawVote[];
}

interface DeputyRow {
  NOMBRE: string;
  FORMACIONELECTORAL: string;
  CIRCUNSCRIPCION: string;
}

const VOTE_INDEX: Record<string, number> = { Sí: 0, No: 1, Abstención: 2, 'No vota': 3 };
const VOTE_CHAR = ['S', 'N', 'A', 'X'];
const clean = (text: string) => text.replace(/\s+/g, ' ').trim();
/** «Cuesta Rodríguez, María del Socorro» and «Cuesta Rodríguez, María» are one deputy: surnames and first name. */
const looseName = (name: string) => {
  const [surnames, given = ''] = name.split(',');
  return `${surnames.trim()}, ${given.trim().split(/\s+/)[0]}`.toLowerCase();
};

function deputyRows(config: LegislatureConfig): DeputyRow[] {
  if (config.id === 'xv') {
    const file: { activos: DeputyRow[]; baja: DeputyRow[] } = readJson('.cache/congreso/diputados-xv.json');
    return [...file.baja, ...file.activos];
  }
  const file: Record<string, DeputyRow[]> = readJson('.cache/congreso/diputados-x-xiv.json');
  return file[config.roman] ?? [];
}

function build(config: LegislatureConfig) {
  const input = `.cache/congreso/votaciones-${config.id}.json`;
  if (!existsSync(input)) {
    console.log(`${config.roman}: no hay ${input}`);
    return;
  }
  const raw: RawDump = readJson(input);
  const label = `${config.roman}:`;
  if (!raw.completo) console.warn(`${label} aviso: la descarga no terminó (completo: false).`);
  if (raw.errores.length) console.warn(`${label} ${raw.errores.length} errores en la descarga:\n  ${raw.errores.join('\n  ')}`);
  if (raw.imagenes?.length) console.log(`${label} ${raw.imagenes.length} días solo con imagen (votaciones por llamamiento).`);

  const rows = deputyRows(config);
  const exact = new Map(rows.map((row) => [row.NOMBRE.trim(), row]));
  const loose = new Map(rows.map((row) => [looseName(row.NOMBRE), row]));
  const rowOf = (name: string) => exact.get(name) ?? loose.get(looseName(name));

  const voteIndex = raw.votos.map((text) => {
    const index = VOTE_INDEX[text];
    if (index === undefined) throw new Error(`Voto desconocido: «${text}»`);
    return index;
  });
  const stride = raw.asientos ? 4 : 3;
  const blocIds = config.blocs.map((bloc) => bloc.id);
  for (const group of raw.grupos) {
    if (group && !config.groups[group] && !config.split.includes(group)) console.warn(`${label} grupo sin partido: «${group}» (se separa por listas)`);
  }

  // Deputies of a split group (or without a group) that no list placed: they count as «otros».
  const unplaced = new Map<string, number>();
  const inSplitGroups = new Set<string>();
  const votes: CongressVote[] = [];
  const deputies: CongressDeputiesFile['diputados'] = [];
  const deputyIndex = new Map<string, number>();
  const voteStrings: string[][] = [];
  const seen = new Set<string>();

  const sorted = [...raw.votaciones].sort((a, b) => a.dia.localeCompare(b.dia) || a.sesion - b.sesion || a.numero - b.numero);
  for (const vote of sorted) {
    const fecha = `${vote.dia.slice(0, 4)}-${vote.dia.slice(4, 6)}-${vote.dia.slice(6, 8)}`;
    const id = `${fecha}-s${vote.sesion}-v${vote.numero}`;
    if (seen.has(id)) continue;
    seen.add(id);
    const voteNumber = votes.length;
    const blocs = blocIds.map(() => null as VoteCounts | null);
    const chars: string[] = [];
    for (let i = 0; i < vote.v.length; i += stride) {
      const name = raw.diputados[vote.v[i]].trim();
      const group = raw.grupos[vote.v[i + 1]];
      const choice = voteIndex[vote.v[i + 2]];
      const seat = raw.asientos ? raw.asientos[vote.v[i + 3]] : '';
      const row = rowOf(name);
      const bloc = blocOfVote(config, group, name, row?.FORMACIONELECTORAL);
      if (bloc === 'otros' && !config.groups[group]) {
        const key = `${name} (${row?.FORMACIONELECTORAL ?? 'sin lista'}, ${group || 'sin grupo'})`;
        unplaced.set(key, (unplaced.get(key) ?? 0) + 1);
      }
      if (config.split.includes(group)) inSplitGroups.add(bloc);
      const index = blocIds.indexOf(bloc);
      if (index === -1) throw new Error(`${label} el partido «${bloc}» no está en los bloques`);
      const counts = (blocs[index] ??= [0, 0, 0, 0]);
      counts[choice]++;

      let d = deputyIndex.get(name);
      if (d === undefined) {
        d = deputies.length;
        deputyIndex.set(name, d);
        deputies.push({
          nombre: name,
          ...(row ? { lista: row.FORMACIONELECTORAL, circunscripcion: row.CIRCUNSCRIPCION } : {}),
          tramos: [],
        });
      }
      const spans = deputies[d].tramos;
      const lastSpan = spans.at(-1);
      if (!lastSpan || lastSpan.grupo !== group || lastSpan.bloque !== bloc || lastSpan.asiento !== seat) {
        spans.push({ desde: voteNumber, grupo: group, bloque: bloc, asiento: seat });
      }
      chars[d] = VOTE_CHAR[choice];
    }
    voteStrings.push(chars);
    const t = vote.totales;
    votes.push({
      id,
      fecha,
      sesion: vote.sesion,
      numero: vote.numero,
      titulo: clean(vote.titulo),
      texto: clean(vote.texto),
      subtitulo: clean(vote.subTitulo),
      punto: clean(vote.subTexto),
      totales: [t.afavor, t.enContra, t.abstenciones, t.noVotan],
      b: blocs,
    });
  }

  const dir = `src/data/congreso/${config.id}`;
  mkdirSync(dir, { recursive: true });
  // The days whose ZIP has only images. The first download (XV without seats) did not keep them: the days without votes.
  const withVotes = new Set(raw.votaciones.map((vote) => vote.dia));
  const imageDays = raw.imagenes ? raw.imagenes.map((entry) => entry.slice(0, 8)) : (raw as { dias?: string[] }).dias?.filter((day) => !withVotes.has(day)) ?? [];
  const soloImagen = [...new Set(imageDays)].sort().map((day) => `${day.slice(0, 4)}-${day.slice(4, 6)}-${day.slice(6, 8)}`);
  const votesFile: CongressVotesFile = {
    legislatura: config.id,
    fuente: raw.fuente,
    descargado: raw.descargado,
    ...(soloImagen.length ? { soloImagen } : {}),
    separados: blocIds.filter((bloc) => inSplitGroups.has(bloc)),
    otros: deputies.filter((deputy) => deputy.tramos.some((span) => span.bloque === 'otros')).map(({ nombre, lista }) => ({ nombre, ...(lista ? { lista } : {}) })),
    bloques: blocIds,
    votaciones: votes,
  };
  const deputiesFile: CongressDeputiesFile = {
    legislatura: config.id,
    diputados: deputies,
    votos: voteStrings.map((chars) => Array.from({ length: deputies.length }, (_, d) => chars[d] ?? '.').join('')),
  };
  const votesJson = `${JSON.stringify(votesFile)}\n`;
  const deputiesJson = `${JSON.stringify(deputiesFile)}\n`;
  writeFileSync(`${dir}/votaciones.json`, votesJson);
  writeFileSync(`${dir}/diputados.json`, deputiesJson);

  const kb = (text: string) => `${(Buffer.byteLength(text) / 1024).toFixed(0)} KB`;
  console.log(
    `${label} ${votes.length} votaciones (${votes[0]?.fecha} a ${votes.at(-1)?.fecha}), ${deputies.length} diputados; ` +
      `votaciones.json ${kb(votesJson)}, diputados.json ${kb(deputiesJson)}${raw.asientos ? '' : ' (sin asientos)'}`,
  );
  if (unplaced.size) {
    console.log(`${label} diputados que cuentan como «otros»:`);
    for (const [key, count] of unplaced) console.log(`  ${key}: ${count} votaciones`);
  }
}

for (const config of LEGISLATURES) {
  if (values.legislatura && values.legislatura !== config.id) continue;
  build(config);
}
