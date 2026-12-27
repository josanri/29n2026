/**
 * Translations into Spanish of programs written in another language (Catalan, Galician, Basque…).
 *
 * The original text is always the one that counts. A translation is a separate layer, marked as such: it lives in
 * `src/data/<año>/<tipo>/traducciones/<partido>.json`, it never replaces the original, and each file says how it was made.
 * Build steps: `scripts/traducir.py preparar` cuts the measures in chunks, one model translates, a second model
 * reviews, `scripts/traducir.py unir` joins the result and checks it (same measures, same figures).
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { z } from 'astro/zod';
import { DEFAULT_ELECTION_ID } from './routes';

const translationSchema = z.object({
  id: z.string(),
  /** Language of the original program, in Spanish: «catalán». */
  idiomaOrigen: z.string(),
  /** `revisada`: translated by one model and reviewed by a second one. `automatica`: not reviewed. Never «oficial». */
  estado: z.enum(['automatica', 'revisada']),
  fecha: z.string(),
  archivo: z.string().optional(),
  medidas: z.record(z.string(), z.object({ titulo: z.string().min(1), texto: z.string() })),
  /** Titles of blocks and sections, and the short quotes of «Los números del programa», by their original text or id. */
  bloques: z.record(z.string(), z.string()).optional(),
  secciones: z.record(z.string(), z.string()).optional(),
  citas: z.record(z.string(), z.string()).optional(),
  /** The motto of each block («Bloc I. …»), by block id. */
  lemas: z.record(z.string(), z.string()).optional(),
});

export type Translation = z.infer<typeof translationSchema>;

const translationsByElection = new Map<string, Map<string, Translation>>();

function loadElectionTranslations(electionId: string): Map<string, Translation> {
  const cached = translationsByElection.get(electionId);
  if (cached) return cached;
  const map = new Map<string, Translation>();
  const dir = join(process.cwd(), 'src', 'data', ...electionId.split('/'), 'traducciones');
  if (existsSync(dir)) {
    for (const name of readdirSync(dir)) {
      if (!name.endsWith('.json')) continue;
      const translation = translationSchema.parse(JSON.parse(readFileSync(join(dir, name), 'utf8').replace(/^\uFEFF/, '')));
      map.set(translation.id, translation);
    }
  }
  translationsByElection.set(electionId, map);
  return map;
}

const getTranslation = (programId: string, electionId: string = DEFAULT_ELECTION_ID) =>
  loadElectionTranslations(electionId).get(programId);

export const hasTranslation = (programId: string, electionId: string = DEFAULT_ELECTION_ID) =>
  Boolean(getTranslation(programId, electionId));

export function translationNotice(translation: Translation): string {
  const unreviewed = translation.estado === 'automatica' ? ' Sin revisar.' : '';
  return `Traducción automática, no oficial.${unreviewed} Si hay diferencias, vale el original en ${translation.idiomaOrigen}.`;
}

/** The translation of one measure, with the notice that goes with it, or `null`. */
export function translationOf(programId: string, measureNumber: number, electionId: string = DEFAULT_ELECTION_ID) {
  const translation = getTranslation(programId, electionId);
  const measure = translation?.medidas[String(measureNumber)];
  if (!translation || !measure) return null;
  return { title: measure.titulo, text: measure.texto, notice: translationNotice(translation), language: translation.idiomaOrigen };
}

/** The language of the original and the notice of the translation of a program, or `null` when it has none. */
export function translationInfo(programId: string, electionId: string = DEFAULT_ELECTION_ID) {
  const translation = getTranslation(programId, electionId);
  return translation ? {
    language: translation.idiomaOrigen,
    notice: translationNotice(translation),
    file: translation.archivo,
  } : null;
}

/** Same cut as the short title of a measure in the extractors: 125 characters at most, with «…». */
const shortTitle = (title: string) => {
  const text = title.trim().replace(/[ .]+$/, '');
  if (text.length <= 125) return text;
  const head = text.slice(0, 122);
  const space = head.lastIndexOf(' ');
  return `${space > 0 ? head.slice(0, space) : head}…`;
};

export const translatedBlockTitle = (programId: string, blockId: number, electionId: string = DEFAULT_ELECTION_ID) =>
  getTranslation(programId, electionId)?.bloques?.[String(blockId)] ?? null;
export const translatedBlockMotto = (programId: string, blockId: number, electionId: string = DEFAULT_ELECTION_ID) =>
  getTranslation(programId, electionId)?.lemas?.[String(blockId)] ?? null;
export const translatedSectionTitle = (programId: string, sectionId: string, electionId: string = DEFAULT_ELECTION_ID) =>
  getTranslation(programId, electionId)?.secciones?.[sectionId] ?? null;
export const translatedQuote = (programId: string, quote: string, electionId: string = DEFAULT_ELECTION_ID) =>
  getTranslation(programId, electionId)?.citas?.[quote] ?? null;
/** The short title of a measure in Spanish, as the map and the tooltips show it. */
export const translatedPhraseTitle = (programId: string, measureNumber: number, electionId: string = DEFAULT_ELECTION_ID) => {
  const title = getTranslation(programId, electionId)?.medidas[String(measureNumber)]?.titulo;
  return title ? shortTitle(title) : null;
};
