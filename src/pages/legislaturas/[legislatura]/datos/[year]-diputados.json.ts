/**
 * Deputy-by-deputy votes for one year of one legislature, used by the vote detail page
 * (`/legislaturas/<id>/votacion/?id=<voteId>`) to draw the Congress hemicycle and list every deputy.
 *
 * Reads `src/data/congreso/<id>/diputados.json` on demand (not eagerly bundled) and slices only
 * the votes and active deputies of that year so each JSON file stays small (~30 KB gzipped).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { APIRoute, GetStaticPaths } from 'astro';
import type { CongressDeputiesFile } from '@/lib/congress-votes';
import { legislatureVotes, legislatureVotesById } from '@/lib/congress-votes-data';

const deputiesCache = new Map<string, CongressDeputiesFile>();

const loadDeputiesFile = (legislatureId: string): CongressDeputiesFile => {
  let cached = deputiesCache.get(legislatureId);
  if (!cached) {
    const filePath = join(process.cwd(), 'src', 'data', 'congreso', legislatureId, 'diputados.json');
    cached = JSON.parse(readFileSync(filePath, 'utf8')) as CongressDeputiesFile;
    deputiesCache.set(legislatureId, cached);
  }
  return cached;
};

export interface YearDeputy {
  /** Full name («Apellidos, Nombre»). */
  n: string;
  /** Constituency («Madrid», «Barcelona»…), if present. */
  c?: string;
  /** Spans `[fromLocalVoteIndex, group, blocId, seatCode]` covering this year. */
  t: [number, string, string, string][];
}

export interface YearDeputiesPayload {
  /** Vote ids in this year, matching the order of `votos`. */
  ids: string[];
  diputados: YearDeputy[];
  /** One string per vote in `ids`, one character per deputy in `diputados` (`S`, `N`, `A`, `X`, `.`). */
  votos: string[];
}

export const getStaticPaths: GetStaticPaths = () =>
  legislatureVotes.flatMap((legislature) => legislature.years.map((year) => ({ params: { legislatura: legislature.config.id, year } })));

export const GET: APIRoute = ({ params }) => {
  const legislature = legislatureVotesById(params.legislatura!)!;
  const year = params.year!;
  const deputiesFile = loadDeputiesFile(legislature.config.id);

  // Collect the indices of the votes belonging to `year`.
  const voteIndices: number[] = [];
  const ids: string[] = [];
  legislature.file.votaciones.forEach((vote, index) => {
    if (vote.fecha.startsWith(year)) {
      voteIndices.push(index);
      ids.push(vote.id);
    }
  });

  // Determine which deputies participated in at least one vote of this year.
  const activeDeputyIndices: number[] = [];
  for (let d = 0; d < deputiesFile.diputados.length; d++) {
    let active = false;
    for (const vIdx of voteIndices) {
      const ch = deputiesFile.votos[vIdx]?.[d];
      if (ch && ch !== '.') {
        active = true;
        break;
      }
    }
    if (active) activeDeputyIndices.push(d);
  }

  // Build compact spans relative to the local vote indices [0..voteIndices.length-1].
  const firstVoteIdx = voteIndices[0] ?? 0;
  const lastVoteIdx = voteIndices.at(-1) ?? 0;
  const diputados: YearDeputy[] = activeDeputyIndices.map((dIdx) => {
    const dep = deputiesFile.diputados[dIdx];
    // Find the last span starting at or before `firstVoteIdx`, plus any span inside `(firstVoteIdx, lastVoteIdx]`.
    let baseTramo = dep.tramos[0];
    const localSpans: [number, string, string, string][] = [];
    for (const tramo of dep.tramos) {
      if (tramo.desde <= firstVoteIdx) {
        baseTramo = tramo;
      } else if (tramo.desde <= lastVoteIdx) {
        // Find the first local index whose global vote index >= tramo.desde.
        const localIdx = voteIndices.findIndex((vi) => vi >= tramo.desde);
        if (localIdx >= 0) {
          const prev = localSpans.at(-1);
          if (!prev || prev[1] !== tramo.grupo || prev[2] !== tramo.bloque || prev[3] !== tramo.asiento) {
            localSpans.push([localIdx, tramo.grupo, tramo.bloque, tramo.asiento]);
          }
        }
      } else {
        break;
      }
    }
    const initial: [number, string, string, string] = [0, baseTramo.grupo, baseTramo.bloque, baseTramo.asiento];
    const spans = localSpans.length > 0 && localSpans[0][0] === 0 ? localSpans : [initial, ...localSpans];
    // Deduplicate consecutive spans with identical (grupo, bloque, asiento).
    const deduped: [number, string, string, string][] = [];
    for (const span of spans) {
      const prev = deduped.at(-1);
      if (!prev || prev[1] !== span[1] || prev[2] !== span[2] || prev[3] !== span[3]) deduped.push(span);
    }
    const entry: YearDeputy = { n: dep.nombre, t: deduped };
    if (dep.circunscripcion) entry.c = dep.circunscripcion;
    return entry;
  });

  // Slice each vote string down to `activeDeputyIndices`.
  const votos = voteIndices.map((vIdx) => {
    const row = deputiesFile.votos[vIdx] ?? '';
    let out = '';
    for (const dIdx of activeDeputyIndices) out += row[dIdx] ?? '.';
    return out;
  });

  const payload: YearDeputiesPayload = { ids, diputados, votos };
  return new Response(JSON.stringify(payload), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
