/**
 * Titles and descriptions of the party pages, for search engines and link previews.
 * A search engine shows the description when it says what the page has; when it is short or generic, it takes a
 * piece of the page instead (the wordmark or the footer). So each description names the party, the election and
 * what the page holds. The party name goes first, so no article is needed («del Partido Popular», «de VOX»).
 */
import { createHash } from 'node:crypto';
import { election as defaultElection } from '@eleccion/eleccion';
import type { ElectionInfo } from './election-data';
import type { MeasureCard, PartyCard } from '../../worker/og/card.ts';
import { CARD_VERSION } from '../../worker/og/version.ts';
import { allOf } from './format';
import { announcedMeasures, type Block, type Measure, type Program } from './programs';
import { TITLE_MAX, type ShareImage } from './site';

/** «Partido Popular (PP)», or just «VOX» when the acronym is the name. */
export const partyLabel = (program: Program) =>
  program.acronym.toLowerCase() === program.partyName.toLowerCase()
    ? program.partyName
    : `${program.partyName} (${program.acronym})`;

/** «elecciones generales del 29 de noviembre de 2026». */
const electionText = (info: ElectionInfo = defaultElection) => `${info.name.toLowerCase()} del ${info.longDate}`;

/**
 * The first title of the list that fits in `max` characters with `suffix`. The list goes from the most complete
 * title to the shortest. When no title fits, the last one is cut at a word, with «…».
 */
export const fitTitle = (candidates: readonly string[], suffix = '', max = TITLE_MAX): string => {
  const fits = candidates.find((candidate) => candidate.length + suffix.length <= max);
  if (fits !== undefined) return `${fits}${suffix}`;
  const last = candidates[candidates.length - 1] ?? '';
  const room = max - suffix.length - 1;
  const cut = last.slice(0, room + 1);
  const word = cut.lastIndexOf(' ');
  return `${(word > room / 2 ? cut.slice(0, word) : cut.slice(0, room)).replace(/[\s,.:;·–-]+$/, '')}…${suffix}`;
};

/**
 * The longest description that a search engine shows whole (about 160 characters). `fitDescription` takes the first
 * description of the list that fits, as `fitTitle` does with the titles.
 */
export const DESCRIPTION_MAX = 160;

export const fitDescription = (candidates: readonly string[]) => fitTitle(candidates, '', DESCRIPTION_MAX);

/** A title in capital letters (some programs write the titles of the blocks so): only the first letter stays. */
export const sentenceCase = (text: string) =>
  text.length > 12 && text === text.toLocaleUpperCase('es') ? text.charAt(0) + text.slice(1).toLocaleLowerCase('es') : text;

/**
 * «29N 2026»: the short name and the year of an election, as people write it in a search. The short name alone
 * («20N») is the same for 2011 and for other years, and the year alone does not tell April 2019 (28A) from
 * November 2019 (10N).
 */
export const electionTag = (election: { shortName: string; year: number }) => `${election.shortName} ${election.year}`;

/**
 * The title of a page of an election: it ends with the election («· 29N 2026»), so that two elections never share
 * a title and a search for «debates 2026» finds the page. Every election adds it, the current one too.
 * `title` is one title, or a list from the most complete to the shortest (see `fitTitle`).
 */
export const electionPageTitle = (
  title: string | readonly string[],
  election: { shortName: string; year: number; kind?: ElectionInfo['kind'] },
): string => fitTitle(typeof title === 'string' ? [title] : title, ` · ${electionTitleTag(election)}`);

/**
 * The election at the end of a title: «Europeas 26M 2019», «Municipales 26M 2019», «29N 2026». A European and a
 * municipal election can be on the same day (26M 2019) and have a program of the same party: the kind tells them apart.
 */
export const electionTitleTag = (election: { shortName: string; year: number; kind?: ElectionInfo['kind'] }) => {
  const tag = electionTag(election);
  if (election.kind === 'europeas') return `Europeas ${tag}`;
  if (election.kind === 'municipales') return `Municipales ${tag}`;
  return tag;
};

/** «Partido Popular (PP)», then «Partido Popular», then «PP»: the names of a party for a title, from the longest. */
export const partyTitleNames = (program: Program) => [...new Set([partyLabel(program), program.partyName, program.acronym])];

/**
 * «Partido Popular (PP): programa electoral»; «Frente Amplio (FA): candidaturas» without a program. The words that
 * people search («programa electoral» and the party) go in the title; the name that the party gives its program
 * («Un programa como una casa») is not a search word, and it stays in the page.
 */
export const partyPageTitle = (program: Program): string[] => {
  const what = program.hasProgram || program.hasDocument ? 'programa electoral' : 'candidaturas';
  const titles = partyTitleNames(program).map((name) => `${name}: ${what}`);
  return program.seo ? [program.seo.title, ...titles] : titles;
};

export const partyPageDescription = (program: Program, info: ElectionInfo = defaultElection) => {
  if (program.seo) return fitDescription([program.seo.description]);
  const names = partyTitleNames(program);
  if (!program.hasProgram) {
    if (program.hasDocument) {
      return fitDescription(names.map((name) => `${name}: programa electoral en PDF para las ${electionText(info)}.`));
    }
    return fitDescription([
      `${partyLabel(program)}: aún no hemos analizado su programa para las ${electionText(info)} (puede existir en otra fuente). Aquí, dónde presenta candidatura al Congreso y al Senado.`,
      ...names.map((name) => `${name}: aún no hemos analizado su programa para las ${electionText(info)}. Aquí, dónde presenta candidatura al Congreso y al Senado.`),
      ...names.map((name) => `${name}: aún no hemos analizado su programa para el ${info.shortName}. Aquí, dónde presenta candidatura.`),
    ]);
  }
  const what = allOf(program, announcedMeasures(program).length);
  const text = program.hasMeasureSummaries ? 'sus resúmenes' : 'el texto original';
  return fitDescription([
    ...names.map((name) => `${name}, ${electionText(info)}: ${what} de su programa, por categoría, con sus cifras, sus plazos y ${text}.`),
    ...names.map((name) => `${name}, ${electionText(info)}: ${what} de su programa, por categoría y con ${text}.`),
    ...names.map((name) => `${name}, ${info.shortName}: ${what} de su programa, por categoría y con ${text}.`),
  ]);
};

export const measuresPageDescription = (program: Program, info: ElectionInfo = defaultElection) => {
  // Its own text, not the one of the party page: two pages with the same description compete in the search results.
  if (!program.hasProgram) {
    return fitDescription(
      partyTitleNames(program).flatMap((name) => [
        `Las medidas de ${name} para el ${info.shortName} aparecerán aquí cuando incorporemos y analicemos su programa. Mientras, su ficha dice dónde presenta candidatura.`,
        `Las medidas de ${name} para el ${info.shortName} aparecerán aquí cuando analicemos su programa. Su ficha dice dónde presenta candidatura.`,
      ]),
    );
  }
  const what = allOf(program, announcedMeasures(program).length);
  const text = program.hasMeasureSummaries ? 'sus resúmenes' : 'el texto original';
  return fitDescription(
    partyTitleNames(program).flatMap((name) => [
      `${name}: ${what} de su programa para el ${info.shortName}, con ${text} y filtros por categoría, colectivo y palanca.`,
      `${name}: ${what} de su programa para el ${info.shortName}, con ${text} y filtros.`,
    ]),
  );
};

export const blockPageDescription = (program: Program, block: Block, info: ElectionInfo = defaultElection) => {
  const count = announcedMeasures(program).filter((measure) => measure.blockId === block.id).length;
  const noun = count === 1 ? program.measureUnit : program.measureUnitPlural;
  const title = sentenceCase(block.title);
  const text = program.hasMeasureSummaries ? 'su resumen' : 'su texto original';
  return fitDescription([
    `${partyLabel(program)}, bloque ${block.id} de su programa para el ${info.shortName}: ${title}. ${count} ${noun} con ${text}, su categoría y su página en el PDF.`,
    ...partyTitleNames(program).map((name) => `${name}, bloque ${block.id} de su programa para el ${info.shortName}: ${title}. ${count} ${noun} con ${text}.`),
    `${program.acronym}, bloque ${block.id} (${info.shortName}): ${title}. ${count} ${noun} con ${text}.`,
  ]);
};

/**
 * The link previews are drawn on request by the Worker (`worker/index.ts`), from `/og/datos/<party>.json`.
 * The address ends with a hash of the data of the card: when a title or a color changes, the address changes, and
 * the cache of Cloudflare and of the social networks draw it again.
 */
const cardVersion = (data: unknown) =>
  createHash('sha1').update(JSON.stringify([CARD_VERSION, data])).digest('hex').slice(0, 10);

/** What the card of a party shows. */
export const partyCardData = (program: Program): PartyCard => ({
  acronym: program.acronym,
  name: program.partyName,
  program: program.programName,
  color: program.color,
  lightColor: program.lightColor || program.color,
  count: announcedMeasures(program).length,
  unit: program.measureUnit,
  unitPlural: program.measureUnitPlural,
});

/** What the card of a measure shows: the title as a quote and the start of the text (none when it has no text). */
export const measureCardData = (program: Program, measure: Measure): MeasureCard => ({
  acronym: program.acronym,
  color: program.color,
  lightColor: program.lightColor || program.color,
  unit: program.measureUnit,
  number: measure.number,
  title: measure.phraseTitle || measure.title,
  excerpt: measure.text?.trim() ? measureExcerpt(measure, 190) : '',
  page: measure.page,
});

/** The link preview of a party page: its own card when it has a program, else the site's card. */
export const partyShareImage = (program: Program, info: ElectionInfo = defaultElection): ShareImage | undefined =>
  program.hasProgram
    ? {
        path: `/og/tarjetas/${program.id}.png?v=${cardVersion(partyCardData(program))}`,
        alt: `${partyLabel(program)}: ${announcedMeasures(program).length} ${program.measureUnitPlural} de su programa para el ${info.shortName}, en Electosfera.`,
      }
    : undefined;

/** The page of one measure: «Construiremos un millón de viviendas» (PP, medida 144). Its picture is a quote of it. */
export const measurePageTitle = (program: Program, measure: Measure) =>
  `${measureQuote(measure)} (${program.acronym}, ${program.measureUnit} ${measure.number})`;

/** The title of the measure between «», unless it already comes quoted. */
export const measureQuote = (measure: Measure) =>
  measure.phraseTitle.startsWith('«') ? measure.phraseTitle : `«${measure.phraseTitle}»`;

/** The start of the text of the measure, cut at the end of a sentence when it is long. */
export const measureExcerpt = (measure: Measure, max = 200) => {
  // Some programs list a measure with a title and no text: the title is then all there is to quote.
  const text = (measure.text || measure.phraseTitle).replace(/\s+/g, ' ').trim();
  if (text.length <= max) return text;
  const cut = text.slice(0, max);
  const sentenceEnd = cut.lastIndexOf('. ');
  return sentenceEnd > max / 2 ? cut.slice(0, sentenceEnd + 1) : `${cut.replace(/\s+\S*$/, '')}…`;
};

export const measurePageDescription = (program: Program, measure: Measure, info: ElectionInfo = defaultElection) =>
  `${partyLabel(program)}, ${electionText(info)}${measure.page ? `, pág. ${measure.page}` : ''}: ${measureExcerpt(measure)}`;

export const measureShareImage = (program: Program, measure: Measure): ShareImage => ({
  path: `/og/tarjetas/${program.id}/${measure.number}.png?v=${cardVersion(measureCardData(program, measure))}`,
  alt: `${measureQuote(measure)}: ${program.measureUnit} ${measure.number} del programa de ${partyLabel(program)}${measure.page ? `, pág. ${measure.page}` : ''}.`,
});
