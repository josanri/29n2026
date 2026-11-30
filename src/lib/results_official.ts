/**
 * Adapter for the official Ministerio del Interior diffusion API (`resultados.29neleccionesgenerales.es`).
 *
 * Converts responses from:
 *   - GET /backend-difu/web/getConfig
 *   - GET /backend-difu/nomenclator/getNomenclator
 *   - GET /backend-difu/nomenclator/getPartidosColorAgrup
 *   - GET /backend-difu/scope/data/getScopeData/{scopeId}/{order}/{electionCode}/1/{0|1/90}
 * into the normalized Electosfera formats (`electosfera-resultados/1` and `electosfera-senado/1`).
 */
import {
  partyIdOf,
  RESULTS_FORMAT,
  SENATE_FORMAT,
  sortCandidates,
  sortParties,
  withElected,
  type AreaResult,
  type CandidateResult,
  type PartyRef,
  type PartyResult,
  type ResultsFeed,
  type ResultsKind,
  type SenateArea,
  type SenateConstituencyRef,
  type SenateFeed,
} from './results.ts';
import { TURNOUT_FORMAT, TURNOUT_TOWNS_FORMAT, type TurnoutArea, type TurnoutFeed, type TurnoutTownsFeed, type TurnoutUpdate } from './turnout.ts';

export type OfficialSource = 'pro' | 'def';
export type OfficialValue<T = number> = { pro?: T | null; def?: T | null } | T | null | undefined;

export interface OfficialConfig {
  version?: number;
  grupo?: number;
  versionNomenclator?: number;
  versionPartidosColor?: number;
  numeroDeAvance?: number;
  numeroDeFase?: number;
  isOpen?: boolean;
  source?: OfficialSource;
  polling?: {
    isActive?: boolean;
    interval_MS?: number;
  };
}

export interface OfficialScopeRef {
  i: number;
  c: string;
  co: string;
  n: string;
  l: number;
  ic?: number;
  ma?: number[];
}

export interface OfficialNomenclator {
  ver?: number;
  elec?: Array<{ elec: number; idElec?: number; ord: number; n: string }>;
  amb: Array<{
    elec: number;
    ord: number;
    ambitos: OfficialScopeRef[];
  }>;
}

export interface OfficialPartyEntry {
  nombre: string;
  siglas: string;
  agrupacion?: string | number;
  color?: string;
}

export interface OfficialPartidosCatalog {
  version?: number;
  elecciones: Array<{
    eleccion: number;
    convocatoria: Record<string, { partidos: Record<string, OfficialPartyEntry> }>;
  }>;
}

export interface OfficialPartyMetric {
  codigo?: string | null;
  cargos?: OfficialValue<number>;
  porcentaje?: OfficialValue<number>;
  votos?: OfficialValue<number>;
}

export interface OfficialCandidateMetric {
  codigo: string;
  nombre?: string;
  apellido1?: string;
  apellido2?: string;
  votos?: OfficialValue<number>;
  porcentaje?: OfficialValue<number>;
  partido?: { codigo: string } | null;
  cargo?: boolean;
}

export interface OfficialScrutiny {
  envio?: number;
  fecha?: OfficialValue<string>;
  cargos?: number | null;
  censoNocheEscrutado?: OfficialValue<number>;
  porcCensoNocheEscrutado?: OfficialValue<number>;
  mesasEscrutadas?: OfficialValue<number>;
  porcMesasEscrutadas?: OfficialValue<number>;
  participacion?: OfficialValue<number>;
  abstencion?: OfficialValue<number>;
  votosTotales?: OfficialValue<number>;
  votosValidos?: OfficialValue<number>;
  votosPartidos?: OfficialValue<number>;
  votosBlancos?: OfficialValue<number>;
  votosNulos?: OfficialValue<number>;
  partidos?: OfficialPartyMetric[] | null;
  candidaturas?: OfficialCandidateMetric[] | null;
}

export interface OfficialMapItem {
  id?: string;
  codigo: string;
  nombre: string;
  nivel?: number;
  escrutinio?: OfficialScrutiny | null;
}

export interface OfficialScopeDataResponse {
  scope?: {
    id?: string;
    codigo?: string;
    nombre?: string;
    nivel?: number;
    escrutinio?: OfficialScrutiny | null;
  };
  codigo?: string;
  nombre?: string;
  nivel?: number;
  escrutinio?: OfficialScrutiny | null;
  mapa?: OfficialMapItem[] | null;
}

/** Election codes in the official nomenclator. */
export const OFFICIAL_ELECTION = {
  CONGRESS: { electionCode: 2, order: 1 },
  SENATE: { electionCode: 3, order: 2 },
} as const;

/** The party code of a 2023 list that has no 2026 list (`orden` 9999); it never has votes in 2026. */
export const NO_PARTY_CODE = '00';

/** Maps official level-70 island codes (`co`) to Electosfera Senate constituency codes. */
export const ISLAND_CODE_MAP: Record<string, string> = {
  '071': 'mallorca',
  '072': 'menorca',
  '073': 'ibiza',
  '074': 'formentera',
  '351': 'gran-canaria',
  '352': 'lanzarote',
  '353': 'fuerteventura',
  '384': 'tenerife',
  '385': 'la-palma',
  '386': 'la-gomera',
  '387': 'el-hierro',
};

export const pickSource = <T>(value: OfficialValue<T>, source: OfficialSource): T | undefined => {
  if (value === null || value === undefined) return undefined;
  if (typeof value === 'object' && ('pro' in value || 'def' in value)) {
    const selected = (value as { pro?: T | null; def?: T | null })[source];
    return selected === null || selected === undefined ? undefined : selected;
  }
  return value as T;
};

export const numSource = (value: OfficialValue<number | string>, source: OfficialSource): number => {
  const picked = pickSource(value, source);
  if (typeof picked === 'number') return Number.isFinite(picked) ? picked : 0;
  if (typeof picked === 'string') {
    const parsed = Number(picked.replace(',', '.'));
    return Number.isFinite(parsed) ? parsed : 0;
  }
  return 0;
};

const parseIsoDate = (value: string | undefined): string | undefined => {
  if (!value) return undefined;
  const parsed = Date.parse(value);
  return Number.isNaN(parsed) ? undefined : new Date(parsed).toISOString();
};

const sortConvocatoriaDesc = (a: string, b: string) => {
  const toSortable = (key: string) => {
    const [mm, yy] = key.split('-');
    return `${yy ?? ''}-${mm ?? ''}`;
  };
  return toSortable(b).localeCompare(toSortable(a));
};

/** Extracts the party code -> party metadata map for an election from `getPartidosColorAgrup`. */
export const buildPartyMap = (
  catalog: OfficialPartidosCatalog,
  electionCode: number,
  preferredConvocatoria = '11-26',
): Record<string, OfficialPartyEntry> => {
  const election = catalog.elecciones.find((item) => item.eleccion === electionCode);
  if (!election) return {};
  const convocatorias = election.convocatoria ?? {};
  if (convocatorias[preferredConvocatoria]?.partidos) {
    return convocatorias[preferredConvocatoria].partidos;
  }
  const latestKey = Object.keys(convocatorias).sort(sortConvocatoriaDesc)[0];
  return latestKey ? (convocatorias[latestKey]?.partidos ?? {}) : {};
};

/** Returns the 52 province scopes (level 30) for the Congress. */
export const extractCongressProvinces = (nomenclator: OfficialNomenclator): OfficialScopeRef[] => {
  const block = nomenclator.amb.find((item) => item.elec === OFFICIAL_ELECTION.CONGRESS.electionCode);
  if (!block) return [];
  return block.ambitos
    .filter((scope) => scope.l === 30 && /^\d{2}$/.test(scope.co))
    .sort((a, b) => a.co.localeCompare(b.co));
};

/** The municipalities of the Congress that have districts in the nomenclator (level 100): the large cities. */
export const extractDistrictTowns = (nomenclator: OfficialNomenclator): OfficialScopeRef[] => {
  const block = nomenclator.amb.find((item) => item.elec === OFFICIAL_ELECTION.CONGRESS.electionCode);
  if (!block) return [];
  const parents = new Set(
    block.ambitos
      .filter((scope) => scope.l === 100)
      .flatMap((scope) => (scope as { p?: { l: number; p: number[] }[] }).p?.find((parent) => parent.l === 90)?.p ?? []),
  );
  return block.ambitos.filter((scope) => scope.l === 90 && parents.has(scope.i) && /^\d{5}$/.test(scope.co)).sort((a, b) => a.co.localeCompare(b.co));
};

export interface SenateScopeTarget {
  constituencyCode: string;
  scope: OfficialScopeRef;
}

/**
 * Returns all Senate circumscription scopes (`ic === 1`), mapped to Electosfera's 60 constituency codes.
 * Since 29N, Eivissa (`073`) and Formentera (`074`) are two constituencies with one senator each.
 */
export const extractSenateTargets = (nomenclator: OfficialNomenclator): SenateScopeTarget[] => {
  const block = nomenclator.amb.find((item) => item.elec === OFFICIAL_ELECTION.SENATE.electionCode);
  if (!block) return [];
  const targets: SenateScopeTarget[] = [];
  for (const scope of block.ambitos) {
    if (scope.ic !== 1) continue;
    if (scope.l === 30 && /^\d{2}$/.test(scope.co)) {
      targets.push({ constituencyCode: scope.co, scope });
    } else if (scope.l === 70 && ISLAND_CODE_MAP[scope.co]) {
      targets.push({ constituencyCode: ISLAND_CODE_MAP[scope.co], scope });
    }
  }
  return targets.sort((a, b) => a.constituencyCode.localeCompare(b.constituencyCode) || a.scope.co.localeCompare(b.scope.co));
};

/** A color of `getPartidosColorAgrup` as `#rrggbb`, or nothing if it is not a valid color. */
const officialColor = (value: string | undefined) => {
  const hex = value?.trim().replace(/^#?/, '#');
  return hex && /^#[0-9a-f]{6}$/i.test(hex) ? hex.toLowerCase() : undefined;
};

/**
 * The Electosfera id of an official party code. First its acronym; if no party of the catalog has it, the
 * acronym of its official group (`agrupacion`, for example 13 for every Frente Amplio list) and then its name.
 * A party that is not in the catalog takes the id and the acronym of its group.
 */
export const officialPartyId = (
  code: string,
  partyMap: Record<string, OfficialPartyEntry>,
  catalog: readonly PartyRef[],
): { id: string; acronym: string; color?: string } => {
  const meta = code ? partyMap[code] : undefined;
  const acronym = (meta?.siglas ?? code).trim();
  const id = partyIdOf(acronym, catalog);
  if (!id.startsWith('x-') || !meta) return { id, acronym };
  const group = meta.agrupacion !== undefined && meta.agrupacion !== null ? partyMap[String(meta.agrupacion)] : undefined;
  for (const alternative of [group?.siglas, meta.nombre]) {
    if (!alternative?.trim()) continue;
    const alternativeId = partyIdOf(alternative.trim(), catalog);
    if (!alternativeId.startsWith('x-')) return { id: alternativeId, acronym };
  }
  // A party outside the catalog: its group gives one id to its lists (F.I.A. and FIA, PCTE and ELAK/PCTE), and the
  // official color of the group (or of the list) goes with it.
  const groupAcronym = group?.siglas?.trim();
  const color = officialColor(group?.color) ?? officialColor(meta.color);
  const result = groupAcronym ? { id: partyIdOf(groupAcronym, catalog), acronym: groupAcronym } : { id, acronym };
  return color ? { ...result, color } : result;
};

const convertParties = (
  rawParties: OfficialPartyMetric[] | null | undefined,
  options: {
    partyMap: Record<string, OfficialPartyEntry>;
    catalog: readonly PartyRef[];
    source: OfficialSource;
    includeSeats: boolean;
  },
): PartyResult[] => {
  const merged = new Map<string, PartyResult>();
  for (const raw of rawParties ?? []) {
    const code = raw.codigo ? String(raw.codigo) : '';
    // `00` is a list of 2023 with no list in 2026: it is there only for `partidosEnfrentamiento`.
    if (code === NO_PARTY_CODE) continue;
    const meta = code ? options.partyMap[code] : undefined;
    const { id, acronym, color } = officialPartyId(code, options.partyMap, options.catalog);
    if (!acronym) continue;
    const known = options.catalog.find((ref) => ref.id === id);
    const votes = numSource(raw.votos, options.source);
    const seats = options.includeSeats ? numSource(raw.cargos, options.source) : undefined;
    const prev = merged.get(id);
    merged.set(id, {
      id,
      acronym: known?.acronym ?? acronym,
      name: known?.name ?? meta?.nombre,
      votes: (prev?.votes ?? 0) + votes,
      ...(options.includeSeats ? { seats: (prev?.seats ?? 0) + (seats ?? 0) } : {}),
      ...(known || !color ? {} : { color }),
    });
  }
  return sortParties([...merged.values()]);
};

const convertScrutinyToArea = (
  scrutiny: OfficialScrutiny | null | undefined,
  options: {
    code: string;
    name: string;
    seats: number;
    partyMap: Record<string, OfficialPartyEntry>;
    catalog: readonly PartyRef[];
    source: OfficialSource;
  },
): AreaResult => {
  // The share of the census of the counted polling stations («Censo mesas totalizadas»): the figure that the Ministry
  // shows first. The share of the polling stations is higher early in the night, because the small ones count first.
  const counted =
    pickSource(scrutiny?.porcCensoNocheEscrutado, options.source) !== undefined
      ? numSource(scrutiny?.porcCensoNocheEscrutado, options.source)
      : numSource(scrutiny?.porcMesasEscrutadas, options.source);
  return {
    code: options.code,
    name: options.name,
    seats: options.seats,
    counted,
    census: numSource(scrutiny?.censoNocheEscrutado, options.source),
    voters: numSource(scrutiny?.votosTotales, options.source),
    null: numSource(scrutiny?.votosNulos, options.source),
    blank: numSource(scrutiny?.votosBlancos, options.source),
    parties: convertParties(scrutiny?.partidos, {
      partyMap: options.partyMap,
      catalog: options.catalog,
      source: options.source,
      includeSeats: options.seats > 0,
    }),
  };
};

export interface CongressConversionEntry {
  provinceCode: string;
  response: OfficialScopeDataResponse;
}

/** Converts the 52 province responses into `espana.json` (`ResultsFeed`). */
export const buildCongressFeed = (
  entries: CongressConversionEntry[],
  options: {
    partyMap: Record<string, OfficialPartyEntry>;
    catalog: readonly PartyRef[];
    seatsByCode: Record<string, number>;
    names: Record<string, string>;
    source: OfficialSource;
  },
): ResultsFeed => {
  let latestDate: string | undefined;
  const areas: AreaResult[] = [];
  for (const { provinceCode, response } of entries) {
    const scrutiny = response.scope?.escrutinio ?? response.escrutinio;
    const iso = parseIsoDate(pickSource(scrutiny?.fecha, options.source));
    if (iso && (!latestDate || iso > latestDate)) latestDate = iso;
    areas.push(
      convertScrutinyToArea(scrutiny, {
        code: provinceCode,
        name: options.names[provinceCode] ?? response.scope?.nombre ?? response.nombre ?? provinceCode,
        seats: options.seatsByCode[provinceCode] ?? 0,
        partyMap: options.partyMap,
        catalog: options.catalog,
        source: options.source,
      }),
    );
  }
  const kind: ResultsKind = options.source === 'def' ? 'definitivo' : 'provisional';
  return {
    format: RESULTS_FORMAT,
    kind,
    updatedAt: latestDate ?? new Date().toISOString(),
    areas: areas.sort((a, b) => a.code.localeCompare(b.code)),
  };
};

/** Converts the `mapa` array of a province response (fetched with `/1/90`) into `municipios-<prov>.json`. */
export const buildMunicipalFeedFromScope = (
  provinceCode: string,
  response: OfficialScopeDataResponse,
  options: {
    partyMap: Record<string, OfficialPartyEntry>;
    catalog: readonly PartyRef[];
    source: OfficialSource;
  },
): ResultsFeed | null => buildSubareaFeed(provinceCode, 5, response, options, { province: provinceCode });

/**
 * The file of the districts of a city (`distritos-<municipio>.json`) from the data of the municipality with the map
 * of its districts (`/getScopeData/{municipio}/1/2/1/1/100`). The Ministry gives districts for the large cities only.
 */
export const buildDistrictFeedFromScope = (
  municipalityCode: string,
  response: OfficialScopeDataResponse,
  options: {
    partyMap: Record<string, OfficialPartyEntry>;
    catalog: readonly PartyRef[];
    source: OfficialSource;
  },
): ResultsFeed | null =>
  buildSubareaFeed(municipalityCode, 7, response, options, { province: municipalityCode.slice(0, 2), municipality: municipalityCode });

/** The areas of the map of a response (municipalities or districts): the code has `codeLength` digits and the prefix. */
const buildSubareaFeed = (
  prefix: string,
  codeLength: number,
  response: OfficialScopeDataResponse,
  options: {
    partyMap: Record<string, OfficialPartyEntry>;
    catalog: readonly PartyRef[];
    source: OfficialSource;
  },
  extra: { province: string; municipality?: string },
): ResultsFeed | null => {
  const mapa = response.mapa;
  if (!Array.isArray(mapa) || mapa.length === 0) return null;
  const scopeScrutiny = response.scope?.escrutinio ?? response.escrutinio;
  let latestDate = parseIsoDate(pickSource(scopeScrutiny?.fecha, options.source));
  const areas: AreaResult[] = [];
  for (const item of mapa) {
    const code = String(item.codigo ?? '').replace(/\D/g, '');
    if (code.length !== codeLength || !code.startsWith(prefix)) continue;
    const iso = parseIsoDate(pickSource(item.escrutinio?.fecha, options.source));
    if (iso && (!latestDate || iso > latestDate)) latestDate = iso;
    areas.push(
      convertScrutinyToArea(item.escrutinio, {
        code,
        name: item.nombre || code,
        seats: 0,
        partyMap: options.partyMap,
        catalog: options.catalog,
        source: options.source,
      }),
    );
  }
  if (areas.length === 0) return null;
  const kind: ResultsKind = options.source === 'def' ? 'definitivo' : 'provisional';
  return {
    format: RESULTS_FORMAT,
    kind,
    updatedAt: latestDate ?? new Date().toISOString(),
    ...extra,
    areas: areas.sort((a, b) => a.code.localeCompare(b.code)),
  };
};

export interface SenateConversionEntry {
  constituencyCode: string;
  response: OfficialScopeDataResponse;
}

const fullCandidateName = (candidate: OfficialCandidateMetric) =>
  [candidate.nombre, candidate.apellido1, candidate.apellido2]
    .map((part) => (part ?? '').trim())
    .filter(Boolean)
    .join(' ');

/**
 * Converts Senate scope responses into `senado.json` (`SenateFeed`).
 * Multiple scopes mapping to the same constituency are merged (no official scope does it in 2026).
 */
export const buildSenateFeed = (
  entries: SenateConversionEntry[],
  options: {
    partyMap: Record<string, OfficialPartyEntry>;
    catalog: readonly PartyRef[];
    constituencies: readonly SenateConstituencyRef[];
    names: Record<string, string>;
    source: OfficialSource;
  },
): SenateFeed => {
  const refByCode = new Map(options.constituencies.map((item) => [item.code, item]));
  const grouped = new Map<string, OfficialScopeDataResponse[]>();
  for (const entry of entries) {
    if (!refByCode.has(entry.constituencyCode)) continue;
    const list = grouped.get(entry.constituencyCode) ?? [];
    list.push(entry.response);
    grouped.set(entry.constituencyCode, list);
  }

  let latestDate: string | undefined;
  const areas: SenateArea[] = [];

  for (const [code, responses] of grouped) {
    const ref = refByCode.get(code)!;
    let census = 0;
    let voters = 0;
    let nullVotes = 0;
    let blank = 0;
    let countedWeighted = 0;
    let weightSum = 0;
    const candidatesByKey = new Map<string, CandidateResult>();

    for (const response of responses) {
      const scrutiny = response.scope?.escrutinio ?? response.escrutinio;
      const iso = parseIsoDate(pickSource(scrutiny?.fecha, options.source));
      if (iso && (!latestDate || iso > latestDate)) latestDate = iso;

      const areaCensus = numSource(scrutiny?.censoNocheEscrutado, options.source);
      // The share of the census of the counted polling stations, as for the Congress.
      const areaCounted =
        pickSource(scrutiny?.porcCensoNocheEscrutado, options.source) !== undefined
          ? numSource(scrutiny?.porcCensoNocheEscrutado, options.source)
          : numSource(scrutiny?.porcMesasEscrutadas, options.source);
      const weight = areaCensus > 0 ? areaCensus : 1;
      countedWeighted += areaCounted * weight;
      weightSum += weight;

      census += areaCensus;
      voters += numSource(scrutiny?.votosTotales, options.source);
      nullVotes += numSource(scrutiny?.votosNulos, options.source);
      blank += numSource(scrutiny?.votosBlancos, options.source);

      for (const raw of scrutiny?.candidaturas ?? []) {
        const partyCode = raw.partido?.codigo ? String(raw.partido.codigo) : '';
        const { id: officialId, acronym: rawAcronym, color } = officialPartyId(partyCode, options.partyMap, options.catalog);
        const name = fullCandidateName(raw) || rawAcronym || raw.codigo;
        const partyId = rawAcronym ? officialId : partyIdOf(name, options.catalog);
        const known = options.catalog.find((item) => item.id === partyId);
        const key = raw.codigo || `${partyId}:${name.toLowerCase()}`;
        const prev = candidatesByKey.get(key);
        const votes = numSource(raw.votos, options.source);
        const elected = typeof raw.cargo === 'boolean' ? raw.cargo : undefined;
        candidatesByKey.set(key, {
          name: prev?.name ?? name,
          partyId,
          acronym: known?.acronym ?? rawAcronym,
          votes: (prev?.votes ?? 0) + votes,
          ...(elected !== undefined || prev?.elected !== undefined ? { elected: Boolean(prev?.elected || elected) } : {}),
          ...(known || !color ? {} : { color }),
        });
      }
    }

    const baseArea: SenateArea = {
      code: ref.code,
      name: options.names[ref.code] ?? ref.name,
      province: ref.province,
      seats: ref.seats,
      counted: weightSum > 0 ? Math.round((countedWeighted / weightSum) * 100) / 100 : 0,
      census,
      voters,
      null: nullVotes,
      blank,
      candidates: sortCandidates([...candidatesByKey.values()]),
    };
    areas.push(withElected(baseArea));
  }

  const kind: ResultsKind = options.source === 'def' ? 'definitivo' : 'provisional';
  return {
    format: SENATE_FORMAT,
    kind,
    updatedAt: latestDate ?? new Date().toISOString(),
    areas: areas.sort((a, b) => a.code.localeCompare(b.code)),
  };
};

// ---------- Turnout of the election day («avances de participación») ----------

/** One update of `avances.avances[]` in the day data (`getScopeData/.../0/...` or `getHome`). */
export interface OfficialTurnoutUpdate {
  orden: number;
  hora: string;
  votos?: OfficialValue<number>;
  participacion?: OfficialValue<number>;
  mesas?: OfficialValue<number>;
  porcentajeMesas?: OfficialValue<number>;
  electores?: OfficialValue<number>;
  avancesAnt?: Array<{ convocatoria: string; orden?: number; votos?: OfficialValue<number>; participacion?: OfficialValue<number> }> | null;
}

/** A scope of the day data: Spain, a community or a province. */
export interface OfficialDayScope {
  codigo: string;
  nombre: string;
  nivel?: number;
  censoNoche?: number;
  censoINE?: number;
  apertura?: { porcMesasAbiertas?: OfficialValue<number> } | null;
  avances?: { fecha?: OfficialValue<string>; avances?: OfficialTurnoutUpdate[] | null } | null;
}

export interface OfficialDayDataResponse {
  scope?: OfficialDayScope;
  mapa?: OfficialDayScope[] | null;
}

/** The scope of Spain (level 1) of the Congress in the nomenclator: its `c` is the id of the day data requests. */
export const extractNationalScope = (nomenclator: OfficialNomenclator): OfficialScopeRef | undefined =>
  nomenclator.amb.find((item) => item.elec === OFFICIAL_ELECTION.CONGRESS.electionCode)?.ambitos.find((scope) => scope.l === 1);

/** The names of the communities as the site writes them (the API writes them in upper case). Code: INE of the community. */
export const COMMUNITY_NAMES: Record<string, string> = {
  '01': 'Andalucía',
  '02': 'Aragón',
  '03': 'Asturias',
  '04': 'Illes Balears',
  '05': 'Canarias',
  '06': 'Cantabria',
  '07': 'Castilla-La Mancha',
  '08': 'Castilla y León',
  '09': 'Cataluña',
  '10': 'Extremadura',
  '11': 'Galicia',
  '12': 'Comunidad de Madrid',
  '13': 'Navarra',
  '14': 'País Vasco',
  '15': 'Región de Murcia',
  '16': 'La Rioja',
  '17': 'Comunitat Valenciana',
  '18': 'Ceuta',
  '19': 'Melilla',
};

/** The convocation of the previous general election in `avancesAnt` («07-23»), as a year («2023»). */
const yearOf = (convocatoria: string | undefined) => {
  const year = convocatoria?.split('-')[1];
  return year ? `20${year}` : '';
};

/** The third step of the turnout, after the updates of 14:00 and 18:00: the turnout of the counted polling stations. */
export const TURNOUT_COUNT_ORDER = 3;

/** The part of the night data of an area that the turnout of the count needs. */
export interface OfficialCountTurnout {
  participacion?: OfficialValue<number>;
  votosTotales?: OfficialValue<number>;
  porcCensoNocheEscrutado?: OfficialValue<number>;
  escrutinioAnt?: { participacion?: OfficialValue<number>; votosTotales?: OfficialValue<number> }[] | null;
}

/**
 * The turnout of the count of an area («Escrutinio»): the voters of the counted polling stations over their census,
 * with the same figure of the previous election. `stations` is the share of the census already counted. `null`
 * when the area has no night data.
 */
export const countTurnoutUpdate = (scrutiny: OfficialCountTurnout | null | undefined, source: OfficialSource): TurnoutUpdate | null => {
  if (!scrutiny) return null;
  const voters = numSource(scrutiny.votosTotales, source);
  const previous = scrutiny.escrutinioAnt?.[0];
  return {
    order: TURNOUT_COUNT_ORDER,
    time: 'Escrutinio',
    turnout: voters > 0 ? numSource(scrutiny.participacion, source) : null,
    voters,
    stations: numSource(scrutiny.porcCensoNocheEscrutado, source),
    previous: previous?.participacion ? { turnout: numSource(previous.participacion, source), voters: numSource(previous.votosTotales, source) } : null,
  };
};

/** An area of the turnout with the step of the count in place of the one that it had. */
export const withCountUpdate = (area: TurnoutArea, update: TurnoutUpdate | null): TurnoutArea =>
  update ? { ...area, updates: [...area.updates.filter((item) => item.order !== TURNOUT_COUNT_ORDER), update] } : area;

const convertTurnoutArea = (scope: OfficialDayScope, code: string, name: string, source: OfficialSource): TurnoutArea => ({
  code,
  name,
  census: scope.censoNoche ?? scope.censoINE ?? 0,
  updates: (scope.avances?.avances ?? [])
    .slice()
    .sort((a, b) => a.orden - b.orden)
    .map((update) => {
      const voters = numSource(update.votos, source);
      const stations = numSource(update.porcentajeMesas, source);
      const previous = update.avancesAnt?.[0];
      return {
        order: update.orden,
        time: update.hora,
        // Before the hour of the update every number is 0: the Ministry has not published it yet.
        turnout: voters > 0 || stations > 0 ? numSource(update.participacion, source) : null,
        voters,
        stations,
        previous: previous ? { turnout: numSource(previous.participacion, source), voters: numSource(previous.votos, source) } : null,
      };
    }),
});

/**
 * Builds `participacion.json` from two responses of the day data of Spain: one with the map of the provinces
 * (`/getScopeData/{España}/1/2/0/1/30`) and one with the map of the communities (`.../0/1/20`).
 * `names` gives the province names of the site; a code outside it keeps the official name.
 */
export const buildTurnoutFeed = (
  provincesResponse: OfficialDayDataResponse,
  communitiesResponse: OfficialDayDataResponse | undefined,
  options: { names: Record<string, string>; source: OfficialSource; kind?: ResultsKind },
): TurnoutFeed => {
  const { names, source } = options;
  const scope = provincesResponse.scope;
  if (!scope) throw new Error('participación: la respuesta no tiene «scope»');
  const national = convertTurnoutArea(scope, 'ES', 'España', source);
  const provinces = (provincesResponse.mapa ?? [])
    .filter((item) => /^\d{2}$/.test(item.codigo))
    .map((item) => convertTurnoutArea(item, item.codigo, names[item.codigo] ?? item.nombre, source))
    .sort((a, b) => a.code.localeCompare(b.code));
  const communities = (communitiesResponse?.mapa ?? [])
    .filter((item) => /^\d{2}$/.test(item.codigo))
    .map((item) => convertTurnoutArea(item, item.codigo, COMMUNITY_NAMES[item.codigo] ?? item.nombre, source))
    .sort((a, b) => a.code.localeCompare(b.code));
  const previous = scope.avances?.avances?.find((update) => update.avancesAnt?.length)?.avancesAnt?.[0]?.convocatoria;
  const opened = numSource(scope.apertura?.porcMesasAbiertas, source);
  return {
    format: TURNOUT_FORMAT,
    kind: options.kind ?? (source === 'def' ? 'definitivo' : 'provisional'),
    updatedAt: parseIsoDate(pickSource(scope.avances?.fecha, source)) ?? new Date().toISOString(),
    previousLabel: yearOf(previous) || '2023',
    ...(opened ? { opened } : {}),
    national,
    communities,
    provinces,
  };
};

/** Builds `participacion-<provincia>.json` from the day data of a province with its municipalities (`.../0/1/90`). */
export const buildTurnoutTownsFeed = (
  provinceCode: string,
  response: OfficialDayDataResponse,
  options: { source: OfficialSource; previousLabel: string; kind?: ResultsKind },
): TurnoutTownsFeed => {
  const { source } = options;
  return {
    format: TURNOUT_TOWNS_FORMAT,
    kind: options.kind ?? (source === 'def' ? 'definitivo' : 'provisional'),
    updatedAt: parseIsoDate(pickSource(response.scope?.avances?.fecha, source)) ?? new Date().toISOString(),
    previousLabel: options.previousLabel,
    province: provinceCode,
    towns: (response.mapa ?? [])
      .filter((item) => /^\d{5}$/.test(item.codigo))
      .map((item) => convertTurnoutArea(item, item.codigo, item.nombre, source))
      .sort((a, b) => a.code.localeCompare(b.code)),
  };
};
