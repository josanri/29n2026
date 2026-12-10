/**
 * Reads the votes of one session of the plenary of the Congress from the text of its «Diario de Sesiones» (the PDF of
 * `https://www.congreso.es/public_oficiales/L<n>/CONG/DS/PL/PL_<nnn>.PDF`, as `pdftotext` gives it, in reading order).
 * The legislatures I to IX (1979–2011) have no open data of each vote: the Diario gives only the totals.
 *
 * Each vote of the Diario is: a heading of the item («— Del Grupo Parlamentario Popular, sobre…»), a sentence of the
 * President («Votamos la enmienda número 32…»), «Comienza la votación», the result («Efectuada la votación, dio el
 * siguiente resultado: votos emitidos, 333; a favor, 154; en contra, 170; abstenciones, nueve.») and the sentence of
 * the President after it («Queda rechazada.»). The texts before 1990 come from an OCR and have errors: the parser
 * accepts a misspelt key and a letter O in a number. This file has no `@/` import: the script (Node) uses it too.
 */

export interface SessionTextVote {
  /** The heading of the item, when the text has one before the vote. */
  materia?: string;
  /** The sentence of the President (or the text) that says what is voted. */
  texto: string;
  /** Yes, no, abstention. */
  totales: [number, number, number];
  /** The votes cast, as the Diario says (it can include blank and void votes). */
  emitidos?: number;
  /** What the President says after the vote: approved or rejected. */
  resultado?: 'aprobada' | 'rechazada';
  /** The sentence of the President after the vote («Queda aprobada la enmienda número 32…»). */
  presidencia?: string;
  /** The totals (with blank and void votes) do not add up to the votes cast: an OCR error, or a key not read. */
  revisar?: true;
}

/** One vote of `src/data/congreso/<id>/totales.json`: the vote of the Diario, with its session and the item by index. */
export interface TotalsVote extends Omit<SessionTextVote, 'materia'> {
  /** `<sesión>-<n>`: the number of the Diario and the order of the vote in it. */
  id: string;
  fecha: string;
  /** The number of the Diario of the plenary (`PL_<nnn>.PDF`). */
  sesion: number;
  /** The index of the heading of the item in `materias`. */
  m?: number;
  /** A vote of the Diputación Permanente. */
  permanente?: true;
}

/** The votes of one legislature before the open data (`src/data/congreso/<id>/totales.json`). */
export interface CongressTotalsFile {
  legislatura: string;
  fuente: string;
  /** The URL of a Diario, with `{n}` for its number (`001`). */
  diario: string;
  descargado: string;
  materias: string[];
  votaciones: TotalsVote[];
}

export interface SessionText {
  /** `YYYY-MM-DD`, from «celebrada el martes 8 de septiembre de 2009». */
  fecha?: string;
  /** A session of the Diputación Permanente (the body that acts when the Congress is dissolved), not of the plenary. */
  permanente?: true;
  votes: SessionTextVote[];
}

const UNITS: Record<string, number> = {
  cero: 0, ninguno: 0, ninguna: 0, un: 1, uno: 1, una: 1, dos: 2, tres: 3, cuatro: 4, cinco: 5, seis: 6, siete: 7, ocho: 8,
  nueve: 9, diez: 10, once: 11, doce: 12, trece: 13, catorce: 14, quince: 15, dieciséis: 16, dieciseis: 16, diecisiete: 17,
  dieciocho: 18, diecinueve: 19, veinte: 20, veintiún: 21, veintiun: 21, veintiuno: 21, veintiuna: 21, veintidós: 22,
  veintidos: 22, veintitrés: 23, veintitres: 23, veinticuatro: 24, veinticinco: 25, veintiséis: 26, veintiseis: 26,
  veintisiete: 27, veintiocho: 28, veintinueve: 29,
};
const TENS: Record<string, number> = { treinta: 30, cuarenta: 40, cincuenta: 50, sesenta: 60, setenta: 70, ochenta: 80, noventa: 90 };

/**
 * A number in digits or in words («nueve», «treinta y una»), with the OCR errors O→0 and l→1 in digits, a period
 * before it («abstenciones. tres») and a stray letter before the digits («k67»).
 */
export function parseVoteNumber(text: string): number | undefined {
  const value = text.trim().toLowerCase().replace(/[.,;:)]+$/, '').replace(/^[.:]\s*/, '');
  if (/^[\dol]{1,3}$/.test(value) && /\d/.test(value)) return Number(value.replace(/o/g, '0').replace(/l/g, '1'));
  if (/^[a-z]\d{1,3}$/.test(value)) return Number(value.slice(1));
  const words = value.split(/\s+/);
  if (words.length === 1 && words[0] in UNITS) return UNITS[words[0]];
  if (words[0] in TENS) {
    if (words.length === 1) return TENS[words[0]];
    if (words.length === 3 && words[1] === 'y' && words[2] in UNITS && UNITS[words[2]] < 10) return TENS[words[0]] + UNITS[words[2]];
  }
  return undefined;
}

const MONTHS = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];

/** The date of the session: «celebrada el miércoles, 18 de junio de 1980», or the first header «18 DE JUNIO DE 198O». */
export function sessionDate(text: string): string | undefined {
  const head = text.slice(0, 6000);
  const patterns = [
    /celebrad[ao]\s+el\s+[a-záéíóúñ]+,?\s+(\d{1,2})\s+de\s+([a-záéíóúñ]+)\s+de\s+([\dOl]{4})/i,
    /(\d{1,2})\s+de\s+([a-záéíóúñ]+)\s+de\s+(1[9][\dOl]{2}|2[0O][\dOl]{2})/i,
  ];
  for (const pattern of patterns) {
    const match = head.match(pattern);
    if (!match) continue;
    const month = MONTHS.indexOf(match[2].toLowerCase().replace('setiembre', 'septiembre'));
    const year = match[3].replace(/O/g, '0').replace(/l/g, '1');
    if (month < 0 || !/^(19[789]\d|20[01]\d)$/.test(year)) continue;
    return `${year}-${String(month + 1).padStart(2, '0')}-${match[1].padStart(2, '0')}`;
  }
  return undefined;
}

/** The keys of a result, tolerant of the OCR («votos mnitidm»). */
const KEYS: [RegExp, 'emitidos' | 'si' | 'no' | 'abs' | 'otro'][] = [
  [/(?:vot[a-z]*\s+)?[a-z]{0,3}[mn]iti[a-z]*/gi, 'emitidos'],
  [/a\s*fav[a-z]*/gi, 'si'],
  [/en\s*c[a-z]{2}tr[a-z]*/gi, 'no'],
  [/abs[a-z]*ci[a-z]*/gi, 'abs'],
  [/(?:votos\s+)?(?:nulos?|en\s+blanco)/gi, 'otro'],
];

/** The totals of one result: «votos emitidos, 333; a favor, 154; en contra, 170; abstenciones, nueve». */
export function parseResult(segment: string) {
  const found: { index: number; end: number; key: (typeof KEYS)[number][1] }[] = [];
  for (const [pattern, key] of KEYS) {
    for (const match of segment.matchAll(pattern)) found.push({ index: match.index!, end: match.index! + match[0].length, key });
  }
  found.sort((a, b) => a.index - b.index);
  const values: Partial<Record<(typeof KEYS)[number][1], number>> = {};
  found.forEach((item, i) => {
    const region = segment.slice(item.end, found[i + 1]?.index ?? segment.length);
    // The first number of the region; after «más», the last: «341 más 3 votos telemáticos, 344» is 344.
    const candidates = region.split(/[;,]/).map((part) => parseVoteNumber(part)).filter((n): n is number => n !== undefined);
    const fallback = [...region.matchAll(/\b[\dOl]{1,3}\b/g)].map((m) => parseVoteNumber(m[0])).filter((n): n is number => n !== undefined);
    const pick = /m[aá]s\s/i.test(region) ? (list: number[]) => list.at(-1) : (list: number[]) => list[0];
    const value = pick(candidates) ?? pick(fallback);
    if (value !== undefined && values[item.key] === undefined) values[item.key] = value;
  });
  return values.si === undefined && values.no === undefined ? numberFirst(segment) : values;
}

/** The form of the first legislature: «306 votos emitidos; 304 favorables; uno negativo; una abstención». */
const NUMBER_FIRST_KEYS: [RegExp, (typeof KEYS)[number][1]][] = [
  [/miti/i, 'emitidos'],
  [/favor/i, 'si'],
  [/negativ|contra/i, 'no'],
  [/absten/i, 'abs'],
  [/nulo|blanco/i, 'otro'],
];

function numberFirst(segment: string) {
  const values: Partial<Record<(typeof KEYS)[number][1], number>> = {};
  for (const part of segment.split(/[;:]/)) {
    const match = part.trim().match(/^([\dOl]{1,3}|[a-záéíóúñ]+(?:\s+y\s+[a-záéíóúñ]+)?)\s*(?:votos?\s+)?([a-záéíóúñ]+)/i);
    if (!match) continue;
    const value = parseVoteNumber(match[1]);
    const key = NUMBER_FIRST_KEYS.find(([pattern]) => pattern.test(match[2]))?.[1];
    if (value !== undefined && key && values[key] === undefined) values[key] = value;
  }
  return values;
}

/** «Efectuada la votación, dio el siguiente resultado:», with OCR errors («Ekctuada»), or the form of a roll call. */
const RESULT =
  /(?:E\S{1,5}ad[ao]\s*la\s*vota\S{1,4}\s*[,.]?\s*di\S\s*el\s*siguiente\s*resultado|resultado\s+de\s+la\s+votaci\S{1,3}n\s*,?\s*que\s+es\s+el\s+siguiente)\s*:?/i;
const START = /Comienza\s+la\s+vota\S{1,4}/i;
const SPEAKER = /^\$?\s*(?:El|La)\s*se\S{1,4}\s+\S?(?:VICE)?PRES\S*(?:\s*\([^)]*\))?\s*[:.]?\s*|^\$?\s*(?:El|La)\s+se[ñn]\w*\s+[A-ZÁÉÍÓÚÑ][^:]{0,60}?:\s*/;
/**
 * What the President says after a vote: «Queda aprobada», «Quedan rechazadas», «Ha sido tomada en consideración»,
 * «No ha sido aceptada», or only «Rechazadas.» at the start of the sentence.
 */
const OUTCOME =
  /(?:^|(?:Queda(?:n)?|ha(?:n)?\s+sido|fue(?:ron)?)\s*,?\s*(?:[a-záéíóúñ ,]{0,30}?)\s*)(aprobad|rechazad|aceptad|desestimad|tomad[ao]s?\s+en\s+consideraci)[a-zóo]*/i;

function outcomeOf(source: string): { resultado: 'aprobada' | 'rechazada'; sentence: string } | undefined {
  const text = source.replace(SPEAKER, '');
  const match = text.match(OUTCOME);
  if (!match) return undefined;
  // A bare «Rechazadas.» counts only as the first word of the President.
  if (match.index === 0 && !/^(?:Queda|ha|fue)/i.test(match[0]) && text === source) return undefined;
  const approved = /aprobad|aceptad|tomad/i.test(match[1]);
  const negated = /(?:^|\s)no\s*$/i.test(text.slice(Math.max(0, match.index! - 4), match.index!)) || /^no\s/i.test(match[0]);
  const start = Math.max(0, text.lastIndexOf('.', match.index!) + 1);
  return { resultado: approved !== negated ? 'aprobada' : 'rechazada', sentence: clean(text.slice(start).split(/(?<=\.)\s/)[0]) };
}
const HEADING = /^[—–-]\s*(?:Del?|De\s+la|DEL?|DE\s+LA|Sobre|SOBRE|Proyecto|PROYECTO|Proposici|PROPOSICI)\b/;

const clean = (text: string) => text.replace(/\s+/g, ' ').replace(/\s+([.,;:])/g, '$1').trim();
const cut = (text: string, max: number) => (text.length > max ? `${text.slice(0, max - 1).replace(/\s+\S*$/, '')}…` : text);

/** An upper-case heading («— DEL GRUPO PARLAMENTARIO…») in sentence case, or the mixed-case one of the summary. */
function headingText(line: string, byFile: Map<string, string>) {
  const text = clean(line.replace(/^[—–-]\s*/, '').replace(/[.\s]*(?:\.\s?){3,}\s*\d*\s*$/, ''));
  const file = text.match(/expediente\s+(\d{3}\/\d{6})/i)?.[1];
  if (file && byFile.has(file)) return byFile.get(file)!;
  const letters = text.replace(/\([^)]*\)/g, '').replace(/[^a-záéíóúñ]/gi, '');
  const upper = letters.replace(/[^A-ZÁÉÍÓÚÑ]/g, '').length;
  if (letters.length > 0 && upper / letters.length > 0.8) return text.charAt(0) + text.slice(1).toLowerCase();
  return text;
}

/** Removes the parts of a heading that do not say what is voted: the bulletin and the number of the file. */
const shortHeading = (text: string) =>
  cut(clean(text.replace(/«BOCG[^»]*»[^.(]*\.?/g, '').replace(/\(\s*N[uú]mero\s+de\s+expediente[^)]*\)\.?/gi, '')).replace(/[,.]$/, ''), 260);

export function parseSessionText(raw: string): SessionText {
  const text = raw.replace(/\f/g, '\n').replace(/\r/g, '');
  const lines = text.split('\n').map((line) => line.trim());
  const votes: SessionTextVote[] = [];

  // The summary gives each heading with its file number in mixed case; the body repeats it in upper case.
  const byFile = new Map<string, string>();
  for (const match of text.matchAll(/[—–-]\s*(Del?\s[^—–]{10,600}?\(N[uú]mero de expediente (\d{3}\/\d{6})\.?\))/g)) {
    if (!byFile.has(match[2]) && /[a-z]/.test(match[1])) byFile.set(match[2], clean(match[1].replace(/-\n/g, '')));
  }

  let heading: string | undefined;
  let lastVoteLine = -1;
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (HEADING.test(line) && line.length > 15) {
      // A heading in two columns wraps: join the next lines until it ends.
      let full = line;
      for (let j = i + 1; j < lines.length && j <= i + 4 && !/[.)»]\s*$/.test(full); j++) {
        if (!lines[j] || RESULT.test(lines[j]) || START.test(lines[j]) || SPEAKER.test(lines[j])) break;
        full = full.replace(/-$/, '') + (full.endsWith('-') ? '' : ' ') + lines[j];
      }
      heading = headingText(full, byFile);
    }
    const result = line.match(RESULT);
    if (!result) continue;

    // The result can go on in the next line (a page break).
    let segment = line.slice(result.index! + result[0].length);
    for (let j = i + 1; j < lines.length && j <= i + 4 && !/\.\s*$/.test(segment.trim()); j++) {
      if (!lines[j] || /^CONGRESO|^Congreso$|N[uú]m\.\s*\d+\s*$|^-\s*\d+\s*-$/.test(lines[j])) continue;
      // A word cut at the end of the line («cin-» «co») goes back together.
      segment = /[a-záéíóúñ]-\s*$/i.test(segment) ? segment.replace(/-\s*$/, '') + lines[j] : `${segment} ${lines[j]}`;
    }
    segment = segment.split(/\.\s+(?=[A-ZÁÉÍÓÚÑ(])|\.$/)[0];
    const values = parseResult(segment);
    if (values.si === undefined && values.no === undefined) continue;

    // What is voted: the last sentence before «Comienza la votación», after the previous vote.
    let start = -1;
    for (let j = i; j > lastVoteLine && j >= i - 12; j--) if (START.test(lines[j])) { start = j; break; }
    let said = '';
    if (start >= 0) {
      const before = lines[start].split(START)[0].trim();
      said = before;
      for (let j = start - 1; !said && j > lastVoteLine && j >= start - 6; j--) {
        if (lines[j].length > 20 && !/^\(/.test(lines[j]) && !/^CONGRESO|N[uú]m\.\s*\d+\s*$/.test(lines[j])) said = lines[j].split(START)[0];
      }
    }
    said = clean(said.replace(SPEAKER, '').replace(/\(Pausa\.?\)/gi, '').replace(/^Queda\w*\s+(?:aprobad|rechazad)[^.]*\.\s*/i, ''));

    // What the President says after it.
    let presidencia: string | undefined;
    let resultado: SessionTextVote['resultado'];
    for (let j = i; j < lines.length && j <= i + 3; j++) {
      // The next vote starts: this one has no outcome in the text.
      if (j > i && (RESULT.test(lines[j]) || START.test(lines[j].split(/(?<=\.)\s/)[0]))) break;
      const source = j === i ? line.slice(result.index! + result[0].length + segment.length) : lines[j];
      const outcome = outcomeOf(source);
      if (!outcome) continue;
      resultado = outcome.resultado;
      presidencia = cut(outcome.sentence, 240);
      break;
    }

    votes.push({
      ...(heading ? { materia: shortHeading(heading) } : {}),
      texto: cut(said, 280),
      totales: [values.si ?? 0, values.no ?? 0, values.abs ?? 0],
      ...(values.emitidos !== undefined ? { emitidos: values.emitidos } : {}),
      ...(resultado ? { resultado, presidencia } : {}),
      ...(values.emitidos !== undefined && (values.si ?? 0) + (values.no ?? 0) + (values.abs ?? 0) + (values.otro ?? 0) !== values.emitidos
        ? { revisar: true as const }
        : {}),
    });
    lastVoteLine = i;
  }
  const permanente = /Sesi\S{1,2}n\s+de\s+la\s+Diputaci/i.test(text.slice(0, 6000));
  return { fecha: sessionDate(text), ...(permanente ? { permanente: true as const } : {}), votes };
}
