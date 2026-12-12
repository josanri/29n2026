/**
 * Every URL of the site. The paths stay in Spanish because they are public links.
 * Build links with these functions and never write a path by hand.
 */

export const DEFAULT_ELECTION_ID = '2026/generales';

/** Query parameters of the measure explorer. The values are public URL parameters. */
export const MEASURE_FILTER_PARAMS = {
  search: 'q',
  block: 'bloque',
  category: 'cat',
  targetGroup: 'col',
  lever: 'pal',
  territory: 'ter',
  withFigures: 'cifras',
  withDeadline: 'plazo',
  pendingOnly: 'oculta',
} as const;

export type MeasureFilter = keyof typeof MEASURE_FILTER_PARAMS;

/** Query parameters of the home page. */
export const HOME_PARAMS = { province: 'provincia', showAll: 'todos', search: 'q' } as const;

/** Query parameter of the search page. */
export const SEARCH_PARAMS = { query: 'q', parties: 'partidos', categories: 'categorias' } as const;

/** Prefix of the HTML id of each measure: `m-123`. */
export const MEASURE_ID_PREFIX = 'm-';
export const SECTION_ID_PREFIX = 's-';
/**
 * The HTML id of each poll in the table of all the polls: `encuesta-gad3-2026-11-22`. Two polls of the same
 * pollster on the same day (two reports of a daily tracking) must not share an id: the second one, in the order
 * of the list, takes `-2`, the third `-3`. The page and the RSS feed take the ids from here, so they stay the same.
 */
export const pollIds = <T extends { pollster: string; date: string }>(polls: readonly T[]): Map<T, string> => {
  const seen = new Map<string, number>();
  return new Map(
    polls.map((poll) => {
      const base = `encuesta-${poll.pollster}-${poll.date}`;
      const count = (seen.get(base) ?? 0) + 1;
      seen.set(base, count);
      return [poll, count === 1 ? base : `${base}-${count}`];
    }),
  );
};
export const CANDIDACIES_HEADING_ID = 'candidaturas-titulo';

const sitePrefix = () => import.meta.env.BASE_URL.replace(/\/$/, '');

/** Puts the site base path (`base` in astro.config.mjs) before a root path that starts with «/». */
export const withSiteBase = (path: string) => {
  if (!path.startsWith('/') || path.startsWith('//')) return path;
  return `${sitePrefix()}${path}`;
};

/** Puts the site base path and an election id (`/<electionId>`) before a path that starts with «/». */
export const withElectionBase = (electionId: string, path: string) => {
  if (!path.startsWith('/') || path.startsWith('//')) return path;
  return `${sitePrefix()}/${electionId}${path}`;
};

/**
 * Puts the base path of the default general election (`/2026/generales`) before a path that starts with «/».
 * Other values (an `https://` link, a relative path) stay as they are.
 */
export const withBase = (path: string) => withElectionBase(DEFAULT_ELECTION_ID, path);

/** All route builders scoped to one election (`<year>/<type>` or `<year>/<type>/<place>`). */
export function routesFor(electionId: string) {
  const scoped = (path: string) => withElectionBase(electionId, path);
  return {
    home: () => scoped('/'),
    /** The main page of Electosfera, with every election: the root of the domain. */
    allElections: () => withSiteBase('/'),
    /** The «Archivo histórico» of the main page: every past election since 1976. */
    archive: () => withSiteBase('/#archivo-historico'),
    /** The municipalities of a municipal election, by province. */
    municipalities: () => scoped('/municipios/'),
    /** The municipalities of one province (its slug, «a-coruna»). */
    municipalityProvince: (provinceSlug: string) => scoped(`/municipios/${provinceSlug}/`),
    /** The page of one municipality. The Worker makes it from the data (`worker/municipality.ts`). */
    municipality: (slug: string) => scoped(`/${slug}/`),
    /** Home page with the candidacies of one province open. */
    provinceCandidacies: (provinceCode: string) =>
      scoped(`/?${HOME_PARAMS.province}=${provinceCode}#${CANDIDACIES_HEADING_ID}`),
    /** The list of parties of this election. */
    parties: () => scoped('/partidos/'),
    party: (partyId: string) => scoped(`/partidos/${partyId}/`),
    measures: (partyId: string, filters: Partial<Record<MeasureFilter, string | number>> = {}) => {
      const query = Object.entries(filters)
        .map(([key, value]) => `${MEASURE_FILTER_PARAMS[key as MeasureFilter]}=${encodeURIComponent(String(value))}`)
        .join('&');
      return scoped(`/partidos/${partyId}/medidas/${query ? `?${query}` : ''}`);
    },
    measure: (partyId: string, measureNumber: number) =>
      scoped(`/partidos/${partyId}/medidas/#${MEASURE_ID_PREFIX}${measureNumber}`),
    /** The page of one measure, made to be shared: its own link preview (a quote of the measure) and the card open. */
    measureShare: (partyId: string, measureNumber: number) => scoped(`/partidos/${partyId}/medidas/${measureNumber}/`),
    block: (partyId: string, blockId: number) => scoped(`/partidos/${partyId}/bloque/${blockId}/`),
    section: (partyId: string, blockId: number, sectionId: string) =>
      scoped(`/partidos/${partyId}/bloque/${blockId}/#${SECTION_ID_PREFIX}${sectionId}`),
    search: (query = '') => scoped(`/buscar/${query ? `?${SEARCH_PARAMS.query}=${encodeURIComponent(query)}` : ''}`),
    /** JSON file with the text of every measure. The search page loads it on the first search. */
    searchIndex: () => scoped('/indice-busqueda.json'),
    /** Data for the AI agents of the browser (WebMCP): every party, the categories and the topics. */
    agentParties: () => scoped('/agentes/partidos.json'),
    /** Data for the AI agents of the browser (WebMCP): one program, with the full text of each measure. */
    agentProgram: (partyId: string) => scoped(`/agentes/${partyId}.json`),
    /** Data for the AI agents of the browser (WebMCP): poll averages and individual polls. */
    agentPolls: () => scoped('/agentes/encuestas.json'),
    /** Data for the AI agents of the browser (WebMCP): index and statistics of every published debate. */
    agentDebates: () => scoped('/agentes/debates.json'),
    /** Data for the AI agents of the browser (WebMCP): interventions and interruptions of one debate. */
    agentDebate: (slug: string) => scoped(`/agentes/debates/${slug}.json`),
    /** Data for the AI agents of the browser (WebMCP): key dates and deadlines of the election. */
    agentCalendar: () => scoped('/agentes/calendario.json'),
    categories: () => scoped('/categorias/'),
    category: (categoryId: string) => scoped(`/categorias/${categoryId}/`),
    calendar: () => scoped('/calendario/'),
    /** The `.ics` file of one event, or of the whole calendar when there is no id. */
    calendarIcs: (eventId?: string) => scoped(eventId ? `/calendario/${eventId}.ics` : '/calendario.ics'),
    /** Practical information to vote: documents, mail vote, leave from work and dates. */
    info: () => scoped('/info/'),
    simulator: (chamber?: 'congreso' | 'senado') => scoped(chamber === 'senado' ? '/simulador/?camara=senado' : '/simulador/'),
    /** The results of the Congress (provisional and general count). Until they are published, a countdown and a link to the official site. */
    results: (provinceCode?: string) => scoped(provinceCode ? `/resultados/?provincia=${provinceCode}` : '/resultados/'),
    /** Every legislature of the Congress with open data of its votes. */
    legislatures: () => withSiteBase('/legislaturas/'),
    /** What each party voted in the plenary of one legislature (`xv`) (`src/lib/congress-votes.ts`). */
    legislature: (legislatureId: string) => withSiteBase(`/legislaturas/${legislatureId}/`),
    /** The detail page of one plenary vote of a legislature, with the Congress hemicycle and every deputy. */
    legislatureVote: (legislatureId: string, voteId?: string) =>
      withSiteBase(
        voteId ? `/legislaturas/${legislatureId}/votacion/?id=${encodeURIComponent(voteId)}` : `/legislaturas/${legislatureId}/votacion/`,
      ),
    /** JSON file with the votes of one year of one legislature. The vote lists load one year when the reader opens it. */
    legislatureVotesData: (legislatureId: string, year: string) => withSiteBase(`/legislaturas/${legislatureId}/datos/${year}.json`),
    /** JSON file with the deputy-by-deputy votes of one year of one legislature, for the hemicycle detail view. */
    legislatureDeputiesData: (legislatureId: string, year: string) =>
      withSiteBase(`/legislaturas/${legislatureId}/datos/${year}-diputados.json`),
    /** Data for the AI agents of the browser (WebMCP): every election with results, and its data files. */
    agentElections: () => withSiteBase('/agentes/elecciones.json'),
    /** Data for the AI agents of the browser (WebMCP): every legislature of the Congress with votes. */
    agentLegislatures: () => withSiteBase('/agentes/legislaturas.json'),
    /** The page that lists the tests. */
    tests: () => scoped('/tests/'),
    /** «Temas que dividen»: the reader takes a side on each polarizing topic and compares the parties. */
    topicQuiz: () => scoped('/tests/temas/'),
    /** The tracking of the polls. */
    polls: () => scoped('/encuestas/'),
    /** One poll in the table of all the polls. The page opens the table when the link points into it. */
    poll: (pollId: string) => scoped(`/encuestas/#${pollId}`),
    /** The RSS feed: the programs, the polls and the debates, the newest first. */
    feed: () => scoped('/novedades.xml'),
    /** The list of the debates, or one debate (its transcript, charts and filter) when it has a slug. */
    debate: (slug?: string) => scoped(slug ? `/debates/${slug}/` : '/debates/'),
    /** «Sin siglas»: vote on measures without the party, then see the parties. */
    partyQuiz: () => scoped('/tests/sin-siglas/'),
    /** JSON file with the measures of one party for «Sin siglas». The page loads the parties of one province. */
    partyQuizData: (partyId: string) => scoped(`/tests/sin-siglas/datos/${partyId}.json`),
    /** Every party that has run in a general election, outside any one election. */
    allParties: () => withSiteBase('/partidos/'),
    /** The history of one party in the general elections: its program, measures and results in each one. */
    partyHistory: (partyId: string) => withSiteBase(`/partidos/${partyId}/`),
    accessibility: () => withSiteBase('/accesibilidad/'),
    legal: () => withSiteBase('/aviso-legal/'),
    designSystem: () => withSiteBase('/design-system/'),
    /** A file of the election's `public/<election>/` folder. */
    asset: (path: string) => scoped(path),
    /** A shared file at the root of `public/`. */
    rootAsset: (path: string) => withSiteBase(path),
  } as const;
}

export const routes = routesFor(DEFAULT_ELECTION_ID);
