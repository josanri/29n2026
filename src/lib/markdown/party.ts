/** The Markdown of the page of a party (`/<party>/`): its program, block by block, with the full text of each measure. */
import { keyFindingsByParty } from '@eleccion/analysis.json';
import { partyPageDescription, partyPageTitle } from '../seo';
import { announcedMeasures, type Program } from '../programs';
import { routes } from '../routes';
import { partyResults } from '../party-results';
import { absolute, electionLine, frontMatter, markdownLink, measureLines, oneLine, sourceNote } from './shared';

export function partyMarkdown(program: Program, site: URL | undefined): string {
  const front = frontMatter(partyPageTitle(program)[0], absolute(routes.party(program.id), site), partyPageDescription(program));
  const head = [`# ${program.partyName} (${program.acronym})`, ''];
  const results = resultsLines(program, site);
  if (!program.hasProgram) return [...front, ...head, partyPageDescription(program), '', ...results].join('\n');

  const measures = announcedMeasures(program);
  const lines = [
    ...front,
    ...head,
    `**${program.programName}**. ${program.subtitle}.`,
    '',
    `- Elección: ${electionLine}.`,
    `- Programa en PDF: ${absolute(program.documentUrl, site)}`,
    ...(program.sourceUrl ? [`- ${program.unofficialSource ? 'Procedencia del documento' : 'Fuente oficial'}: ${program.sourceUrl}`] : []),
    `- Todas las medidas, con filtros: ${absolute(routes.measures(program.id), site)}`,
    '',
    sourceNote,
    '',
  ];

  lines.push(...results);
  if (program.notes.length) lines.push('## Observaciones', '', ...program.notes.map((note) => `- ${oneLine(note)}`), '');

  const findings = (keyFindingsByParty as Record<string, { title: string; text: string }[]>)[program.id] ?? [];
  if (findings.length) {
    lines.push('## Las claves', '');
    for (const finding of findings) lines.push(`- **${oneLine(finding.title)}**. ${oneLine(finding.text)}`);
    lines.push('');
  }

  if (program.figures.length) {
    lines.push('## Cifras', '');
    for (const figure of program.figures) {
      lines.push(`- **${figure.value}** ${figure.unit}: ${oneLine(figure.text)} (medida ${figure.measureNumber})`);
    }
    lines.push('');
  }

  if (program.deadlines.length) {
    lines.push('## Plazos', '');
    for (const entry of program.deadlines) lines.push(`- ${entry.deadline}: ${oneLine(entry.text)} (medida ${entry.measureNumber})`);
    lines.push('');
  }

  lines.push(`## Las ${measures.length} ${program.measureUnitPlural}`, '');
  for (const block of program.blocks) {
    const inBlock = measures.filter((measure) => measure.blockId === block.id);
    if (!inBlock.length) continue;
    lines.push(`### Bloque ${block.id}. ${oneLine(block.title)}`, '', `Página del bloque: ${markdownLink(routes.block(program.id, block.id), site)}`, '');
    for (const section of program.sections.filter((candidate) => candidate.blockId === block.id)) {
      const inSection = inBlock.filter((measure) => measure.sectionId === section.id);
      if (!inSection.length) continue;
      lines.push(`#### ${oneLine(section.title)}`, '');
      for (const measure of inSection) lines.push(...measureLines(program, measure, site, 5));
    }
  }
  return `${lines.join('\n').trimEnd()}\n`;
}

/** The results of the party in the Congress on 29N, from the result files of the build. Empty with no results. */
function resultsLines(program: Program, site: URL | undefined): string[] {
  const result = partyResults(program);
  if (!result) return [];
  const integer = (value: number) => value.toLocaleString('es-ES');
  const percent = (value: number) => `${value.toLocaleString('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} %`;
  const change =
    result.seats2023 === null
      ? ''
      : result.seats === result.seats2023
        ? ' (igual que en 2023)'
        : ` (${result.seats > result.seats2023 ? '+' : '−'}${Math.abs(result.seats - result.seats2023)} sobre 2023)`;
  const running = result.provinces.filter((province) => province.runs);
  const withSeats = running.filter((province) => province.seats > 0).sort((a, b) => b.seats - a.seats || b.votes - a.votes);
  const best = [...running].sort((a, b) => b.share - a.share).slice(0, 5);
  return [
    '## Resultados del 29N (Congreso)',
    '',
    `- Escaños: ${result.seats}${change}.`,
    `- Votos: ${integer(result.votes)} (${percent(result.share)} en España), con el ${percent(result.counted)} escrutado. Datos provisionales del Ministerio del Interior.`,
    `- Se presenta en ${running.length} de las 52 provincias.`,
    ...(withSeats.length ? [`- Escaños por provincia: ${withSeats.map((province) => `${province.name} ${province.seats}`).join(', ')}.`] : []),
    `- Sus mejores provincias: ${best.map((province) => `${province.name} ${percent(province.share)}`).join(', ')}.`,
    `- Todos los resultados: ${markdownLink(routes.results(), site)}`,
    '',
  ];
}
