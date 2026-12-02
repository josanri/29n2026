/**
 * Unified directory of political parties across all elections in Electosfera (1977–2026):
 *   - General elections 2016–2026 from `partyHistories()` (with program links, measures, Congress & Senate seats).
 *   - Historical general elections 1977–2015 from `public/archivo/congreso/<ym>/resumen.json`.
 *   - European Parliament (1987–2024, with exact D'Hondt MEP seats), Municipal (1987–2023), and Cabildos Insulares (1987–2023)
 *     from `public/archivo/<kind>/<ym>/resumen.json`.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { compareText } from './format';
import { partyHistories, type PartyElectionEntry } from './party-history';

export type ArchivePartyKind = 'generales' | 'europeas' | 'municipales' | 'cabildos';

export interface PartyAppearance {
  kind: ArchivePartyKind;
  ym: string;
  year: number;
  date: string;
  shortLabel: string;
  href: string;
  votes: number;
  seats: number;
  senateSeats: number;
  share: number;
  measureCount: number;
  hasProgram: boolean;
  /** Rich Electosfera entry when available (2016–2026 general elections). */
  historyEntry?: PartyElectionEntry;
}

export interface UnifiedParty {
  id: string;
  /** Original `PartyHistory` ids that map to this canonical party (so legacy `/partidos/<id>/` routes still work). */
  aliases: string[];
  acronym: string;
  name: string;
  color: string;
  lightColor?: string;
  region?: string;
  profileHref: string;
  hasProfile: boolean;
  appearances: PartyAppearance[];
  kinds: ArchivePartyKind[];
  years: number[];
  hasSeats: boolean;
  hasProgram: boolean;
  peakCongressSeats: number;
  peakSeatsYear: number | null;
  peakShare: number;
}

const SPAIN_MEPS_BY_YEAR: Record<number, number> = {
  1987: 60, 1989: 60, 1994: 64, 1999: 64, 2004: 54, 2009: 50, 2014: 54, 2019: 54, 2024: 61,
};

function allocateDhondt(parties: { label: string; votes: number }[], totalSeats: number): Map<string, number> {
  const seats = new Map<string, number>();
  const quotients: { label: string; q: number; votes: number }[] = [];
  for (const p of parties) {
    if (p.votes <= 0) continue;
    for (let d = 1; d <= totalSeats; d += 1) {
      quotients.push({ label: p.label, q: p.votes / d, votes: p.votes });
    }
  }
  quotients.sort((a, b) => b.q - a.q || b.votes - a.votes);
  for (let i = 0; i < Math.min(totalSeats, quotients.length); i += 1) {
    const lbl = quotients[i].label;
    seats.set(lbl, (seats.get(lbl) ?? 0) + 1);
  }
  return seats;
}

const CANONICAL_META: Record<string, { acronym: string; name: string; color: string }> = {
  psoe: { acronym: 'PSOE', name: 'Partido Socialista Obrero Español', color: '#e30613' },
  pp: { acronym: 'PP', name: 'Partido Popular', color: '#1d84ce' },
  vox: { acronym: 'VOX', name: 'Vox', color: '#63be21' },
  sumar: { acronym: 'Sumar', name: 'Sumar', color: '#e51c55' },
  podemos: { acronym: 'Podemos', name: 'Podemos / Unidas Podemos', color: '#7a2c85' },
  cs: { acronym: 'Cs', name: 'Ciudadanos', color: '#f48f1d' },
  ucd: { acronym: 'UCD', name: 'Unión de Centro Democrático', color: '#1a8b5c' },
  cds: { acronym: 'CDS', name: 'Centro Democrático y Social', color: '#2ea44f' },
  iu: { acronym: 'IU', name: 'Izquierda Unida', color: '#a91e22' },
  pce: { acronym: 'PCE', name: 'Partido Comunista de España', color: '#b91c1c' },
  ciu: { acronym: 'CiU', name: 'Convergència i Unió', color: '#1b4f9c' },
  cdc: { acronym: 'CDC', name: 'Convergència Democràtica de Catalunya', color: '#0a4a9e' },
  junts: { acronym: 'Junts', name: 'Junts per Catalunya', color: '#00a99d' },
  erc: { acronym: 'ERC', name: 'Esquerra Republicana de Catalunya', color: '#ffa51f' },
  'eaj-pnv': { acronym: 'EAJ-PNV', name: 'Partido Nacionalista Vasco', color: '#2e8b57' },
  'eh-bildu': { acronym: 'EH Bildu', name: 'Euskal Herria Bildu', color: '#00c1a2' },
  hb: { acronym: 'HB', name: 'Herri Batasuna', color: '#4a7c2c' },
  ee: { acronym: 'EE', name: 'Euskadiko Ezkerra', color: '#3b9c5c' },
  ea: { acronym: 'EA', name: 'Eusko Alkartasuna', color: '#0f7a3e' },
  bng: { acronym: 'BNG', name: 'Bloque Nacionalista Galego', color: '#5bb5e6' },
  cc: { acronym: 'CC', name: 'Coalición Canaria', color: '#f4d03f' },
  upn: { acronym: 'UPN', name: 'Unión del Pueblo Navarro', color: '#1b4a8a' },
  pa: { acronym: 'PA', name: 'Partido Andalucista', color: '#16a34a' },
  par: { acronym: 'PAR', name: 'Partido Aragonés', color: '#eab308' },
  cha: { acronym: 'CHA', name: 'Chunta Aragonesista', color: '#dc2626' },
  uv: { acronym: 'UV', name: 'Unió Valenciana', color: '#2563eb' },
  compromis: { acronym: 'Compromís', name: 'Compromís', color: '#f0861e' },
  cup: { acronym: 'CUP', name: "Candidatura d'Unitat Popular", color: '#fff200' },
  upyd: { acronym: 'UPyD', name: 'Unión, Progreso y Democracia', color: '#e91e8c' },
  prc: { acronym: 'PRC', name: 'Partido Regionalista de Cantabria', color: '#7f1d1d' },
  fac: { acronym: 'FAC', name: 'Foro Asturias', color: '#1e40af' },
  gbai: { acronym: 'Geroa Bai', name: 'Geroa Bai', color: '#f97316' },
  'teruel-existe': { acronym: 'Teruel Existe', name: 'Teruel Existe', color: '#6b7280' },
  pacma: { acronym: 'PACMA', name: 'Partido Animalista Contra el Maltrato Animal', color: '#0BEC52' },
  psp: { acronym: 'PSP', name: 'Partido Socialista Popular', color: '#dc2626' },
};

const norm = (text: string) =>
  text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/\./g, '').toUpperCase().trim();

const slugOf = (text: string) =>
  norm(text).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'otro';

function canonicalId(rawIdOrLabel: string): string {
  const s = norm(rawIdOrLabel);
  if (s === 'PSOE' || s.startsWith('PSOE-') || s.startsWith('PSOE ') || s.startsWith('PSC') || s.endsWith('-PSOE') || s.startsWith('PSE-EE')) return 'psoe';
  if (s === 'PP' || s.startsWith('PP-') || s === 'AP' || s.startsWith('AP-') || s === 'CP' || s === 'CD' || s === 'UPN-PP') return 'pp';
  if (s === 'VOX') return 'vox';
  if (s === 'SUMAR' || s.startsWith('SUMAR')) return 'sumar';
  if (s === 'UNIDAS-PODEMOS' || s === 'PODEMOS' || s.startsWith('PODEMOS') || s.startsWith('UNIDAS PODEMOS') || s.startsWith('UNIDOS PODEMOS')) return 'podemos';
  if (s === 'CS' || s === "C'S" || s.startsWith('CIUDADANOS')) return 'cs';
  if (s === 'UCD' || s.startsWith('UCD-')) return 'ucd';
  if (s === 'CDS') return 'cds';
  if (s === 'PCE' || s === 'PCE-PSUC') return 'pce';
  if (s === 'IU' || s.startsWith('IU-') || s.startsWith('IZQUIERDA UNIDA')) return 'iu';
  if (s === 'CIU') return 'ciu';
  if (s === 'CDC' || s === 'DL') return 'cdc';
  if (s === 'JUNTS' || s.startsWith('JUNTS') || s.startsWith('JXCAT')) return 'junts';
  if (s === 'ERC' || s.startsWith('ERC-') || s.startsWith('ERC ')) return 'erc';
  if (s === 'PNV' || s === 'EAJ-PNV' || s.startsWith('EAJ-PNV')) return 'eaj-pnv';
  if (s === 'BILDU' || s === 'EHBILDU' || s === 'EH-BILDU' || s.startsWith('EH BILDU') || s === 'AMAIUR') return 'eh-bildu';
  if (s === 'HB') return 'hb';
  if (s === 'EE') return 'ee';
  if (s === 'EA') return 'ea';
  if (s === 'BNG' || s.startsWith('BNG-')) return 'bng';
  if (s === 'CC' || s === 'CCA' || s.startsWith('CCA-') || s.startsWith('CC-') || s.startsWith('COALICION CANARIA') || s === 'AIC') return 'cc';
  if (s === 'UPN' || s === 'NA+') return 'upn';
  if (s === 'PA' || s === 'PSA') return 'pa';
  if (s === 'PAR') return 'par';
  if (s === 'CHA') return 'cha';
  if (s === 'UV') return 'uv';
  if (s === 'COMPROMIS' || s.startsWith('COMPROMIS')) return 'compromis';
  if (s === 'CUP' || s.startsWith('CUP-')) return 'cup';
  if (s === 'UPYD' || s === 'UP Y D') return 'upyd';
  if (s === 'PRC') return 'prc';
  if (s === 'FAC' || s === 'FORO') return 'fac';
  if (s === 'GBAI' || s === 'GEROA BAI' || s === 'NABAI') return 'gbai';
  if (s === 'TERUEL-EXISTE' || s.includes('TERUEL EXISTE')) return 'teruel-existe';
  if (s === 'PACMA') return 'pacma';
  if (s === 'PSP') return 'psp';
  return slugOf(rawIdOrLabel);
}

interface ResumenParty {
  id?: string;
  acronym?: string;
  label?: string;
  name?: string;
  color?: string;
  votes: number;
  seats?: number;
  share?: number;
}

interface ResumenFile {
  ym: string;
  date: string;
  year?: number;
  shortName?: string;
  valid: number;
  parties?: ResumenParty[];
  islands?: { parties: ResumenParty[] }[];
}

let cached: { parties: UnifiedParty[]; years: number[]; byId: Map<string, UnifiedParty> } | null = null;

export function allUnifiedParties(): { parties: UnifiedParty[]; years: number[] } {
  if (cached) return { parties: cached.parties, years: cached.years };

  const map = new Map<string, {
    id: string;
    aliases: Set<string>;
    acronym: string;
    name: string;
    color: string;
    lightColor?: string;
    region?: string;
    appearances: Map<string, PartyAppearance>;
  }>();

  const ensure = (
    id: string,
    fallback: { acronym: string; name: string; color: string; lightColor?: string; region?: string; preferFallback?: boolean },
  ) => {
    let cur = map.get(id);
    if (!cur) {
      const canon = CANONICAL_META[id];
      cur = {
        id,
        aliases: new Set([id]),
        acronym: fallback.preferFallback ? fallback.acronym : (canon?.acronym ?? fallback.acronym),
        name: fallback.preferFallback ? fallback.name : (canon?.name ?? fallback.name),
        color: fallback.preferFallback ? fallback.color : (canon?.color ?? fallback.color),
        lightColor: fallback.lightColor,
        region: fallback.region,
        appearances: new Map(),
      };
      map.set(id, cur);
    }
    return cur;
  };

  // 1. Rich Electosfera party histories (2016–2026 general elections)
  const coveredGeneralYears = new Set<string>();
  for (const h of partyHistories()) {
    const id = canonicalId(h.id);
    const entry = ensure(id, {
      acronym: h.latest.acronym,
      name: h.latest.partyName,
      color: h.latest.color,
      lightColor: h.latest.lightColor,
      region: h.latest.region,
      preferFallback: true,
    });
    entry.aliases.add(h.id);
    entry.lightColor ??= h.latest.lightColor;
    entry.region ??= h.latest.region;

    for (const e of h.entries) {
      const ym = `${e.ctx.election.date.slice(0, 4)}${e.ctx.election.date.slice(5, 7)}`;
      coveredGeneralYears.add(ym);
      const year = Number(e.ctx.election.date.slice(0, 4));
      const key = `generales:${ym}`;
      entry.appearances.set(key, {
        kind: 'generales',
        ym,
        year,
        date: e.ctx.election.date,
        shortLabel: `${e.ctx.election.shortName} ${year}`,
        href: e.ctx.routes.party(h.id),
        votes: e.congress?.votes ?? 0,
        seats: e.congress?.seats ?? 0,
        senateSeats: e.senateSeats ?? 0,
        share: e.congress?.share ?? 0,
        measureCount: e.measureCount,
        hasProgram: e.program.hasProgram,
        historyEntry: e,
      });
    }
  }

  // 2. Historical Congreso (1977–2015) + Europeas, Municipales, Cabildos from `public/archivo/`
  const archivoDir = join(process.cwd(), 'public', 'archivo');
  const readKind = (folder: string, kind: ArchivePartyKind) => {
    const dir = join(archivoDir, folder);
    if (!existsSync(dir)) return;
    for (const ym of readdirSync(dir).sort()) {
      const p = join(dir, ym, 'resumen.json');
      if (!existsSync(p)) continue;
      const data = JSON.parse(readFileSync(p, 'utf8')) as ResumenFile;
      const year = data.year ?? Number(ym.slice(0, 4));

      const skipExisting = kind === 'generales' && coveredGeneralYears.has(ym);
      const mepSeats = kind === 'europeas' && data.parties && SPAIN_MEPS_BY_YEAR[year]
        ? allocateDhondt(data.parties.map((pt) => ({ label: pt.label ?? pt.acronym ?? '', votes: pt.votes })), SPAIN_MEPS_BY_YEAR[year])
        : null;

      let list: ResumenParty[] = [];
      if (kind === 'cabildos' && data.islands) {
        const agg = new Map<string, number>();
        for (const isl of data.islands) {
          for (const pt of isl.parties) {
            const lbl = pt.label ?? pt.acronym ?? '';
            if (lbl) agg.set(lbl, (agg.get(lbl) ?? 0) + pt.votes);
          }
        }
        list = [...agg.entries()]
          .sort((a, b) => b[1] - a[1])
          .slice(0, 12)
          .map(([label, votes]) => ({
            label,
            votes,
            share: data.valid > 0 ? Math.round((votes / data.valid) * 10000) / 100 : 0,
          }));
      } else {
        list = (data.parties ?? [])
          .filter((pt) => (pt.seats ?? 0) > 0 || (mepSeats?.get(pt.label ?? pt.acronym ?? '') ?? 0) > 0 || (pt.share ?? 0) >= 0.5)
          .slice(0, 18);
      }

      for (const pt of list) {
        const rawLabel = pt.acronym ?? pt.label ?? pt.id ?? '';
        if (!rawLabel) continue;
        const id = canonicalId(pt.id && !pt.id.startsWith('x-') ? pt.id : rawLabel);
        const key = `${kind}:${ym}`;
        if (skipExisting && map.get(id)?.appearances.has(key)) continue;

        const href = kind === 'generales' ? `/${year}/generales/resultados/` : `/${year}/${folder}/`;
        const shortLabel =
          kind === 'generales'
            ? `${data.shortName ?? year} ${year}`
            : kind === 'europeas'
              ? `PE ${year}`
              : kind === 'municipales'
                ? `Mun. ${year}`
                : `Cab. ${year}`;

        const rec = ensure(id, {
          acronym: pt.acronym ?? rawLabel,
          name: pt.name ?? rawLabel,
          color: pt.color ?? '#525252',
        });

        const existing = rec.appearances.get(key);
        const seats = mepSeats ? (mepSeats.get(pt.label ?? pt.acronym ?? '') ?? 0) : (pt.seats ?? 0);
        const share = pt.share ?? (data.valid > 0 ? Math.round((pt.votes / data.valid) * 10000) / 100 : 0);
        if (!existing) {
          rec.appearances.set(key, {
            kind,
            ym,
            year,
            date: data.date,
            shortLabel,
            href,
            votes: pt.votes,
            seats,
            senateSeats: 0,
            share,
            measureCount: 0,
            hasProgram: false,
          });
        } else {
          existing.votes += pt.votes;
          existing.seats += seats;
          existing.share = Math.round((existing.share + share) * 100) / 100;
        }
      }
    }
  };

  readKind('congreso', 'generales');
  readKind('europeas', 'europeas');
  readKind('municipales', 'municipales');
  readKind('cabildos', 'cabildos');

  const allYears = new Set<number>();
  const parties: UnifiedParty[] = [];
  const byId = new Map<string, UnifiedParty>();

  for (const rec of map.values()) {
    const appearances = [...rec.appearances.values()].sort(
      (a, b) => b.date.localeCompare(a.date) || a.kind.localeCompare(b.kind),
    );
    const kinds = [...new Set(appearances.map((a) => a.kind))];
    const years = [...new Set(appearances.map((a) => a.year))].sort((a, b) => b - a);
    for (const y of years) allYears.add(y);

    let peakCongressSeats = 0;
    let peakSeatsYear: number | null = null;
    for (const a of appearances) {
      if (a.kind === 'generales' && a.seats > peakCongressSeats) {
        peakCongressSeats = a.seats;
        peakSeatsYear = a.year;
      }
    }
    const hasSeats = appearances.some((a) => a.seats > 0 || a.senateSeats > 0);
    const hasProgram = appearances.some((a) => a.hasProgram);
    const peakShare = Math.max(0, ...appearances.map((a) => a.share));

    const party: UnifiedParty = {
      id: rec.id,
      aliases: [...rec.aliases],
      acronym: rec.acronym,
      name: rec.name,
      color: rec.color,
      lightColor: rec.lightColor,
      region: rec.region,
      profileHref: `/partidos/${rec.id}/`,
      hasProfile: true,
      appearances,
      kinds,
      years,
      hasSeats,
      hasProgram,
      peakCongressSeats,
      peakSeatsYear,
      peakShare,
    };
    parties.push(party);
    for (const alias of party.aliases) byId.set(alias, party);
  }

  parties.sort(
    (a, b) =>
      Number(b.hasSeats) - Number(a.hasSeats) ||
      b.peakCongressSeats - a.peakCongressSeats ||
      b.appearances.length - a.appearances.length ||
      b.peakShare - a.peakShare ||
      compareText(a.acronym, b.acronym),
  );

  cached = { parties, years: [...allYears].sort((a, b) => b - a), byId };
  return { parties: cached.parties, years: cached.years };
}

/** Looks up a unified party by its canonical id or any legacy `PartyHistory` alias id. */
export function unifiedPartyById(id: string): UnifiedParty | undefined {
  if (!cached) allUnifiedParties();
  return cached!.byId.get(id);
}
