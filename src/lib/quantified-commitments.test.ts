/**
 * Rule: a program whose measures state quantities or dates must not reach the page with 0 figures and 0 deadlines,
 * because the page would say «Ninguna de las N medidas concreta cifras ni plazos». It runs on the program files of
 * every election (not only 2026, which `program-checks.ts` covers at build time). The figures that
 * `src/data/2026/generales/revisiones.json` adds count as figures.
 *
 * A program that really states no commitment (only context figures) goes in REVIEWED. A program with a known gap
 * goes in PENDING until its figures and deadlines are written. Never add a program to a list without reading it.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { QUANTIFIED_MEASURES_THRESHOLD, countQuantifiedMeasures } from './quantified-text';

/** Read in full: its numbers are context data (statistics, plan names, ages), not commitments. */
const REVIEWED = new Set<string>([
  '2015/municipales/pnv',
  '2023/autonomicas/navarra/vox',
  '2024/europeas/pacma',
]);

/** Known gap: the program has commitments with figures or deadlines that are not written yet. */
const PENDING = new Set<string>([]);

type RawProgram = { id: string; medidas: { titulo?: string; texto?: string; cifras?: string[]; plazo?: string | null }[] };

const DATA = join(process.cwd(), 'src', 'data');

const programFiles = (dir: string): string[] =>
  readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return programFiles(path);
    return /[\\/]programas$/.test(dir) && entry.name.endsWith('.json') ? [path] : [];
  });

const readJson = (file: string) => JSON.parse(readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
const review = readJson(join(DATA, '2026', 'generales', 'revisiones.json')) as Record<string, { cifras?: Record<string, string[]> }>;

const key = (file: string) => file.slice(DATA.length + 1).replace(/\\/g, '/').replace('/programas/', '/').replace(/\.json$/, '');

describe('programs that state quantities or dates', () => {
  const flagged = programFiles(DATA).flatMap((file) => {
    const program = readJson(file) as RawProgram;
    if (!Array.isArray(program.medidas) || program.medidas.length === 0) return [];
    const withReviewFigures = key(file).startsWith('2026/generales/') && Object.keys(review[program.id]?.cifras ?? {}).length > 0;
    const hasFigures = withReviewFigures || program.medidas.some((measure) => measure.cifras?.length);
    const hasDeadline = program.medidas.some((measure) => measure.plazo);
    if (hasFigures || hasDeadline) return [];
    const quantified = countQuantifiedMeasures(program.medidas.map((measure) => ({ title: measure.titulo, text: measure.texto })));
    return quantified >= QUANTIFIED_MEASURES_THRESHOLD ? [key(file)] : [];
  });

  it('has no program with 0 figures and 0 deadlines that was not read', () => {
    expect(flagged.filter((name) => !REVIEWED.has(name) && !PENDING.has(name))).toEqual([]);
  });

  it('keeps the lists clean: each program in them still needs to be there', () => {
    const stale = [...REVIEWED, ...PENDING].filter((name) => !flagged.includes(name) && existsSync(join(DATA, ...name.split('/').slice(0, -1), 'programas', `${name.split('/').at(-1)}.json`)));
    expect(stale).toEqual([]);
  });
});
