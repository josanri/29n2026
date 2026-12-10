import type { APIRoute } from 'astro';
import { elections } from '@/lib/elections';
import { legislatureVotes } from '@/lib/congress-votes-data';
import { legislatureTotals } from '@/lib/congress-totals-data';
import { formatLongDate, formatNumber } from '@/lib/format';
import { regionalElections2027 } from '@/lib/regional-elections';
import { SITE_NAME } from '@/lib/site';
import { congressSnapshot, countedText, senateSnapshot } from '@/lib/hub';
import { readResultsFile } from '@/lib/results-files';
import type { ResultsFeed, SenateFeed } from '@/lib/results';
import { ABSOLUTE_MAJORITY } from '@eleccion/congreso';
import { OTHER_PARTY_COLOR, resultsParties } from '@eleccion/resultados';
import { SENATE_AUTONOMOUS_SEATS } from '@eleccion/senado';

export const GET: APIRoute = ({ site }) => {
  const origin = site ?? new URL('http://localhost:4321');
  const abs = (path: string) => new URL(path, origin).href;
  const general = elections.find((item) => item.id === '2026/generales');
  const municipal = elections.find((item) => item.id === '2027/municipales');

  // The result of the general election, as the HTML page shows it: the Congress and the Senate.
  const congress = general ? congressSnapshot(readResultsFile<ResultsFeed>('espana.json', general.id), resultsParties, OTHER_PARTY_COLOR) : null;
  const senate = general ? senateSnapshot(readResultsFile<SenateFeed>('senado.json', general.id), resultsParties, OTHER_PARTY_COLOR) : null;
  const decimal = (value: number) => value.toFixed(1).replace('.', ',');
  const change = (value: number | null) => (value === null ? 'nuevo' : value > 0 ? `+${value}` : value < 0 ? `−${-value}` : '=');
  const resultLines = congress
    ? [
        `- Escrutado ${countedText(congress.counted)} · participación ${decimal(congress.turnout)} %. El voto exterior (CERA) todavía puede mover algún escaño.`,
        '',
        `### Congreso: ${congress.totalSeats} escaños, mayoría absoluta ${ABSOLUTE_MAJORITY}`,
        '',
        '| Partido | Escaños | Desde 2023 | Votos |',
        '| --- | ---: | ---: | ---: |',
        ...congress.parties.map((party) => `| ${party.acronym} | ${party.seats} | ${change(party.change)} | ${decimal(party.share)} % |`),
        ...(senate
          ? [
              '',
              `### Senado: ${senate.elected} senadores elegidos (los parlamentos autonómicos designan otros ${SENATE_AUTONOMOUS_SEATS})`,
              '',
              '| Partido | Senadores |',
              '| --- | ---: |',
              ...senate.parties.map((party) => `| ${party.acronym} | ${party.seats} |`),
              ...(senate.parties.some((party) => party.id === 'sdp')
                ? ['', 'SDP (Senado de Progreso) es la candidatura conjunta del PSOE con otros partidos en la mayoría de las provincias.']
                : []),
            ]
          : []),
      ]
    : [];

  const lines = [
    '---',
    `title: ${JSON.stringify(`${SITE_NAME}: programas electorales y elecciones en España`)}`,
    `url: ${abs('/')}`,
    'description: "Los programas electorales leídos y clasificados, las encuestas, los calendarios y los resultados de cada elección en España."',
    '---',
    '',
    `# ${SITE_NAME}: elecciones en España`,
    '',
    'Programas electorales leídos y clasificados medida a medida, calendarios oficiales, municipios, debates y resultados.',
    '',
    ...(general
      ? [
          '## Elecciones generales 29N (2026)',
          '',
          `- Especial 29N: [${general.name} (${formatLongDate(general.date)})](${abs('/2026/generales/index.md')})`,
          `- Programas analizados: ${formatNumber(general.programs)} de ${formatNumber(general.parties)} candidaturas (${formatNumber(general.measures)} medidas, ${formatNumber(general.debates)} debates)`,
          `- [Partidos](${abs('/2026/generales/partidos/index.md')}) · [Resultados](${abs('/2026/generales/resultados/index.md')}) · [Categorías](${abs('/2026/generales/categorias/index.md')})`,
          ...resultLines,
          '',
        ]
      : []),
    ...(municipal
      ? [
          '## Elecciones municipales 23M (2027)',
          '',
          `- [${municipal.name} (${formatLongDate(municipal.date)})](${abs('/2027/municipales/')})`,
          `- ${formatNumber(municipal.municipalities)} municipios con población y concejales`,
          `- [Mapa de provincias y municipios](${abs('/2027/municipales/municipios/')}) · [Calendario y censo extranjero](${abs('/2027/municipales/calendario/')})`,
          '',
        ]
      : []),
    '## Elecciones autonómicas 23M (2027)',
    '',
    `- [Mapa e índice de las 12 autonómicas](${abs('/2027/autonomicas/')})`,
    ...regionalElections2027.map(
      ({ election, congressSeats }) =>
        `- [${election.place}: ${election.name}](${abs(`/${election.id}/`)}) (${congressSeats} escaños)`,
    ),
    '',
    '## Votaciones del Congreso de los Diputados',
    '',
    `- [Todas las legislaturas (I–XV)](${abs('/legislaturas/index.md')})`,
    ...legislatureVotes.map(
      ({ config, file }) =>
        `- [${config.roman} legislatura (${config.years})](${abs(`/legislaturas/${config.id}/index.md`)}): ${formatNumber(file.votaciones.length)} votaciones (partido a partido)`,
    ),
    ...legislatureTotals.map(
      ({ config, file }) =>
        `- [${config.roman} legislatura (${config.years})](${abs(`/legislaturas/${config.id}/index.md`)}): ${formatNumber(file.votaciones.length)} votaciones (totales)`,
    ),
    '',
  ];

  return new Response(lines.join('\n'), {
    headers: { 'Content-Type': 'text/markdown; charset=utf-8' },
  });
};
