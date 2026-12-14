/**
 * Detects measures whose text states a quantity or a date: «un 3 % del PIB», «500.000 viviendas», «en 2030», «antes de
 * 2027», «en los primeros 100 días». It is a loose net, not a classifier: a context figure («el 80 % de los cultivos»)
 * matches too. It serves one rule: a program with such text and no figure and no deadline at all is suspect, because
 * the page of the program would say «ninguna concreta cifras ni plazos» (see `program-checks.ts`).
 */
const QUANTITY =
  /\d[\d.,]*\s?(?:%|por ?cien(?:to)?|€|euros|millones|millardos|mil\b|plazas|km|MW|horas|días|semanas|años|meses)|\b20[2-5]\d\b|\bantes de\b|primer(?:os)?\s+(?:año|\d+)/i;

/** Number of measures, among those given, whose title or text states a quantity or a date. */
export const countQuantifiedMeasures = (measures: ReadonlyArray<{ title?: string; text?: string }>): number =>
  measures.filter((measure) => QUANTITY.test(`${measure.title ?? ''} ${measure.text ?? ''}`)).length;

/** A program with fewer quantified measures than this is not flagged: a handful of context figures is normal. */
export const QUANTIFIED_MEASURES_THRESHOLD = 3;
