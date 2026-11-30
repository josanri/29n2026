import type { Poll as SharedPoll, PollParty as SharedPollParty, Pollster } from '@/lib/election-data';

/** Sin encuestas todavía. */
export type PollPartyId = string;
export type PollParty = SharedPollParty<PollPartyId>;
export type Poll = SharedPoll<PollPartyId>;
export type { Pollster };

/** El paso de Sumar a Frente Amplio solo es de 2026. Vacío: no se aplica. */
export const FRENTE_AMPLIO_FROM = '';
export const DEFAULT_SAMPLE = 1000;
export const pollParties: PollParty[] = [];
export const pollsters: Pollster[] = [];
export const pollAggregator = { name: 'Mapa Electoral', url: 'https://mapaelectoral.es/encuestas/' };
export const polls: Poll[] = [];
