/**
 * The types of the data of an election (`src/data/<election>/*.ts`). Each election folder has only data: the
 * types are here, once for all the elections. A module that an election does not have comes from
 * `src/data/_por-defecto/` (see the `election-modules` plugin in astro.config.mjs).
 */

/** Type of the election. */
export type ElectionKind = 'generales' | 'autonomicas' | 'municipales' | 'europeas';

/** A proclamation or correction of the official candidacies in the BOE (local PDF path or external BOE URL). */
export interface CandidaciesDocument {
  /** Path relative to the election's `public/<election>/` folder. */
  path?: string;
  /** Official BOE URL when the PDF is not hosted locally. */
  url?: string;
  /** Publication date in the BOE, ISO format (YYYY-MM-DD). */
  date: string;
}

/** Official candidacies proclamation and any subsequent corrections for an election. */
export interface CandidaciesSource {
  proclamation: CandidaciesDocument;
  corrections?: readonly CandidaciesDocument[];
}

/** The election of a folder (`eleccion.ts`). The interface and the texts of the site take its names from here. */
export interface ElectionInfo {
  /** Folder of the election, `<year>/<type>` or `<year>/<type>/<place>`. The same value as ELECTION in election.config.mjs. */
  id: string;
  year: number;
  kind: ElectionKind;
  /** The community or the town of the election; «España» for an election in all of Spain. */
  place: string;
  /** Short name: the mark of the logo and the favicon. */
  shortName: string;
  /** Name of the election, without the date. */
  name: string;
  /** Day of the vote, ISO format. */
  date: string;
  /** Day of the vote, as text. */
  longDate: string;
  /** Official candidacies proclamation and corrections (shown in «Quién se presenta»). */
  candidacies?: CandidaciesSource;
  /**
   * The sections of the site of this election: the folders of `src/secciones/` (integration `election-sections`).
   * «generales»: the full site of a general election. «inicio»: the home page of an election without programs yet.
   * «municipios»: the list of the municipalities.
   */
  sections: readonly string[];
}

// Calendar
export interface CalendarEvent {
  id: string;
  /** Local date (Spain) in the form YYYY-MM-DD. */
  date: string;
  /** Local last day (included) of an event of several days. */
  endDate?: string;
  /** Local times (Spain, winter time) for an event with hours. Without it, the event lasts the whole day. */
  time?: { from: string; to: string };
  /** The hours of the events inside the day (for example, the night of the election), in order. */
  schedule?: ScheduleItem[];
  title: string;
  description: string;
  source: 'official' | 'derived';
  /** The base of a derived date, for the reader who wants to check it. */
  basis?: string;
  /** Link to the document of the site that supports an official date. */
  documentPath?: string;
  /** Link to the page of the official site (Ministry of the Interior) that explains the event. */
  officialUrl?: string;
}

export interface ScheduleItem {
  /** Local time (Spain, winter time), `HH:MM`. */
  time: string;
  label: string;
  /** Page where the reader can follow this step. */
  url?: string;
}

// Chambers

export interface CongressGroup {
  id: string;
  acronym: string;
  name: string;
  /** Seats when the Congress was dissolved (6 October 2026). */
  seatsNow: number;
  /** Seats of the election of 2023. */
  seats2023: number;
  /** The usual color of the party. */
  color: string;
  /** A second color, for a party that looks like another party of the same election with one color. */
  color2?: string;
  /** The id of its program on this site, when it has one. */
  programId?: string;
  /**
   * The name it takes for the new election, when it changes. The presets of the old Congress (now, 2023) use the
   * old name and color; a Congress built from zero uses this one.
   */
  next?: { acronym: string; name: string; color: string; programId?: string };
}

export interface SenateGroup {
  id: string;
  acronym: string;
  name: string;
  /** Total seats in the Senate of the XV legislature (elected + autonomous). */
  seatsNow: number;
  /** Seats elected directly in the general election of 2023 (out of 208). */
  seats2023: number;
  /** Seats designated by regional parliaments (out of 58). */
  seatsAutonomous: number;
  /** The usual color of the party. */
  color: string;
  /** The id of its program on this site, when it has one. */
  programId?: string;
  /**
   * The name it takes for the new election, when it changes. The presets of the old Senate keep the
   * old name and color; starting a new Senate for 29N uses this one.
   */
  next?: { acronym: string; name: string; color: string; programId?: string };
}

// Polls

export interface PollParty<Id extends string = string> {
  id: Id;
  acronym: string;
  /** Nombre corto para la etiqueta al final de la línea, si las siglas son largas. */
  short?: string;
  /** `false`: la gráfica lo oculta al abrir la página; la leyenda lo muestra. */
  shown?: boolean;
  /** El color habitual del partido (los mismos de `congreso.ts`). */
  color: string;
}

export interface Pollster {
  id: string;
  name: string;
  /** Medio que publica sus encuestas. */
  media: string;
  /** Página oficial de la encuestadora o del medio donde publica. */
  url: string;
}

export interface Poll<Id extends string = string> {
  pollster: string;
  /** Fecha de publicación, AAAA-MM-DD. */
  date: string;
  url: string;
  checked: boolean;
  /** Porcentaje de voto estimado. `null`: la encuesta no lo publica. */
  values: Partial<Record<Id, number | null>>;
  /** Entrevistas de la muestra, si la publicación lo dice. Sin el dato, la gráfica usa `DEFAULT_SAMPLE`. */
  sample?: number;
  /** Escaños estimados: un número o la horquilla [mínimo, máximo] que publica la encuestadora. */
  seats?: Partial<Record<Id, number | [number, number] | null>>;
}

// Results

export type ResultsStatus = 'proximamente' | 'provisional' | 'definitivo';

/** A constituency of the Senate (LOREG, art. 165): a province, Ceuta, Melilla or an island. */
export interface SenateConstituency {
  /** El código INE de la provincia, o un nombre corto para una isla. */
  code: string;
  name: string;
  /** El código INE de la provincia a la que pertenece. */
  province: string;
  seats: number;
  share?: number;
  /** Otros nombres con que la fuente puede publicar la circunscripción. */
  aliases?: string[];
}

export interface ResultsParty {
  id: string;
  acronym: string;
  name: string;
  /** El color habitual del partido: el mismo de `congreso.ts` y `encuestas.ts`. */
  color: string;
  /** Segundo color, para el partido que con uno solo se confunde con otro de la misma elección (UCD y PNV). Ver `party-paint.ts`. */
  color2?: string;
  /** Escaños de la candidatura en la elección anterior (2023). */
  seats2023: number;
  /** Senadores elegidos en la elección anterior (2023), sin los designados por los parlamentos autonómicos. */
  senateSeats2023?: number;
  /** Escaños en la elección anterior a esta, si no es 2023. En las generales de 2023 son los de noviembre de 2019. Sustituye a `seats2023` como base de la comparación. */
  seatsPrevious?: number;
  /** Senadores elegidos en la elección anterior a esta (si se conocen). */
  senateSeatsPrevious?: number;
  /** Siglas con que el Ministerio puede publicar la candidatura (con federaciones y coaliciones). */
  aliases: string[];
  /** Provincias donde se presenta, solo para los partidos de ámbito autonómico. La simulación lo usa. */
  territory?: string[];
  programId?: string;
}

// Programs

/**
 * Editorial reading of each program: key findings that summarize the analysis.
 * Each finding cites the measures it relies on. The text is in Spanish because it is site content.
 */
export interface KeyFinding {
  title: string;
  text: string;
  /** Numbers of the measures that support the finding. */
  measureNumbers: number[];
}

export interface Stance {
  topic: string;
  party: string;
  side: 'a' | 'b' | 'matiz';
  measures: number[];
  note: string;
}
