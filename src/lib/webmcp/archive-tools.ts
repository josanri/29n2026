/**
 * The WebMCP tools of the archive: the results of every election (`listar_elecciones`, `consultar_resultados`) and the
 * votes of the plenary of the Congress (`consultar_votaciones`). They only read: first an index
 * (`/agentes/elecciones.json`, `/agentes/legislaturas.json`, made by `src/lib/agent-archive.ts`), then only the data
 * file of the election or of the year that the agent asks for. Those files are the ones that the pages load.
 */
import { normalizeForSearch } from '@/lib/format';
import { blocPosition, type VoteCounts } from '@/lib/congress-votes';
import { routes } from '@/lib/routes';
import type { WebMcpTool } from './context';
import { assertIsoDate, findProvince, load, type ProvinceEntry } from './shared';

// ---- The data ----

type ResultsFormat = 'provincias' | 'senado' | 'autonomica' | 'archivo' | 'referendum' | 'cabildos';

export interface ElectionEntry {
  id: string;
  tipo: string;
  fecha: string;
  nombre: string;
  comunidad?: string;
  datos: Partial<Record<'congreso' | 'senado' | 'resultados', { formato: ResultsFormat; url: string }>>;
  url: string;
  fuente: string;
  licencia: string | null;
}

interface ElectionsIndex {
  elecciones: ElectionEntry[];
  aviso: string;
}

export interface LegislatureEntry {
  id: string;
  numero: string;
  anios: string;
  eleccion: string;
  detalle: 'por-partido' | 'totales';
  votaciones: number;
  datos: { anio: string; votaciones: number; url: string; diputados: string | null }[];
  bloques: { id: string; siglas: string; partido: string | null }[];
  url: string;
  fuente: string;
  descargado: string;
  diario: string | null;
}

interface LegislaturesIndex {
  legislaturas: LegislatureEntry[];
  aviso: string;
}

/** `electosfera-resultados/1`: the Congress by province. */
export interface CongressFeed {
  kind: string;
  updatedAt: string;
  counted?: number;
  areas: {
    code: string;
    name: string;
    seats: number;
    counted?: number;
    census: number;
    voters: number;
    null: number;
    blank: number;
    parties: { id: string; acronym: string; name: string; votes: number; seats: number }[];
  }[];
}

/** `electosfera-senado/1`: the candidates of the Senate by constituency (a province or an island). */
export interface SenateFeed {
  kind: string;
  updatedAt: string;
  areas: {
    code: string;
    name: string;
    province: string;
    seats: number;
    census: number;
    voters: number;
    null: number;
    blank: number;
    candidates: { name: string; partyId: string; acronym: string; votes: number; elected: boolean }[];
  }[];
}

interface LabelVotes {
  /** The acronym in the Infoelectoral archive. */
  label?: string;
  /** The acronym in the summary of a regional election. */
  acronym?: string;
  name?: string;
  votes: number;
  share?: number;
  seats?: number;
}

interface ArchiveArea {
  code: string;
  name: string;
  census?: number;
  voters?: number;
  valid?: number;
  blank?: number;
  null?: number;
  parties?: LabelVotes[];
}

interface ArchiveSummary {
  census?: number | null;
  voters?: number | null;
  valid?: number;
  turnout?: number | null;
  totalSeats?: number;
  parliament?: string;
  parties?: LabelVotes[];
  provinces?: ArchiveArea[];
  islands?: (Omit<ArchiveArea, 'code' | 'name'> & { island: string })[];
  yes?: number;
  no?: number;
  blank?: number;
  null?: number;
}

/** The deputies of one year (`/legislaturas/<id>/datos/<año>-diputados.json`). */
interface YearDeputies {
  ids: string[];
  diputados: { n: string; c?: string; t: [number, string, string, string][] }[];
  votos: string[];
}

interface PartyVote {
  id: string;
  fecha: string;
  sesion: number;
  numero: number;
  titulo: string;
  texto: string;
  subtitulo: string;
  punto: string;
  totales: VoteCounts;
  b: (VoteCounts | null)[];
}

interface TotalsVote {
  id: string;
  fecha: string;
  sesion: number;
  materia?: string;
  texto: string;
  totales: [number, number, number];
  emitidos?: number;
  resultado?: 'aprobada' | 'rechazada';
  presidencia?: string;
  revisar?: true;
  permanente?: true;
}

const electionsIndex = () => load<ElectionsIndex>(routes.agentElections());
const legislaturesIndex = () => load<LegislaturesIndex>(routes.agentLegislatures());

const READ_ONLY = { readOnlyHint: true } as const;
const percent = (part: number, whole: number) => (whole > 0 ? Math.round((part / whole) * 10000) / 100 : null);
const words = (text: unknown) => normalizeForSearch(String(text ?? '')).split(/\s+/).filter(Boolean);
const clampLimit = (value: unknown, fallback: number, max: number) => {
  const number = Number(value);
  return Number.isInteger(number) && number >= 1 ? Math.min(number, max) : fallback;
};

// ---- Elections ----

const DATE_OR_YEAR = /^\d{4}(-\d{2}-\d{2})?$/;

/** «2019» or «2019-11-10» as the first or the last day of a range. */
function rangeDay(value: unknown, field: string, end: boolean): string {
  const text = String(value ?? '').trim();
  if (!DATE_OR_YEAR.test(text)) {
    throw new Error(`El campo «${field}» debe ser un año (AAAA) o una fecha (AAAA-MM-DD), por ejemplo «2019» o «2019-11-10».`);
  }
  if (text.length === 10) return assertIsoDate(text, field);
  return end ? `${text}-12-31` : `${text}-01-01`;
}

const electionSummary = (entry: ElectionEntry) => ({
  id: entry.id,
  tipo: entry.tipo,
  fecha: entry.fecha,
  nombre: entry.nombre,
  ...(entry.comunidad ? { comunidad: entry.comunidad } : {}),
  camaras: Object.keys(entry.datos),
  url: entry.url,
});

/**
 * The elections that match the text of the agent: the exact id («2023/generales»), or every word in the id, the name,
 * the community, the type or the date («2019», «andalucia 2022», «referendum 1986»).
 */
export function matchElections(list: readonly ElectionEntry[], text: unknown, kind?: string): ElectionEntry[] {
  const raw = String(text ?? '').trim().replace(/^\/|\/$/g, '');
  const exact = list.find((entry) => entry.id === raw);
  if (exact) return [exact];
  const wanted = words(raw.replace(/\//g, ' '));
  return list.filter((entry) => {
    if (kind && entry.tipo !== kind) return false;
    const haystack = normalizeForSearch(`${entry.id.replace(/\//g, ' ')} ${entry.nombre} ${entry.comunidad ?? ''} ${entry.tipo} ${entry.fecha}`);
    return wanted.every((word) => haystack.includes(word));
  });
}

async function findElection(text: unknown, kind?: string): Promise<ElectionEntry> {
  const { elecciones } = await electionsIndex();
  const found = matchElections(elecciones, text, kind);
  if (found.length === 1) return found[0];
  if (found.length === 0) {
    throw new Error(`No hay ninguna elección con resultados que coincida con «${String(text)}». Usa «listar_elecciones» para ver los id.`);
  }
  // Two general elections in 2019 (April and the repeat of November): the year alone is not enough.
  const options = found
    .slice(0, 12)
    .map((entry) => `${entry.id} (${entry.nombre}, ${entry.fecha})`)
    .join('; ');
  throw new Error(`«${String(text)}» coincide con ${found.length} elecciones. Indica el id: ${options}${found.length > 12 ? '…' : ''}.`);
}

/** The provinces of a data file, for `findProvince`. */
const provincesOf = (areas: readonly { code: string; name: string }[]): ProvinceEntry[] =>
  areas.map((area) => ({ codigo: area.code, nombre: area.name, comunidad: '' }));

interface PartyTotal {
  id?: string;
  siglas: string;
  nombre?: string;
  votos: number;
  porcentaje: number | null;
  escanos?: number;
}

const byResult = (a: PartyTotal, b: PartyTotal) => (b.escanos ?? 0) - (a.escanos ?? 0) || b.votos - a.votos;

/** The Congress, in all Spain or in one province: the votes and the seats of each party, from the data by province. */
export function congressResults(feed: CongressFeed, province: ProvinceEntry | null) {
  const areas = province ? feed.areas.filter((area) => area.code === province.codigo) : feed.areas;
  const parties = new Map<string, PartyTotal>();
  let census = 0;
  let voters = 0;
  let blank = 0;
  let invalid = 0;
  let seats = 0;
  for (const area of areas) {
    census += area.census;
    voters += area.voters;
    blank += area.blank;
    invalid += area.null;
    seats += area.seats;
    for (const party of area.parties) {
      const total = parties.get(party.id) ?? { id: party.id, siglas: party.acronym, nombre: party.name, votos: 0, porcentaje: null, escanos: 0 };
      total.votos += party.votes;
      total.escanos = (total.escanos ?? 0) + party.seats;
      parties.set(party.id, total);
    }
  }
  const partyVotes = [...parties.values()].reduce((sum, party) => sum + party.votos, 0);
  const valid = partyVotes + blank;
  const list = [...parties.values()].map((party) => ({ ...party, porcentaje: percent(party.votos, valid) })).sort(byResult);
  return {
    escanosEnJuego: seats,
    censo: census,
    votantes: voters,
    participacion: percent(voters, census),
    validos: valid,
    blancos: blank,
    nulos: invalid,
    partidos: list,
  };
}

/** The Senate, in all Spain or in one province (with its islands): the seats of each party and, by province, the candidates. */
export function senateResults(feed: SenateFeed, province: ProvinceEntry | null) {
  const areas = province ? feed.areas.filter((area) => area.province === province.codigo) : feed.areas;
  const parties = new Map<string, PartyTotal>();
  for (const area of areas) {
    for (const candidate of area.candidates) {
      const total = parties.get(candidate.partyId) ?? { id: candidate.partyId, siglas: candidate.acronym, votos: 0, porcentaje: null, escanos: 0 };
      // In the Senate each voter marks up to three candidates: the sum of the votes of a party is not a number of voters.
      total.votos += candidate.votes;
      if (candidate.elected) total.escanos = (total.escanos ?? 0) + 1;
      parties.set(candidate.partyId, total);
    }
  }
  const list = [...parties.values()]
    .map(({ porcentaje: _share, votos, ...party }) => ({ ...party, votosCandidatos: votos }))
    .sort((a, b) => (b.escanos ?? 0) - (a.escanos ?? 0) || b.votosCandidatos - a.votosCandidatos);
  return {
    escanosEnJuego: areas.reduce((sum, area) => sum + area.seats, 0),
    partidos: list,
    ...(province
      ? {
          circunscripciones: areas.map((area) => ({
            codigo: area.code,
            nombre: area.name,
            escanos: area.seats,
            candidatos: [...area.candidates]
              .sort((a, b) => b.votes - a.votes)
              .map((candidate) => ({ nombre: candidate.name, siglas: candidate.acronym, votos: candidate.votes, electo: candidate.elected })),
          })),
        }
      : {}),
  };
}

const labelParties = (parties: readonly LabelVotes[] | undefined, valid: number | undefined): PartyTotal[] =>
  (parties ?? [])
    .map((party) => ({
      siglas: party.label ?? party.acronym ?? party.name ?? '',
      ...(party.name && party.name !== (party.label ?? party.acronym) ? { nombre: party.name } : {}),
      votos: party.votes,
      porcentaje: party.share ?? (valid ? percent(party.votes, valid) : null),
      ...(party.seats !== undefined ? { escanos: party.seats } : {}),
    }))
    .sort(byResult);

/** The summary of an election of the archive, in all its territory or in one province (or island). */
export function archiveResults(format: ResultsFormat, summary: ArchiveSummary, place: unknown) {
  const base = {
    censo: summary.census ?? null,
    votantes: summary.voters ?? null,
    participacion: summary.turnout ?? null,
    validos: summary.valid ?? null,
  };
  if (format === 'cabildos') {
    const islands = summary.islands ?? [];
    if (place) {
      const wanted = normalizeForSearch(String(place));
      const island = islands.find((candidate) => normalizeForSearch(candidate.island) === wanted);
      if (!island) throw new Error(`No hay ninguna isla «${String(place)}». Islas: ${islands.map((candidate) => candidate.island).join(', ')}.`);
      return { isla: island.island, censo: island.census ?? null, votantes: island.voters ?? null, validos: island.valid ?? null, partidos: labelParties(island.parties, island.valid) };
    }
    return { ...base, islas: islands.map((island) => ({ isla: island.island, partidos: labelParties(island.parties, island.valid).slice(0, 5) })) };
  }
  if (format === 'autonomica') {
    if (place) throw new Error('Los resultados autonómicos solo están por comunidad, no por provincia.');
    return { ...base, camara: summary.parliament, escanosEnJuego: summary.totalSeats ?? null, partidos: labelParties(summary.parties, summary.valid) };
  }
  const area = place ? findProvince(provincesOf(summary.provinces ?? []), place) : null;
  const row = area ? summary.provinces!.find((candidate) => candidate.code === area.codigo)! : null;
  if (format === 'referendum') {
    const source = (row ?? summary) as ArchiveSummary;
    return {
      ...(row ? { provincia: row.name, censo: row.census, votantes: row.voters, validos: row.valid } : base),
      si: source.yes ?? null,
      no: source.no ?? null,
      blancos: source.blank ?? null,
      nulos: source.null ?? null,
      porcentajeSi: percent(source.yes ?? 0, source.valid ?? 0),
      porcentajeNo: percent(source.no ?? 0, source.valid ?? 0),
    };
  }
  if (row) {
    if (!row.parties) throw new Error('Esta elección no tiene el voto de cada partido por provincia: pide el total, sin «provincia».');
    return { provincia: row.name, censo: row.census, votantes: row.voters, validos: row.valid, partidos: labelParties(row.parties, row.valid) };
  }
  return { ...base, partidos: labelParties(summary.parties, summary.valid) };
}

const listElections: WebMcpTool = {
  name: 'listar_elecciones',
  title: 'Listar las elecciones con resultados',
  description:
    'Lista las elecciones de España con resultados en Electosfera, de 1976 a hoy: generales (con sus repeticiones), autonómicas, municipales, europeas, cabildos y referéndums. Devuelve el id de cada una para «consultar_resultados», su fecha y las cámaras con datos. Permite filtrar por tipo, comunidad, texto y rango de años.',
  inputSchema: {
    type: 'object',
    properties: {
      tipo: {
        type: 'string',
        enum: ['generales', 'autonomicas', 'municipales', 'europeas', 'cabildos', 'referendum'],
        description: 'Solo las elecciones de este tipo.',
      },
      comunidad: { type: 'string', description: 'Solo las autonómicas de esta comunidad, por ejemplo «Andalucía».' },
      texto: { type: 'string', description: 'Palabras del nombre o del id, por ejemplo «repeticiones» o «constitución».' },
      desde: { type: 'string', description: 'Año (AAAA) o fecha (AAAA-MM-DD) desde el que se busca, incluido.' },
      hasta: { type: 'string', description: 'Año (AAAA) o fecha (AAAA-MM-DD) hasta el que se busca, incluido.' },
    },
  },
  annotations: READ_ONLY,
  async execute(input) {
    const { elecciones, aviso } = await electionsIndex();
    const from = input.desde ? rangeDay(input.desde, 'desde', false) : '';
    const to = input.hasta ? rangeDay(input.hasta, 'hasta', true) : '';
    const region = input.comunidad ? normalizeForSearch(String(input.comunidad)) : '';
    const text = input.texto ? words(input.texto) : [];
    const list = elecciones.filter((entry) => {
      if (input.tipo && entry.tipo !== input.tipo) return false;
      if (region && normalizeForSearch(entry.comunidad ?? '') !== region) return false;
      if (from && entry.fecha < from) return false;
      if (to && entry.fecha > to) return false;
      if (text.length) {
        const haystack = normalizeForSearch(`${entry.id.replace(/\//g, ' ')} ${entry.nombre} ${entry.comunidad ?? ''}`);
        if (!text.every((word) => haystack.includes(word))) return false;
      }
      return true;
    });
    return { total: list.length, elecciones: list.map(electionSummary), aviso };
  },
};

const queryResults: WebMcpTool = {
  name: 'consultar_resultados',
  title: 'Consultar los resultados de una elección',
  description:
    'Devuelve los resultados oficiales de una elección: votos, porcentaje y escaños de cada partido, censo y participación, en toda España o en una provincia. En las generales, el Congreso o el Senado (escaños del Senado por partido solo en 2016, 2019, 2023 y 2026). En las autonómicas, el parlamento de la comunidad. Usa «listar_elecciones» para ver los id.',
  inputSchema: {
    type: 'object',
    properties: {
      eleccion: {
        type: 'string',
        description: 'Id de la elección («2023/generales», «repeticiones/2019/generales», «2022/autonomicas/andalucia») o palabras que la identifiquen («andalucía 2022»).',
      },
      tipo: {
        type: 'string',
        enum: ['generales', 'autonomicas', 'municipales', 'europeas', 'cabildos', 'referendum'],
        description: 'Tipo de elección, para elegir entre varias del mismo año: «eleccion»: «2023», «tipo»: «generales».',
      },
      camara: {
        type: 'string',
        enum: ['congreso', 'senado'],
        description: 'Solo en las generales: la cámara. Por defecto, el Congreso.',
      },
      provincia: {
        type: 'string',
        description: 'Nombre o código INE de la provincia, por ejemplo «Teruel» o «28». En los cabildos, el nombre de la isla. Sin ella, el total.',
      },
      limite: { type: 'integer', minimum: 1, maximum: 100, description: 'Número máximo de partidos (por defecto, 30).' },
    },
    required: ['eleccion'],
  },
  annotations: READ_ONLY,
  async execute(input) {
    const election = await findElection(input.eleccion, input.tipo ? String(input.tipo) : undefined);
    const chamber = input.camara ? String(input.camara) : '';
    if (chamber && chamber !== 'congreso' && chamber !== 'senado') {
      throw new Error(`Cámara no válida: «${chamber}». Usa «congreso» o «senado».`);
    }
    if (chamber && election.tipo !== 'generales') {
      throw new Error(`«camara» solo vale en las elecciones generales. ${election.nombre} no tiene Congreso ni Senado.`);
    }
    const key = election.tipo === 'generales' ? (chamber || 'congreso') as 'congreso' | 'senado' : 'resultados';
    const data = election.datos[key];
    if (!data) {
      throw new Error(`${election.nombre} no tiene en Electosfera los escaños del Senado por partido. Hay Senado en: 2016, abril y noviembre de 2019, 2023 y 2026.`);
    }
    const limit = clampLimit(input.limite, 30, 100);
    const file = await load<CongressFeed | SenateFeed | ArchiveSummary>(data.url);

    let body: Record<string, unknown>;
    let status: { estado: string; actualizado: string } | null = null;
    if (data.formato === 'provincias' || data.formato === 'senado') {
      const feed = file as CongressFeed | SenateFeed;
      const province = input.provincia ? findProvince(provincesOf(data.formato === 'provincias' ? feed.areas : (feed as SenateFeed).areas.map((area) => ({ code: area.province, name: area.name.replace(/ \(.*\)$/, '') }))), input.provincia) : null;
      body = data.formato === 'provincias' ? congressResults(feed as CongressFeed, province) : senateResults(feed as SenateFeed, province);
      if (province) body = { provincia: province.nombre, ...body };
      status = { estado: feed.kind, actualizado: feed.updatedAt };
    } else {
      body = archiveResults(data.formato, file as ArchiveSummary, input.provincia);
    }
    const parties = body.partidos as unknown[] | undefined;
    if (parties && parties.length > limit) body = { ...body, partidos: parties.slice(0, limit), partidosOmitidos: parties.length - limit };

    return {
      eleccion: electionSummary(election),
      ...(election.tipo === 'generales' ? { camara: key } : {}),
      ...(status ?? {}),
      ...body,
      fuente: election.fuente,
      licencia: election.licencia,
      url: election.url,
      ...(key === 'senado'
        ? { nota: 'Senado: solo los senadores elegidos en las urnas, sin los designados por los parlamentos autonómicos. Cada votante marca hasta tres candidatos: «votosCandidatos» suma los votos de los candidatos de cada partido.' }
        : {}),
      ...(status?.estado === 'provisional' ? { aviso: 'Recuento provisional: el escrutinio definitivo puede cambiar votos y escaños.' } : {}),
    };
  },
};

// ---- Votes of the Congress ----

const POSITIONS = ['si', 'no', 'abstencion', 'ausente'] as const;
const VOTE_CHAR: Record<string, string> = { S: 'si', N: 'no', A: 'abstencion', X: 'ausente' };

async function findLegislature(text: unknown): Promise<LegislatureEntry> {
  const { legislaturas } = await legislaturesIndex();
  if (text === undefined || text === null || String(text).trim() === '') return legislaturas[0];
  const wanted = normalizeForSearch(String(text)).replace(/^legislatura\s+/, '');
  const found = legislaturas.find((legislature) => legislature.id === wanted || normalizeForSearch(legislature.numero) === wanted);
  if (!found) {
    throw new Error(`No hay ninguna legislatura «${String(text)}». Legislaturas: ${legislaturas.map((legislature) => `${legislature.id} (${legislature.anios})`).join(', ')}.`);
  }
  return found;
}

const findBloc = (legislature: LegislatureEntry, text: unknown) => {
  const wanted = normalizeForSearch(String(text));
  const bloc = legislature.bloques.find((candidate) =>
    [candidate.id, candidate.siglas, candidate.partido ?? ''].some((value) => normalizeForSearch(value) === wanted),
  );
  if (!bloc) {
    throw new Error(`No hay ningún partido «${String(text)}» en la legislatura ${legislature.numero}. Partidos: ${legislature.bloques.map((candidate) => candidate.siglas).join(', ')}.`);
  }
  return bloc;
};

const countsObject = (counts: VoteCounts) => ({ si: counts[0], no: counts[1], abstencion: counts[2], noVota: counts[3] });

/** The vote of each deputy of one vote, from the file of its year. */
export function deputiesOfVote(file: YearDeputies, voteId: string) {
  const index = file.ids.indexOf(voteId);
  if (index === -1) return [];
  const row = file.votos[index] ?? '';
  return file.diputados.flatMap((deputy, position) => {
    const vote = VOTE_CHAR[row[position] ?? '.'];
    if (!vote) return [];
    const span = [...deputy.t].reverse().find((candidate) => candidate[0] <= index) ?? deputy.t[0];
    return [{ nombre: deputy.n, ...(deputy.c ? { circunscripcion: deputy.c } : {}), grupo: span[1], partido: span[2], voto: vote }];
  });
}

const queryVotes: WebMcpTool = {
  name: 'consultar_votaciones',
  title: 'Consultar las votaciones del Congreso',
  description:
    'Busca votaciones del Pleno del Congreso de los Diputados desde 1979 y dice qué votó cada partido (Sí, No, Abstención, No votó) y, desde 2011, cada diputado. Busca por palabras del asunto, fechas, partido y sentido del voto. Con «id», da el detalle de una votación. Sin «legislatura», busca en la actual (XV). Las legislaturas I a IX (1979–2011) solo tienen los totales.',
  inputSchema: {
    type: 'object',
    properties: {
      legislatura: { type: 'string', description: 'Id o número romano de la legislatura: «xv», «XIV», «ix». Por defecto, la más reciente.' },
      texto: { type: 'string', description: 'Palabras del asunto votado, por ejemplo «amnistía» o «salario mínimo». Deben aparecer todas.' },
      desde: { type: 'string', description: 'Fecha (AAAA-MM-DD) o año (AAAA) desde el que se busca, incluido.' },
      hasta: { type: 'string', description: 'Fecha (AAAA-MM-DD) o año (AAAA) hasta el que se busca, incluido.' },
      partido: { type: 'string', description: 'Id o siglas del partido, por ejemplo «pp» o «Sumar». Devuelve solo su voto. Solo de la X a la XV.' },
      posicion: { type: 'string', enum: [...POSITIONS], description: 'Con «partido»: solo las votaciones en que el partido votó esto.' },
      diputado: { type: 'string', description: 'Nombre o apellidos de un diputado: añade su voto en cada votación. Solo de la X a la XV.' },
      id: { type: 'string', description: 'Id de una votación, para su detalle, por ejemplo «2024-03-12-s27-v2».' },
      incluirDiputados: { type: 'boolean', description: 'Con «id»: el voto de cada diputado (unos 350). Solo de la X a la XV.' },
      limite: { type: 'integer', minimum: 1, maximum: 50, description: 'Número máximo de votaciones (por defecto, 20). Las más recientes primero.' },
    },
  },
  annotations: READ_ONLY,
  async execute(input) {
    const { aviso } = await legislaturesIndex();
    const legislature = await findLegislature(input.legislatura);
    const byParty = legislature.detalle === 'por-partido';
    if (!byParty && (input.partido || input.diputado || input.incluirDiputados)) {
      throw new Error(`La legislatura ${legislature.numero} (${legislature.anios}) solo tiene los totales de cada votación, del Diario de Sesiones: no hay voto por partido ni por diputado.`);
    }
    if (input.posicion && !input.partido) throw new Error('«posicion» necesita «partido».');
    if (input.posicion && !POSITIONS.includes(String(input.posicion) as (typeof POSITIONS)[number])) {
      throw new Error(`«posicion» no válida: usa ${POSITIONS.join(', ')}.`);
    }
    const bloc = input.partido ? findBloc(legislature, input.partido) : null;
    const blocIndex = bloc ? legislature.bloques.indexOf(bloc) : -1;
    const from = input.desde ? rangeDay(input.desde, 'desde', false) : '';
    const to = input.hasta ? rangeDay(input.hasta, 'hasta', true) : '';
    const voteId = input.id ? String(input.id).trim() : '';
    const text = input.texto ? words(input.texto) : [];
    const limit = clampLimit(input.limite, 20, 50);

    // The years to read, the newest first. An id with a date («2024-03-12-s27-v2») says its year.
    const idYear = /^\d{4}-/.test(voteId) ? voteId.slice(0, 4) : '';
    const years = [...legislature.datos]
      .reverse()
      .filter((year) => (!idYear || year.anio === idYear) && (!from || year.anio >= from.slice(0, 4)) && (!to || year.anio <= to.slice(0, 4)));

    const deputyWords = input.diputado ? words(input.diputado) : [];
    let deputyName = '';
    const results: Record<string, unknown>[] = [];
    let matched = 0;

    for (const year of years) {
      const file = await load<{ votaciones: PartyVote[] } | TotalsVote[]>(year.url);
      const votes = (Array.isArray(file) ? file : file.votaciones) as (PartyVote | TotalsVote)[];
      const deputies = byParty && (deputyWords.length || (voteId && input.incluirDiputados)) ? await load<YearDeputies>(year.diputados!) : null;
      let deputyIndex = -1;
      if (deputies && deputyWords.length) {
        const candidates = deputies.diputados
          .map((deputy, index) => ({ deputy, index }))
          .filter(({ deputy }) => deputyWords.every((word) => normalizeForSearch(deputy.n).includes(word)));
        const names = [...new Set(candidates.map(({ deputy }) => deputy.n))];
        if (names.length > 1) {
          throw new Error(`«${String(input.diputado)}» coincide con ${names.length} diputados: ${names.slice(0, 10).join('; ')}. Escribe el nombre completo.`);
        }
        deputyIndex = candidates[0]?.index ?? -1;
        if (candidates[0]) deputyName = candidates[0].deputy.n;
      }

      for (const vote of [...votes].reverse()) {
        if (voteId && vote.id !== voteId) continue;
        if (from && vote.fecha < from) continue;
        if (to && vote.fecha > to) continue;
        if (text.length) {
          const fields = 'titulo' in vote
            ? `${vote.titulo} ${vote.texto} ${vote.subtitulo} ${vote.punto}`
            : `${vote.materia ?? ''} ${vote.texto} ${vote.presidencia ?? ''}`;
          const haystack = normalizeForSearch(fields);
          if (!text.every((word) => haystack.includes(word))) continue;
        }
        if ('b' in vote) {
          const blocs = legislature.bloques.flatMap((candidate, index) => {
            const counts = vote.b[index];
            if (!counts || (blocIndex !== -1 && index !== blocIndex)) return [];
            const { position, divided } = blocPosition(counts);
            return [{ id: candidate.id, siglas: candidate.siglas, posicion: position, ...(divided ? { dividido: true } : {}), ...countsObject(counts) }];
          });
          if (bloc && blocs.length === 0) continue;
          if (input.posicion && blocs[0]?.posicion !== input.posicion) continue;
          let deputyVote: Record<string, unknown> | undefined;
          if (deputyWords.length) {
            if (deputyIndex === -1) continue;
            const local = deputies!.ids.indexOf(vote.id);
            const char = deputies!.votos[local]?.[deputyIndex] ?? '.';
            if (!VOTE_CHAR[char]) continue;
            deputyVote = { nombre: deputyName, voto: VOTE_CHAR[char] };
          }
          matched++;
          if (results.length >= limit) continue;
          results.push({
            id: vote.id,
            fecha: vote.fecha,
            titulo: vote.titulo,
            texto: vote.texto,
            ...(vote.subtitulo ? { subtitulo: vote.subtitulo } : {}),
            ...(vote.punto ? { punto: vote.punto } : {}),
            totales: countsObject(vote.totales),
            partidos: blocs,
            ...(deputyVote ? { diputado: deputyVote } : {}),
            ...(voteId && input.incluirDiputados && deputies ? { diputados: deputiesOfVote(deputies, vote.id) } : {}),
            url: new URL(routes.legislatureVote(legislature.id, vote.id), location.origin).href,
          });
        } else {
          matched++;
          if (results.length >= limit) continue;
          results.push({
            id: vote.id,
            fecha: vote.fecha,
            ...(vote.materia ? { materia: vote.materia } : {}),
            texto: vote.texto,
            totales: { si: vote.totales[0], no: vote.totales[1], abstencion: vote.totales[2] },
            ...(vote.emitidos !== undefined ? { emitidos: vote.emitidos } : {}),
            ...(vote.resultado ? { resultado: vote.resultado } : {}),
            ...(vote.presidencia ? { presidencia: vote.presidencia } : {}),
            ...(vote.revisar ? { revisar: true } : {}),
            ...(vote.permanente ? { diputacionPermanente: true } : {}),
            sesionDiario: vote.sesion,
            ...(legislature.diario ? { diario: legislature.diario.replace('{n}', String(vote.sesion).padStart(3, '0')) } : {}),
          });
        }
      }
      // Enough votes, and the count of the others is not worth more downloads when there is no filter.
      if (results.length >= limit && !text.length && !bloc && !deputyWords.length) break;
    }

    if (voteId && results.length === 0) {
      throw new Error(`No hay ninguna votación «${voteId}» en la legislatura ${legislature.numero}. Busca primero sin «id» para ver los id.`);
    }
    if (deputyWords.length && !deputyName) {
      throw new Error(`No hay ningún diputado «${String(input.diputado)}» con votos en la legislatura ${legislature.numero}${from || to ? ' en esas fechas' : ''}.`);
    }

    return {
      legislatura: { id: legislature.id, numero: legislature.numero, anios: legislature.anios, detalle: legislature.detalle, url: legislature.url },
      // Without a filter the tool stops at the first years it needs: the count is the whole legislature.
      encontradas: !voteId && !text.length && !bloc && !deputyWords.length && !from && !to ? legislature.votaciones : matched,
      ...(matched > results.length ? { mostradas: results.length } : {}),
      votaciones: results,
      fuente: legislature.fuente,
      descargado: legislature.descargado,
      aviso,
      ...(byParty
        ? { nota: '«posicion» es lo que votó la mayoría de los diputados del partido que votaron; «dividido» indica que una parte votó otra cosa. «noVota»: diputados que no votaron.' }
        : {}),
    };
  },
};

export const archiveTools = [listElections, queryResults, queryVotes];
