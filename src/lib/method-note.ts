import type { Program } from './program-schema';

/** «82 páginas, fecha 2026-11-12», or only the pages when the PDF has no date (some PDFs do not say it). */
const pdfFacts = (program: Program) =>
  program.documentDate ? `${program.pageCount} páginas, fecha ${program.documentDate}` : `${program.pageCount} páginas`;

/**
 * The "Nota de método" paragraph of a party page: how the measures were obtained.
 * A program that needs its own note carries it in its JSON (`notaMetodo`), with `{pdf}` (pages and date of the PDF),
 * `{pages}`, `{n}` (measures) and `{sections}` as placeholders. Here is only the text of the programs that have none.
 */
export function methodNote(program: Program): string {
  if (program.methodNoteTemplate) {
    return program.methodNoteTemplate
      .replaceAll('{pdf}', pdfFacts(program))
      .replaceAll('{pages}', String(program.pageCount))
      .replaceAll('{n}', String(program.measures.length))
      .replaceAll('{sections}', String(program.sections.length));
  }
  if (program.measureOrigin === 'web') {
    const consulted = program.sourceDate ? `, consultadas el ${program.sourceDate}` : '';
    return `El programa se publica en fichas web oficiales${consulted}. Se conservan sus títulos y resúmenes. La categoría principal, los colectivos y las palancas son una clasificación editorial.`;
  }
  return `El texto se extrae del PDF oficial (${pdfFacts(program)}) a partir de la tipografía del documento: bloque, sección, número de medida, título y texto. La categoría principal de cada medida es una asignación editorial. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de página enlaza con el PDF original.`;
}
