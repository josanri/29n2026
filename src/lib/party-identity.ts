/**
 * The id of a party in the archive, from the acronym that the results give it. The rules are data, in
 * `src/data/identidades-partidos.json`; the first rule that matches gives the id:
 *
 * - `contextuales`: an acronym that means another party in one election only («PP» in 1982 is the Partido Proverista).
 * - `partidos`: the acronyms of each party in every election («PSOE-A», «PSC», «PSE-EE» are the PSOE).
 *
 * Without a rule, the id is the slug of the acronym. To join two names of the same party, add them to its rule.
 */
import rules from '@/data/identidades-partidos.json';

/** The acronym as the rules compare it: no accents, no dots, in capital letters. */
export const normalizeAcronym = (text: string) =>
  text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/\./g, '').toUpperCase().trim();

const slugOf = (text: string) =>
  normalizeAcronym(text).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'otro';

interface AcronymMatch {
  iguales?: string[];
  empiezan?: string[];
  terminan?: string[];
  contienen?: string[];
  /** The acronym must not contain any of these («COMPROMÍS», but not «COMPROMISO»). */
  sinContener?: string[];
}

interface PartyRule extends AcronymMatch {
  id: string;
  porque?: string;
}

interface ContextRule extends PartyRule {
  tipo?: string;
  año?: number;
  /** The election as `YYYYMM` («202305»). */
  fecha?: string;
  /** Only for elections before this year. */
  antesDe?: number;
  /** Not when the results already give the party this id. */
  salvoId?: string;
}

const matches = (rule: AcronymMatch, acronym: string) => {
  if (rule.sinContener?.some((text) => acronym.includes(text))) return false;
  return Boolean(
    rule.iguales?.includes(acronym) ||
      rule.empiezan?.some((text) => acronym.startsWith(text)) ||
      rule.terminan?.some((text) => acronym.endsWith(text)) ||
      rule.contienen?.some((text) => acronym.includes(text)),
  );
};

const PARTY_RULES: PartyRule[] = rules.partidos;
const CONTEXT_RULES: ContextRule[] = rules.contextuales;

/** The id of a party from its id or its acronym, in any election. */
export function canonicalPartyId(idOrAcronym: string): string {
  const acronym = normalizeAcronym(idOrAcronym);
  return PARTY_RULES.find((rule) => matches(rule, acronym))?.id ?? slugOf(idOrAcronym);
}

export interface PartyInElection {
  kind: string;
  year: number;
  /** The election as `YYYYMM`. */
  ym: string;
  acronym: string;
  /** The id that the results give it, if any. */
  id?: string;
}

/** The rule of one election that gives this acronym another party, if any. */
export const contextRuleFor = ({ kind, year, ym, acronym, id }: PartyInElection) =>
  CONTEXT_RULES.find(
    (rule) =>
      (rule.tipo === undefined || rule.tipo === kind) &&
      (rule.año === undefined || rule.año === year) &&
      (rule.fecha === undefined || rule.fecha === ym) &&
      (rule.antesDe === undefined || year < rule.antesDe) &&
      (rule.salvoId === undefined || rule.salvoId !== id) &&
      matches(rule, normalizeAcronym(acronym)),
  );

/** The id of a party in one election: the rule of that election, or its id in every election. */
export function partyIdInElection(party: PartyInElection): string {
  const context = contextRuleFor(party);
  if (context) return context.id;
  return canonicalPartyId(party.id && !party.id.startsWith('x-') ? party.id : party.acronym);
}
