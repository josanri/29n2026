/**
 * Checks of the programs at build time, so that a section of a party page never goes missing or shows broken text
 * because a program lacks a piece of data. The page of each party calls `checkPrograms()` once.
 *
 * - Errors stop the build: the page would show something broken or wrong.
 * - Warnings are printed in the build output: the page has a designed replacement, but the data is worth adding.
 *
 * A section of the party page never depends on code that each extractor must repeat. Data that can be computed
 * from the measures is computed for every program in `src/lib/` (the verbs in `verbs.ts`, the totals in
 * `programs.ts`). What an extractor or an editor must write is checked here.
 */
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { keyFindingsByParty } from '@eleccion/analysis.json';
import { downloadFileNames } from '@eleccion/download-names';
import { programPublishedOn } from '@eleccion/publicaciones';
import { withBase } from './routes';
import { announcedMeasures, publishedPrograms } from './programs';
import { QUANTIFIED_MEASURES_THRESHOLD, countQuantifiedMeasures } from './quantified-text';

// The build runs from the project folder; `import.meta.url` points into the build bundle, not into `src/lib`.
const ROOT = process.cwd();
const ELECTION_PUBLIC_DIR = 'public/2026/generales';
const BASE = withBase('/').replace(/\/$/, '');
const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

let checked = false;

export function checkPrograms(): void {
  if (checked) return;
  checked = true;
  const errors: string[] = [];
  const warnings: string[] = [];

  for (const program of publishedPrograms) {
    const id = program.id;
    // The day it came on the site: without it, the program is missing from the RSS feed.
    const publishedOn = programPublishedOn[id];
    if (!publishedOn || !ISO_DATE.test(publishedOn)) {
      errors.push(`${id}: falta su fecha de publicación (AAAA-MM-DD) en publicaciones.ts.`);
    }

    const measures = announcedMeasures(program);
    if (measures.length === 0) continue;

    // Every announced measure has something to show.
    const empty = measures.filter((measure) => !measure.title.trim() && !measure.text.trim()).map((measure) => measure.number);
    if (empty.length) errors.push(`${id}: medidas sin título ni texto: ${empty.slice(0, 10).join(', ')}`);

    // A text that starts with «. » or «, »: the extractor cut the bold title before its punctuation.
    const leadingPunctuation = measures.filter((measure) => /^\s*[.,;:]/.test(measure.text)).map((measure) => measure.number);
    if (leadingPunctuation.length) {
      errors.push(`${id}: medidas cuyo texto empieza por un signo de puntuación: ${leadingPunctuation.slice(0, 10).join(', ')}`);
    }

    // A PDF program: its official source, the PDF file of this site, the download name and a valid date.
    if (program.documentType === 'pdf') {
      if (!program.sourceUrl) errors.push(`${id}: falta «fuentePdf», la URL oficial del partido.`);
      const isLocal = program.documentUrl.startsWith(`${BASE}/`) && !/^https?:/.test(program.documentUrl);
      if (isLocal) {
        const file = join(ROOT, ELECTION_PUBLIC_DIR, program.documentUrl.slice(BASE.length));
        if (!existsSync(file)) errors.push(`${id}: no existe el PDF ${file}.`);
        if (!downloadFileNames[id]) errors.push(`${id}: falta su nombre de descarga en download-names.ts.`);
      }
      if (program.originalScanUrl) {
        const original = join(ROOT, ELECTION_PUBLIC_DIR, program.originalScanUrl.slice(BASE.length));
        if (!existsSync(original)) errors.push(`${id}: no existe el escaneo original ${original}.`);
      }
      for (const doc of program.documents ?? []) {
        const docFile = join(ROOT, ELECTION_PUBLIC_DIR, doc.file);
        if (!existsSync(docFile)) errors.push(`${id}: no existe el PDF ${docFile} del documento «${doc.title}».`);
      }
      if (!program.documentDate) warnings.push(`${id}: el PDF no tiene fecha («fechaPdf»); la ficha la omite.`);
    }
    for (const [field, value] of [['fechaPdf', program.documentDate], ['fechaFuente', program.sourceDate]] as const) {
      if (value && !ISO_DATE.test(value)) errors.push(`${id}: «${field}» no es una fecha AAAA-MM-DD: ${value}`);
    }

    // Every block and section should contain measures; empty entries split «Cómo se reparte» with 0s.
    const usedBlocks = new Set(program.measures.map((measure) => measure.blockId));
    const emptyBlocks = program.blocks.filter((block) => !usedBlocks.has(block.id)).map((block) => block.id);
    if (emptyBlocks.length) {
      warnings.push(`${id}: bloques con 0 medidas (${emptyBlocks.join(', ')}); revisa el extractor para podar bloques vacíos.`);
    }
    const usedSections = new Set(program.measures.map((measure) => measure.sectionId));
    const emptySections = program.sections.filter((section) => !usedSections.has(section.id)).map((section) => section.id);
    if (emptySections.length) {
      warnings.push(`${id}: ${emptySections.length} secciones con 0 medidas (${emptySections.slice(0, 8).join(', ')}); revisa el extractor.`);
    }

    // «Las claves»: without the editorial reading, the page builds them from the categories.
    // Colectivos y palancas se calculan por palabras clave: un programa grande con cero es un fallo del extractor.
    if (program.measures.length >= 10) {
      if (!program.measures.some((measure) => measure.targetGroupIds.length)) warnings.push(`${id}: ninguna medida tiene colectivos.`);
      if (!program.measures.some((measure) => measure.leverIds.length)) warnings.push(`${id}: ninguna medida tiene palancas.`);
    }
    const measuresWithFigures = measures.filter((measure) => measure.figures.length > 0).length;
    if (measuresWithFigures > 0 && program.figures.length === 0) {
      warnings.push(`${id}: ${measuresWithFigures} medidas tienen cifras pero falta «cifras»/«cifrasPrograma» en la cabecera.`);
    }
    if (program.figures.length > 0 && measuresWithFigures === 0) {
      warnings.push(`${id}: la cabecera tiene ${program.figures.length} cifras pero ninguna medida lleva cifras.`);
    }
    // The page says «Ninguna de las N medidas concreta cifras ni plazos» when both are zero: false if the text states
    // quantities or dates. The same rule runs for every election in `quantified-commitments.test.ts`.
    const measuresWithDeadline = measures.filter((measure) => measure.deadline).length;
    const quantifiedMeasures = countQuantifiedMeasures(measures);
    if (measuresWithFigures === 0 && measuresWithDeadline === 0 && quantifiedMeasures >= QUANTIFIED_MEASURES_THRESHOLD) {
      warnings.push(
        `${id}: 0 cifras y 0 plazos, pero ${quantifiedMeasures} medidas citan cantidades o fechas; la ficha diría «ninguna concreta cifras ni plazos» (revisar las medidas y completar cifras/plazos, o revisiones.json).`,
      );
    }
    const findings = (keyFindingsByParty as Record<string, unknown[]>)[id];
    if (!findings?.length) warnings.push(`${id}: sin «Las claves» en analysis.json; la ficha usa la versión automática.`);
  }

  if (warnings.length) console.warn(`\n[programas] ${warnings.length} avisos:\n- ${warnings.join('\n- ')}\n`);
  if (errors.length) throw new Error(`[programas] ${errors.length} errores en los datos:\n- ${errors.join('\n- ')}`);
}
