/**
 * Official Ministerio del Interior (Infoelectoral) polling-station («mesa electoral») parser and census-section
 * aggregator (`electosfera-secciones/1`).
 *
 * Parses the fixed-width ISO-8859-1 `.DAT` files inside `02YYYYMM_MESA.zip`:
 *   - `0302YYMM.DAT`: candidacies (`[8:14]` 6-digit code, `[14:64]` acronym, `[64:214]` name)
 *   - `0902YYMM.DAT`: polling-station totals (`[11:13]` province, `[13:16]` municipality, `[16:18]` district,
 *     `[18:22]` section, `[22:23]` mesa, `[23:30]` INE census, `[30:37]` scrutiny census, `[65:72]` blank,
 *     `[72:79]` null, `[79:86]` candidacy votes)
 *   - `1002YYMM.DAT`: polling-station candidacy votes (`[11:23]` same mesa key, `[23:29]` candidacy code, `[29:36]` votes)
 *
 * Aggregates all polling stations of each 10-digit INE census section (`CUSEC = PP + MMM + DD + SSS`) into one
 * `SectionArea` while keeping the per-mesa breakdown (`mesas[]`), and groups them by 5-digit municipality.
 */
import { partyIdOf, sortParties, type AreaResult, type PartyRef, type PartyResult, type ResultsKind } from './results.ts';

export const SECTIONS_FORMAT = 'electosfera-secciones/1';

export interface MesaPartyVotes {
  id: string;
  acronym: string;
  votes: number;
}

export interface MesaResult {
  /** Polling-station code inside the census section (`A`, `B`, `U`, or `<suffix>-<mesa>` when split). */
  code: string;
  census: number;
  voters: number;
  blank: number;
  null: number;
  parties: MesaPartyVotes[];
}

export interface SectionArea extends AreaResult {
  /** 7-digit district code (`CUMUN` + 2-digit district), matching `distritos-<municipio>.json`. */
  district: string;
  /** Individual polling stations (`mesas electorales`) belonging to this census section. */
  mesas: MesaResult[];
}

export interface SectionFeed {
  format: typeof SECTIONS_FORMAT;
  kind: ResultsKind;
  updatedAt: string;
  /** 5-digit INE code of the municipality (`CUMUN`). */
  municipality: string;
  areas: SectionArea[];
}

export interface InfoelectoralCandidacy {
  code: string;
  acronym: string;
  name: string;
}

export interface InfoelectoralMesaCommon {
  province: string;
  municipality: string;
  district: string;
  section: string;
  sectionSuffix: string;
  mesa: string;
  cusec: string;
  census: number;
  blank: number;
  null: number;
  partyVotes: number;
  voters: number;
  official: boolean;
}

export interface InfoelectoralMesaParty {
  cusec: string;
  mesaKey: string;
  partyCode: string;
  votes: number;
}

const parseIntField = (line: string, start: number, end: number) => {
  const raw = line.slice(start, end).trim();
  if (!raw) return 0;
  const parsed = Number.parseInt(raw, 10);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : 0;
};

const mesaLabelOf = (sectionSuffix: string, mesa: string) => {
  const cleanMesa = mesa.trim() || 'U';
  const cleanSuffix = sectionSuffix.trim();
  return cleanSuffix ? `${cleanSuffix}-${cleanMesa}` : cleanMesa;
};

/** Parses `03xxYYMM.DAT` (candidacy catalog). */
export const parseCandidaturasDat = (text: string): Map<string, InfoelectoralCandidacy> => {
  const map = new Map<string, InfoelectoralCandidacy>();
  for (const line of text.split(/\r?\n/)) {
    if (line.length < 64) continue;
    const code = line.slice(8, 14).trim();
    if (!code) continue;
    const acronym = line.slice(14, 64).trim();
    const name = line.slice(64, 214).trim();
    map.set(code, { code, acronym: acronym || name || code, name: name || acronym || code });
  }
  return map;
};

/** Parses `09xxYYMM.DAT` (polling-station global figures), skipping CERA summary rows. */
export const parseMesasCommonDat = (text: string): InfoelectoralMesaCommon[] => {
  const rows: InfoelectoralMesaCommon[] = [];
  for (const line of text.split(/\r?\n/)) {
    if (line.length < 86) continue;
    const province = line.slice(11, 13);
    const town = line.slice(13, 16);
    if (!/^\d{2}$/.test(province) || !/^\d{3}$/.test(town)) continue;
    // Skip CERA (province 99 or municipality 999) and non-geographic rows.
    if (province === '99' || town === '999') continue;
    const district = line.slice(16, 18);
    const section = line.slice(18, 21);
    if (!/^\d{2}$/.test(district) || !/^\d{3}$/.test(section) || section === '000') continue;
    const sectionSuffix = line.slice(21, 22);
    const mesa = line.slice(22, 23).trim() || 'U';
    const censusIne = parseIntField(line, 23, 30);
    const censusScrutiny = parseIntField(line, 30, 37);
    const census = censusScrutiny || censusIne;
    const blank = parseIntField(line, 65, 72);
    const nullVotes = parseIntField(line, 72, 79);
    const partyVotes = parseIntField(line, 79, 86);
    const official = line.slice(100, 101).toUpperCase() === 'S';
    const municipality = `${province}${town}`;
    rows.push({
      province,
      municipality,
      district,
      section,
      sectionSuffix,
      mesa,
      cusec: `${municipality}${district}${section}`,
      census,
      blank,
      null: nullVotes,
      partyVotes,
      voters: blank + nullVotes + partyVotes,
      official,
    });
  }
  return rows;
};

/** Parses `10xxYYMM.DAT` (polling-station candidacy votes), skipping CERA and zero-vote rows. */
export const parseMesasPartiesDat = (text: string): InfoelectoralMesaParty[] => {
  const rows: InfoelectoralMesaParty[] = [];
  for (const line of text.split(/\r?\n/)) {
    if (line.length < 36) continue;
    const province = line.slice(11, 13);
    const town = line.slice(13, 16);
    if (!/^\d{2}$/.test(province) || !/^\d{3}$/.test(town)) continue;
    if (province === '99' || town === '999') continue;
    const district = line.slice(16, 18);
    const section = line.slice(18, 21);
    if (!/^\d{2}$/.test(district) || !/^\d{3}$/.test(section) || section === '000') continue;
    const sectionSuffix = line.slice(21, 22);
    const mesa = line.slice(22, 23);
    const partyCode = line.slice(23, 29).trim();
    const votes = parseIntField(line, 29, 36);
    if (!partyCode || votes <= 0) continue;
    const cusec = `${province}${town}${district}${section}`;
    rows.push({
      cusec,
      mesaKey: `${cusec}|${mesaLabelOf(sectionSuffix, mesa)}`,
      partyCode,
      votes,
    });
  }
  return rows;
};

/**
 * Builds one normalized `SectionFeed` per municipality from official Infoelectoral `03`, `09`, and `10` `.DAT` texts.
 * Set `minSections` (default `1`) to `2` if you only want municipalities that have more than one census section.
 */
export const buildSectionFeedsFromDat = (
  files: { candidaturas: string; mesasCommon: string; mesasParties: string },
  options: {
    catalog: readonly PartyRef[];
    kind?: ResultsKind;
    updatedAt?: string;
    minSections?: number;
  },
): Map<string, SectionFeed> => {
  const candidacies = parseCandidaturasDat(files.candidaturas);
  const commons = parseMesasCommonDat(files.mesasCommon);
  const partyRows = parseMesasPartiesDat(files.mesasParties);
  const byCatalogId = new Map(options.catalog.map((party) => [party.id, party]));

  const resolveParty = (partyCode: string) => {
    const raw = candidacies.get(partyCode);
    const rawAcronym = raw?.acronym ?? partyCode;
    const id = partyIdOf(rawAcronym, options.catalog);
    const known = byCatalogId.get(id);
    return {
      id,
      acronym: known?.acronym ?? rawAcronym,
      name: known?.name ?? raw?.name,
    };
  };

  // Group candidacy votes by mesaKey (`CUSEC|mesaLabel`), merging any duplicate party IDs in the same mesa.
  const votesByMesa = new Map<string, Map<string, { id: string; acronym: string; name?: string; votes: number }>>();
  for (const row of partyRows) {
    const party = resolveParty(row.partyCode);
    let mesaMap = votesByMesa.get(row.mesaKey);
    if (!mesaMap) {
      mesaMap = new Map();
      votesByMesa.set(row.mesaKey, mesaMap);
    }
    const existing = mesaMap.get(party.id);
    if (existing) existing.votes += row.votes;
    else mesaMap.set(party.id, { ...party, votes: row.votes });
  }

  type SectionAccumulator = {
    municipality: string;
    district: string;
    districtCode: string;
    section: string;
    cusec: string;
    census: number;
    voters: number;
    blank: number;
    null: number;
    parties: Map<string, PartyResult>;
    mesas: MesaResult[];
  };

  const sections = new Map<string, SectionAccumulator>();
  for (const common of commons) {
    const label = mesaLabelOf(common.sectionSuffix, common.mesa);
    const mesaKey = `${common.cusec}|${label}`;
    const mesaPartyMap = votesByMesa.get(mesaKey);
    const mesaParties: MesaPartyVotes[] = mesaPartyMap
      ? [...mesaPartyMap.values()]
          .sort((a, b) => b.votes - a.votes || a.acronym.localeCompare(b.acronym, 'es'))
          .map(({ id, acronym, votes }) => ({ id, acronym, votes }))
      : [];

    let acc = sections.get(common.cusec);
    if (!acc) {
      acc = {
        municipality: common.municipality,
        district: common.district,
        districtCode: `${common.municipality}${common.district}`,
        section: common.section,
        cusec: common.cusec,
        census: 0,
        voters: 0,
        blank: 0,
        null: 0,
        parties: new Map(),
        mesas: [],
      };
      sections.set(common.cusec, acc);
    }

    acc.census += common.census;
    acc.voters += common.voters;
    acc.blank += common.blank;
    acc.null += common.null;
    acc.mesas.push({
      code: label,
      census: common.census,
      voters: common.voters,
      blank: common.blank,
      null: common.null,
      parties: mesaParties,
    });

    if (mesaPartyMap) {
      for (const party of mesaPartyMap.values()) {
        const current = acc.parties.get(party.id);
        if (current) current.votes += party.votes;
        else {
          acc.parties.set(party.id, {
            id: party.id,
            acronym: party.acronym,
            ...(party.name ? { name: party.name } : {}),
            votes: party.votes,
          });
        }
      }
    }
  }

  const byMunicipality = new Map<string, SectionArea[]>();
  for (const acc of sections.values()) {
    acc.mesas.sort((a, b) => a.code.localeCompare(b.code, 'es'));
    const area: SectionArea = {
      code: acc.cusec,
      name: `Distrito ${acc.district} · Sección ${acc.section}`,
      district: acc.districtCode,
      seats: 0,
      counted: 100,
      census: acc.census,
      voters: acc.voters,
      null: acc.null,
      blank: acc.blank,
      parties: sortParties([...acc.parties.values()]),
      mesas: acc.mesas,
    };
    const list = byMunicipality.get(acc.municipality);
    if (list) list.push(area);
    else byMunicipality.set(acc.municipality, [area]);
  }

  const kind = options.kind ?? 'definitivo';
  const updatedAt = options.updatedAt ?? new Date().toISOString();
  const minSections = options.minSections ?? 1;
  const feeds = new Map<string, SectionFeed>();

  for (const [municipality, areas] of [...byMunicipality.entries()].sort(([a], [b]) => a.localeCompare(b))) {
    if (areas.length < minSections) continue;
    areas.sort((a, b) => a.code.localeCompare(b.code));
    feeds.set(municipality, {
      format: SECTIONS_FORMAT,
      kind,
      updatedAt,
      municipality,
      areas,
    });
  }

  return feeds;
};
