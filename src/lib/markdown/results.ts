/**
 * The Markdown of /resultados/ for the AI agents, from the result files (the page itself draws them in the browser,
 * so its HTML has no results). Congress and Senate by party, turnout, the 52 provinces and the files with all the data.
 */
import { routes } from '@/lib/routes';
import { readResultsFile } from '@/lib/results-files';
import { nationalTotal, senateTotal, share, sortParties, turnout, withSeats, type AreaResult, type ResultsFeed, type SenateFeed } from '@/lib/results';
import { latestUpdate, type TurnoutFeed } from '@/lib/turnout';
import { resultsConfig, resultsParties } from '@eleccion/resultados';
import { absolute, frontMatter, oneLine } from './shared';

const integer = (value: number) => value.toLocaleString('es-ES');
const percent = (value: number) => `${value.toLocaleString('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} %`;
const signed = (value: number) => (value === 0 ? '=' : `${value > 0 ? '+' : '−'}${Math.abs(value)}`);
const cell = (text: string) => text.replace(/\|/g, '\\|');
const time = (iso: string) =>
  new Date(iso).toLocaleString('es-ES', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Madrid' });

const catalog = new Map(resultsParties.map((party) => [party.id, party]));

export const resultsMarkdown = (site: URL | undefined) => {
  const url = absolute(routes.results(), site);
  const congress = readResultsFile<ResultsFeed>('espana.json');
  const senate = readResultsFile<SenateFeed>('senado.json');
  const turnoutFeed = readResultsFile<TurnoutFeed>('participacion.json');
  const description = 'Resultados del Congreso y del Senado del 29N: escaños, senadores, votos y participación de cada partido, en España y en cada provincia.';
  const lines = [...frontMatter('Resultados de las elecciones generales del 29N', url, description), '# Resultados de las elecciones generales del 29N', ''];

  if (!congress) {
    lines.push('Todavía no hay resultados publicados en esta página.', '');
    return lines.join('\n');
  }

  const total = nationalTotal(congress.areas);
  const counted = typeof congress.counted === 'number' ? congress.counted : total.counted;
  const status = congress.kind === 'definitivo' ? 'Escrutinio general (resultados oficiales)' : 'Datos provisionales del Ministerio del Interior';
  lines.push(
    `${status}, con el ${percent(counted)} del censo escrutado. Actualizado el ${time(congress.updatedAt)} (hora peninsular).`,
    '',
    `Página interactiva, con mapas por provincia, municipio y distrito: ${url}`,
    '',
    '## Congreso de los Diputados (350 escaños)',
    '',
    'Mayoría absoluta: 176 escaños. «Dif.» es la diferencia con los escaños de 2023.',
    '',
    '| Partido | Escaños | Dif. | Votos | % |',
    '| --- | ---: | ---: | ---: | ---: |',
  );
  for (const party of sortParties(total.parties).filter((item) => item.votes > 0)) {
    const ref = catalog.get(party.id);
    const change = ref ? signed((party.seats ?? 0) - ref.seats2023) : '';
    lines.push(`| ${cell(party.acronym)} | ${party.seats ?? 0} | ${change} | ${integer(party.votes)} | ${percent(share(party.votes, total))} |`);
  }
  const valid = total.parties.reduce((sum, party) => sum + party.votes, 0) + total.blank;
  lines.push(
    '',
    `Participación: ${percent(turnout(total))} (${integer(total.voters)} votantes de ${integer(total.census)}). ` +
      `Abstención: ${percent(100 - turnout(total))}. Votos en blanco: ${integer(total.blank)} (${percent((100 * total.blank) / (valid || 1))} de los válidos). ` +
      `Votos nulos: ${integer(total.null)} (${percent((100 * total.null) / (total.voters || 1))}).`,
    '',
  );

  if (senate) {
    const senateResult = senateTotal(senate.areas);
    lines.push(
      `## Senado (${senateResult.seats} senadores elegidos)`,
      '',
      `Senadores asignados: ${senateResult.assigned} de ${senateResult.seats}, con el ${percent(senateResult.counted)} escrutado. Cada votante puede votar hasta a tres candidatos en una provincia. «Dif.» es la diferencia con los senadores elegidos en 2023.`,
      '',
      '| Partido | Senadores | Dif. |',
      '| --- | ---: | ---: |',
    );
    for (const party of senateResult.parties.filter((item) => (item.seats ?? 0) > 0)) {
      const ref = catalog.get(party.id);
      lines.push(`| ${cell(party.acronym)} | ${party.seats} | ${ref?.senateSeats2023 !== undefined ? signed((party.seats ?? 0) - ref.senateSeats2023) : ''} |`);
    }
    lines.push('');
  }

  lines.push(
    '## Congreso por provincia',
    '',
    '| Provincia | Escaños | Escrutado | Participación | Más votado | Reparto |',
    '| --- | ---: | ---: | ---: | --- | --- |',
  );
  for (const raw of [...congress.areas].sort((a, b) => a.name.localeCompare(b.name, 'es'))) {
    const area: AreaResult = withSeats(raw);
    const winner = [...area.parties].sort((a, b) => b.votes - a.votes)[0];
    const seats = sortParties(area.parties)
      .filter((party) => (party.seats ?? 0) > 0)
      .map((party) => `${party.acronym} ${party.seats}`)
      .join(', ');
    lines.push(
      `| ${cell(area.name)} | ${area.seats} | ${percent(area.counted)} | ${area.voters ? percent(turnout(area)) : '–'} | ${winner && winner.votes > 0 ? `${cell(winner.acronym)} (${percent(share(winner.votes, area))})` : '–'} | ${cell(seats) || '–'} |`,
    );
  }
  lines.push('');

  if (turnoutFeed) {
    lines.push('## Participación de la jornada', '', `Sin el voto desde el extranjero (CERA). Comparación con la misma hora de ${turnoutFeed.previousLabel}.`, '');
    for (const update of turnoutFeed.national.updates) {
      if (update.turnout === null) continue;
      const label = update.order > 2 ? 'En el escrutinio' : `A las ${update.time}`;
      lines.push(
        `- ${label}: ${percent(update.turnout)}${update.previous ? ` (${turnoutFeed.previousLabel}: ${percent(update.previous.turnout)})` : ''}, ${integer(update.voters)} votantes.`,
      );
    }
    const last = latestUpdate(turnoutFeed.national);
    if (last?.order && last.order > 2) lines.push('', 'El paso «En el escrutinio» es la participación de las mesas ya contadas.');
    lines.push('');
  }

  const data = (name: string) => absolute(`${routes.results().replace(/\/$/, '')}/datos/${name}`, site);
  lines.push(
    '## Datos completos',
    '',
    oneLine(`Archivos JSON con todos los datos (formato documentado en el código de Electosfera): ${data('espana.json')} (Congreso por provincia),
      ${data('senado.json')} (Senado por circunscripción), ${data('municipios-28.json')} (municipios de una provincia: cambia 28 por su código INE),
      ${data('distritos-28079.json')} (distritos de Madrid, Barcelona, València, Sevilla, Zaragoza, Málaga y Bilbao: código INE del municipio),
      ${data('participacion.json')} (participación de la jornada) y ${data('evolucion.json')} (evolución del recuento).`),
    '',
    `Fuente: ${resultsConfig.source.name} (${resultsConfig.source.url}). Los resultados oficiales salen del escrutinio general de las Juntas Electorales Provinciales y los publica el BOE.`,
    '',
  );
  return lines.join('\n');
};
