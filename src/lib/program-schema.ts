/**
 * Schema of one program file in `src/data/<año>/<tipo>/programas/*.json`.
 *
 * The JSON files use Spanish keys because the Python scripts in `scripts/` write them.
 * This schema validates each file at build time and maps the keys to the English
 * domain model. Code outside this file never sees a Spanish key.
 */
import { z } from 'astro/zod';
import { DEFAULT_ELECTION_ID, withElectionBase, withSiteBase } from '@/lib/routes';

const measureSchema = z
  .object({
    n: z.number(),
    bloque: z.number(),
    seccion: z.string(),
    pagina: z.number().optional(),
    subapartado: z.number().nullable(),
    titulo: z.string(),
    tituloFrase: z.string(),
    texto: z.string(),
    oculta: z.boolean(),
    categoria: z.string(),
    colectivos: z.array(z.string()),
    palancas: z.array(z.string()),
    territorios: z.array(z.string()),
    cifras: z.array(z.string()),
    plazo: z.string().nullable(),
    deroga: z.string().nullable(),
    fuente: z.string().optional(),
  })
  .transform((raw) => ({
    number: raw.n,
    blockId: raw.bloque,
    sectionId: raw.seccion,
    page: raw.pagina,
    subsectionIndex: raw.subapartado,
    title: raw.titulo,
    phraseTitle: raw.tituloFrase,
    text: raw.texto,
    /** `true` when the program reserves the number for a measure it has not announced yet. */
    isPending: raw.oculta,
    categoryId: raw.categoria,
    targetGroupIds: raw.colectivos,
    leverIds: raw.palancas,
    territories: raw.territorios,
    figures: raw.cifras,
    deadline: raw.plazo,
    repeals: raw.deroga,
    sourceUrl: raw.fuente,
  }));

const blockSchema = z
  .object({
    id: z.number(),
    titulo: z.string(),
    lema: z.string(),
    cita: z.string(),
    intro: z.string(),
    pagina: z.number().optional(),
  })
  .transform((raw) => ({
    id: raw.id,
    title: raw.titulo,
    motto: raw.lema,
    quote: raw.cita,
    intro: raw.intro,
    page: raw.pagina,
  }));

const sectionSchema = z
  .object({
    id: z.string(),
    bloque: z.number(),
    titulo: z.string(),
    tituloFrase: z.string(),
    intro: z.string(),
    pagina: z.number().optional(),
    subapartados: z.array(z.object({ titulo: z.string(), intro: z.string() })),
  })
  .transform((raw) => ({
    id: raw.id,
    blockId: raw.bloque,
    title: raw.titulo,
    phraseTitle: raw.tituloFrase,
    intro: raw.intro,
    page: raw.pagina,
    subsections: raw.subapartados.map(({ titulo, intro }) => ({ title: titulo, intro })),
  }));

const keyFigureSchema = z
  .object({
    valor: z.string(),
    unidad: z.string(),
    texto: z.string(),
    contexto: z.string().optional(),
    medida: z.number(),
  })
  .transform((raw) => ({
    value: raw.valor,
    unit: raw.unidad,
    text: raw.texto,
    context: raw.contexto,
    measureNumber: raw.medida,
  }));

const deadlineSchema = z
  .object({ plazo: z.string(), texto: z.string(), medida: z.number() })
  .transform((raw) => ({ deadline: raw.plazo, text: raw.texto, measureNumber: raw.medida }));

export function createProgramSchema(electionId: string = DEFAULT_ELECTION_ID) {
  const resolveAsset = (path: string) =>
    path.startsWith(`/${electionId}/`) ? withSiteBase(path) : withElectionBase(electionId, path);

  return z
    .object({
      id: z.string(),
      partido: z.string(),
      siglas: z.string(),
      seo: z.object({ titulo: z.string(), descripcion: z.string() }).optional(),
      resumenEditorial: z.boolean().optional(),
      comunidad: z.string().optional(),
      /** The ids of its lists in the results, when they are not its id (20D 2015 cut the acronyms: `x-recortes-ce`). */
      resultados: z.array(z.string()).optional(),
      observaciones: z.array(z.string()).optional(),
      /** The «Nota de método» of the program; `{pdf}` is the pages and date of the PDF, `{n}` the number of measures. */
      notaMetodo: z.string().optional(),
      vacio: z.boolean().optional(),
      coalicion: z.boolean().optional(),
      color: z.string(),
      colorClaro: z.string(),
      programa: z.string(),
      subtitulo: z.string(),
      elecciones: z.string().optional(),
      pdf: z.string(),
      fuentePdf: z.string().optional(),
      paginas: z.number().optional(),
      fechaPdf: z.string().optional(),
      fechaFuente: z.string().optional(),
      tipoDocumento: z.enum(['pdf', 'web']).optional(),
      origenMedidas: z.enum(['pdf', 'web']).optional(),
      /** `true` when the document comes from a third party: the party page does not call it official. */
      fuenteNoOficial: z.boolean().optional(),
      /** The scan exactly as the archive or library gave it, next to the optimized PDF of `pdf`. */
      pdfOriginal: z.string().optional(),
      /** The thanks to the archive or library that gave the document: the party page shows it in its own box. */
      agradecimiento: z.string().optional(),
      logotipoAgradecimiento: z.object({ imagen: z.string(), nombre: z.string() }).optional(),
      unidadMedida: z.string().optional(),
      unidadMedidas: z.string().optional(),
      pdfResumen: z.string().optional(),
      /** A program published as several PDF (D21): the reader picks one in a dialog. */
      documentos: z
        .array(z.object({ titulo: z.string(), pdf: z.string(), nombreDescarga: z.string(), paginas: z.number().optional() }))
        .optional(),
      presentacion: z.object({ titulo: z.string(), texto: z.string() }),
      cifras: z.array(keyFigureSchema),
      plazos: z.array(deadlineSchema),
      ordenPlazos: z.array(z.string()),
      verbos: z.array(z.object({ verbo: z.string(), n: z.number() })),
      bloques: z.array(blockSchema),
      secciones: z.array(sectionSchema),
      medidas: z.array(measureSchema),
    })
    .transform((raw) => ({
      id: raw.id,
      partyName: raw.partido,
      acronym: raw.siglas,
      seo: raw.seo && { title: raw.seo.titulo, description: raw.seo.descripcion },
      hasMeasureSummaries: raw.resumenEditorial ?? false,
      region: raw.comunidad,
      resultsIds: raw.resultados ?? [],
      notes: raw.observaciones ?? [],
      methodNoteTemplate: raw.notaMetodo,
      /** `false` when the party has not published a program yet. */
      hasProgram: !raw.vacio,
      hasDocument: Boolean(raw.pdf),
      isCoalition: raw.coalicion ?? false,
      color: raw.color,
      lightColor: raw.colorClaro,
      programName: raw.programa,
      subtitle: raw.subtitulo,
      election: raw.elecciones,
      documentUrl: resolveAsset(raw.pdf),
      sourceUrl: raw.fuentePdf,
      unofficialSource: raw.fuenteNoOficial ?? false,
      originalScanUrl: raw.pdfOriginal ? resolveAsset(raw.pdfOriginal) : undefined,
      acknowledgement: raw.agradecimiento,
      acknowledgementLogo: raw.logotipoAgradecimiento && {
        url: raw.logotipoAgradecimiento.imagen.startsWith('/agradecimientos/')
          ? withSiteBase(raw.logotipoAgradecimiento.imagen)
          : resolveAsset(raw.logotipoAgradecimiento.imagen),
        alt: raw.logotipoAgradecimiento.nombre,
      },
      pageCount: raw.paginas,
      documentDate: raw.fechaPdf,
      sourceDate: raw.fechaFuente,
      documentType: raw.tipoDocumento ?? 'pdf',
      measureOrigin: raw.origenMedidas ?? 'pdf',
      measureUnit: raw.unidadMedida ?? 'medida',
      measureUnitPlural: raw.unidadMedidas ?? 'medidas',
      summaryUrl: raw.pdfResumen ? resolveAsset(raw.pdfResumen) : raw.pdfResumen,
      documents: (raw.documentos ?? []).map((doc) => ({
        title: doc.titulo,
        url: resolveAsset(doc.pdf),
        file: doc.pdf,
        downloadName: doc.nombreDescarga,
        pageCount: doc.paginas,
      })),
      introduction: { title: raw.presentacion.titulo, text: raw.presentacion.texto },
      figures: raw.cifras,
      deadlines: raw.plazos,
      deadlineOrder: raw.ordenPlazos,
      verbs: raw.verbos.map(({ verbo, n }) => ({ verb: verbo, count: n })),
      blocks: raw.bloques,
      sections: raw.secciones,
      measures: raw.medidas,
    }));
}

export const programSchema = createProgramSchema();

export type Program = z.output<typeof programSchema>;
export type Measure = Program['measures'][number];
export type Block = Program['blocks'][number];
export type Section = Program['sections'][number];
export type KeyFigure = Program['figures'][number];
export type DeadlineEntry = Program['deadlines'][number];
