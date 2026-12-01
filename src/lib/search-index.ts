import { announcedMeasures, type Program } from './programs';
import { categoryById } from './taxonomy';
import { normalizeForSearch } from './format';
import { readableTextColor } from './color';

const EXCERPT_LENGTH = 200;

const excerptOf = (text: string) => {
  const flat = text.replace(/\s+/g, ' ').trim();
  if (flat.length <= EXCERPT_LENGTH) return flat;
  return `${flat.slice(0, flat.lastIndexOf(' ', EXCERPT_LENGTH))}…`;
};

/** Builds the JSON search index response for a list of published programs. */
export function renderSearchIndex(publishedPrograms: Program[]): Response {
  const parties = publishedPrograms.map((program) => ({
    id: program.id,
    acronym: program.acronym,
    color: program.color,
    on: readableTextColor(program.color),
  }));
  const items = publishedPrograms.flatMap((program, partyIndex) =>
    announcedMeasures(program).map((measure) => ({
      p: partyIndex,
      n: measure.number,
      c: categoryById[measure.categoryId]?.name ?? measure.categoryId,
      d: measure.categoryId,
      t: measure.phraseTitle,
      x: excerptOf(measure.text),
      k: normalizeForSearch(`${measure.title} ${measure.phraseTitle}`),
      s: normalizeForSearch(measure.text),
    })),
  );
  return new Response(JSON.stringify({ parties, items }), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
}
