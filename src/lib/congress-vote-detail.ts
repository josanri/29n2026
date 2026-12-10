/**
 * Pure helpers for the vote detail page (`/legislaturas/<id>/votacion/?id=<voteId>`):
 * - decodes the compact per-year deputy votes payload (`[year]-diputados.json`) for one vote;
 * - flags deputies whose individual vote differs from their party's majority position;
 * - orders seats for the Congress hemicycle either by party (left-to-right) or by vote position (Sí / Abstención / No / No votó).
 */
import { blocPosition, type CongressVote, type Position, type VoteCounts } from '@/lib/congress-votes';

export type HemicycleMode = 'chamber' | 'party' | 'vote';

export interface DeputySpanData {
  n: string;
  c?: string;
  t: [number, string, string, string?][];
}

export interface YearDeputiesData {
  ids: string[];
  diputados: DeputySpanData[];
  votos: string[];
}

export interface DeputyVote {
  name: string;
  constituency: string;
  blocId: string;
  group: string;
  /** Physical seat code in the Congress open data (`3603`, `1`..`9` for Mesa, `-1` for remote vote). */
  seat: string;
  position: Position;
  /** True when the deputy voted (not absent) differently from their party's majority position. */
  dissent: boolean;
}

const CHAR_TO_POSITION: Record<string, Position> = {
  S: 'si',
  N: 'no',
  A: 'abstencion',
  X: 'ausente',
};

const VOTE_ORDER: Record<Position, number> = {
  si: 0,
  abstencion: 1,
  no: 2,
  ausente: 3,
};

const ES_COLLATOR = new Intl.Collator('es');

/**
 * Decodes every active deputy's vote for `vote.id` from a year's deputies payload.
 * Returns an empty array for secret votes (or if the vote id is absent from the payload).
 */
export function resolveDeputyVotes(
  vote: Pick<CongressVote, 'id' | 'b'>,
  blocIds: readonly string[],
  data: YearDeputiesData | null,
): DeputyVote[] {
  if (!data) return [];
  const localIndex = data.ids.indexOf(vote.id);
  if (localIndex === -1) return [];
  const voteString = data.votos[localIndex];
  if (!voteString) return [];

  // Precompute each party's majority position to flag dissenters (excluding «otros»).
  const partyMajority = new Map<string, Position>();
  blocIds.forEach((blocId, index) => {
    if (blocId === 'otros') return;
    const counts = vote.b[index];
    if (!counts) return;
    const { position } = blocPosition(counts);
    if (position !== 'ausente') partyMajority.set(blocId, position);
  });

  const deputies: DeputyVote[] = [];
  for (let i = 0; i < data.diputados.length; i++) {
    const ch = voteString[i];
    const position = CHAR_TO_POSITION[ch];
    if (!position) continue;
    const dep = data.diputados[i];
    let span = dep.t[0];
    for (const candidate of dep.t) {
      if (candidate[0] <= localIndex) span = candidate;
      else break;
    }
    const group = span?.[1] ?? '';
    const blocId = span?.[2] ?? 'otros';
    const seat = span?.[3] ?? '';
    const majority = partyMajority.get(blocId);
    const dissent = position !== 'ausente' && majority !== undefined && position !== majority;
    deputies.push({
      name: dep.n,
      constituency: dep.c ?? '',
      blocId,
      group,
      seat,
      position,
      dissent,
    });
  }
  return deputies;
}

export interface HemicycleSeat {
  position: Position;
  blocId: string;
  deputy?: DeputyVote;
}

/**
 * Builds the ordered list of seats for the hemicycle SVG.
 * - With deputy data: one seat per active deputy, sorted by party (`party`) or by vote (`vote`).
 * - Without deputy data (secret vote): synthesizes seats directly from `totales` grouped by vote.
 */
export function buildHemicycleSeats(
  deputies: readonly DeputyVote[],
  blocIds: readonly string[],
  totales: VoteCounts,
  mode: HemicycleMode,
): HemicycleSeat[] {
  if (deputies.length === 0) {
    const seats: HemicycleSeat[] = [];
    const pairs: [Position, number][] = [
      ['si', totales[0]],
      ['abstencion', totales[2]],
      ['no', totales[1]],
      ['ausente', totales[3]],
    ];
    for (const [position, count] of pairs) {
      for (let i = 0; i < count; i++) seats.push({ position, blocId: '' });
    }
    return seats;
  }

  const blocRank = new Map(blocIds.map((id, index) => [id, index]));
  const rankOf = (blocId: string) => blocRank.get(blocId) ?? blocIds.length;

  const sorted = [...deputies].sort((a, b) => {
    if (mode === 'party') {
      return (
        rankOf(a.blocId) - rankOf(b.blocId) ||
        VOTE_ORDER[a.position] - VOTE_ORDER[b.position] ||
        ES_COLLATOR.compare(a.name, b.name)
      );
    }
    return (
      VOTE_ORDER[a.position] - VOTE_ORDER[b.position] ||
      rankOf(a.blocId) - rankOf(b.blocId) ||
      ES_COLLATOR.compare(a.name, b.name)
    );
  });

  return sorted.map((deputy) => ({
    position: deputy.position,
    blocId: deputy.blocId,
    deputy,
  }));
}

/**
 * Formats «Apellidos, Nombre» as «Nombre Apellidos» for friendlier reading while preserving fallback.
 */
export function formatDeputyName(raw: string): string {
  const comma = raw.indexOf(',');
  if (comma === -1) return raw.trim();
  const surnames = raw.slice(0, comma).trim();
  const given = raw.slice(comma + 1).trim();
  return given ? `${given} ${surnames}` : surnames;
}

export interface PartyArcSegment {
  blocId: string;
  count: number;
  startAngle: number;
  endAngle: number;
  midAngle: number;
  span: number;
  path: string;
  labelX: number;
  labelY: number;
}

/**
 * Computes outer SVG arc segments for each contiguous party wedge in `party` mode.
 * Angles run from π (left) to 0 (right) around `(centerX, centerY)`.
 */
export function partyArcSegments(
  seats: readonly HemicycleSeat[],
  positions: readonly { x: number; y: number }[],
  centerX: number,
  centerY: number,
  arcRadius: number,
  labelRadius: number,
): PartyArcSegment[] {
  const ranges = new Map<string, { count: number; maxAngle: number; minAngle: number }>();
  seats.forEach((seat, index) => {
    const pos = positions[index];
    if (!pos || !seat.blocId) return;
    const angle = Math.atan2(centerY - pos.y, pos.x - centerX);
    const existing = ranges.get(seat.blocId);
    if (!existing) {
      ranges.set(seat.blocId, { count: 1, maxAngle: angle, minAngle: angle });
    } else {
      existing.count += 1;
      if (angle > existing.maxAngle) existing.maxAngle = angle;
      if (angle < existing.minAngle) existing.minAngle = angle;
    }
  });

  const segments: PartyArcSegment[] = [];
  const gap = 0.012;
  for (const [blocId, { count, maxAngle, minAngle }] of ranges) {
    const rawSpan = maxAngle - minAngle;
    const pad = Math.min(gap, rawSpan * 0.25);
    const startAngle = maxAngle - pad;
    const endAngle = minAngle + pad;
    const span = Math.max(0.01, startAngle - endAngle);
    const midAngle = (startAngle + endAngle) / 2;

    const x1 = centerX + arcRadius * Math.cos(startAngle);
    const y1 = centerY - arcRadius * Math.sin(startAngle);
    const x2 = centerX + arcRadius * Math.cos(endAngle);
    const y2 = centerY - arcRadius * Math.sin(endAngle);
    const path = `M ${x1.toFixed(2)} ${y1.toFixed(2)} A ${arcRadius} ${arcRadius} 0 0 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`;

    const labelX = Number((centerX + labelRadius * Math.cos(midAngle)).toFixed(2));
    const labelY = Number((centerY - labelRadius * Math.sin(midAngle)).toFixed(2));
    segments.push({ blocId, count, startAngle, endAngle, midAngle, span, path, labelX, labelY });
  }
  return segments;
}

/** Max column index observed per `(sector-row)` across all legislatures (X–XV) of the Congress of Deputies. */
const SECTOR_ROW_CAPACITY: Record<string, number> = {
  '1-1': 8,
  '1-2': 10,
  '1-3': 12,
  '1-4': 15,
  '1-5': 17,
  '1-6': 16,
  '1-7': 16,
  '1-8': 20,
  '2-1': 4,
  '2-2': 7,
  '2-3': 10,
  '2-4': 12,
  '2-5': 16,
  '2-6': 16,
  '2-7': 16,
  '2-8': 21,
  '3-1': 8,
  '3-2': 10,
  '3-3': 12,
  '3-4': 15,
  '3-5': 17,
  '3-6': 16,
  '3-7': 16,
  '3-8': 20,
  '4-6': 6,
  '4-7': 6,
  '4-8': 7,
  '5-6': 6,
  '5-7': 6,
  '5-8': 3,
};

const MESA_X: Record<string, number> = {
  '1': 200,
  '2': 186,
  '3': 214,
  '4': 173,
  '5': 227,
  '6': 160,
  '7': 240,
  '8': 147,
  '9': 253,
};

export interface PhysicalSeatPoint {
  x: number;
  y: number;
  kind: 'hemicycle' | 'mesa';
  isPresidency?: boolean;
}

/**
 * Maps a real Congress of Deputies seat code (`SRCC` for sectors 1–5, `1`–`9` for the Mesa del Congreso)
 * to SVG coordinates around `(centerX, centerY)`. Returns `null` for remote votes (`-1`) or unknown codes.
 */
export function congressSeatPosition(seatCode: string, centerX = 200, centerY = 200): PhysicalSeatPoint | null {
  if (!seatCode || seatCode === '-1') return null;

  if (seatCode in MESA_X) {
    return {
      x: MESA_X[seatCode],
      y: centerY + 14,
      kind: 'mesa',
      isPresidency: seatCode === '1',
    };
  }

  if (seatCode.length !== 4) return null;
  const sector = Number(seatCode[0]);
  const row = Number(seatCode[1]);
  const col = Number(seatCode.slice(2));
  if (Number.isNaN(sector) || Number.isNaN(row) || Number.isNaN(col) || row < 1 || row > 8 || col < 1) return null;

  const cap = Math.max(SECTOR_ROW_CAPACITY[`${sector}-${row}`] ?? col, col);
  const radius = 80 + (row - 1) * 16;

  // Angular ranges in degrees: 180° is far left, 90° is top center, 0° is far right.
  let startDeg: number;
  let endDeg: number;
  if (row <= 5) {
    if (sector === 1) [startDeg, endDeg] = [178, 121];
    else if (sector === 2) [startDeg, endDeg] = [116, 64];
    else if (sector === 3) [startDeg, endDeg] = [59, 2];
    else return null;
  } else {
    if (sector === 4) [startDeg, endDeg] = [180, 163];
    else if (sector === 1) [startDeg, endDeg] = [160, 116];
    else if (sector === 2) [startDeg, endDeg] = [112, 68];
    else if (sector === 3) [startDeg, endDeg] = [64, 20];
    else if (sector === 5) [startDeg, endDeg] = [17, 0];
    else return null;
  }

  const t = cap <= 1 ? 0.5 : (col - 1) / (cap - 1);
  const rad = ((startDeg + t * (endDeg - startDeg)) * Math.PI) / 180;
  return {
    x: Number((centerX + radius * Math.cos(rad)).toFixed(2)),
    y: Number((centerY - radius * Math.sin(rad)).toFixed(2)),
    kind: 'hemicycle',
  };
}

/** Human-readable Spanish description of a Congress seat code for the inspector. */
export function describeSeat(seatCode: string): string {
  if (!seatCode) return '';
  if (seatCode === '-1') return 'Voto telemático';
  if (seatCode === '1') return 'Mesa del Congreso (Presidencia)';
  if (seatCode in MESA_X) return `Mesa del Congreso (asiento ${seatCode})`;
  if (seatCode.length === 4) {
    const row = Number(seatCode[1]);
    return row === 1 ? `Banco azul · Escaño ${seatCode}` : `Escaño ${seatCode}`;
  }
  return `Escaño ${seatCode}`;
}
