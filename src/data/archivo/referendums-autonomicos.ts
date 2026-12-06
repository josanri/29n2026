/**
 * Official autonomous community referendums in Spain (1979–2007).
 * Source: Junta Electoral Central (JEC) agreements published in the Boletín Oficial del Estado (BOE).
 */
export interface RegionalReferendum {
  id: string;
  communitySlug: string;
  communityName: string;
  date: string;
  year: number;
  shortName: string;
  name: string;
  question: string;
  census: number;
  voters: number;
  valid: number;
  yes: number;
  no: number;
  blank: number;
  nullVotes: number;
  turnout: number;
  yesShare: number;
  noShare: number;
  blankShare: number;
  boeRef: string;
  note?: string;
}

const pct = (part: number, total: number) => (total > 0 ? Math.round((part / total) * 10000) / 100 : 0);

function makeReferendum(
  raw: Omit<RegionalReferendum, 'valid' | 'turnout' | 'yesShare' | 'noShare' | 'blankShare'> & {
    valid?: number;
  },
): RegionalReferendum {
  const valid = raw.valid ?? raw.yes + raw.no + raw.blank;
  return {
    ...raw,
    valid,
    turnout: pct(raw.voters, raw.census),
    yesShare: pct(raw.yes, valid),
    noShare: pct(raw.no, valid),
    blankShare: pct(raw.blank, valid),
  };
}

export const REGIONAL_REFERENDUMS: readonly RegionalReferendum[] = [
  makeReferendum({
    id: 'andalucia-2007',
    communitySlug: 'andalucia',
    communityName: 'Andalucía',
    date: '2007-02-18',
    year: 2007,
    shortName: 'Reforma Estatuto 2007',
    name: 'Referéndum sobre la reforma del Estatuto de Autonomía de Andalucía',
    question: '¿Aprueba el Proyecto de Estatuto de Autonomía para Andalucía?',
    census: 6_186_072,
    voters: 2_217_833,
    yes: 1_920_944,
    no: 207_955,
    blank: 67_853,
    nullVotes: 21_081,
    boeRef: 'JEC · BOE núm. 64, de 15 de marzo de 2007',
  }),
  makeReferendum({
    id: 'cataluna-2006',
    communitySlug: 'cataluna',
    communityName: 'Cataluña',
    date: '2006-06-18',
    year: 2006,
    shortName: 'Reforma Estatut 2006',
    name: 'Referéndum sobre la reforma del Estatuto de Autonomía de Cataluña',
    question: '¿Aprueba el proyecto de Estatuto de Autonomía de Cataluña?',
    census: 5_310_103,
    voters: 2_594_167,
    yes: 1_899_897,
    no: 533_742,
    blank: 137_207,
    nullVotes: 23_321,
    boeRef: 'JEC · BOE núm. 158, de 4 de julio de 2006',
  }),
  makeReferendum({
    id: 'andalucia-1981',
    communitySlug: 'andalucia',
    communityName: 'Andalucía',
    date: '1981-10-20',
    year: 1981,
    shortName: 'Estatuto Andalucía 1981',
    name: 'Referéndum del Estatuto de Autonomía de Andalucía',
    question: '¿Aprueba el proyecto de Estatuto de Autonomía para Andalucía?',
    census: 4_543_836,
    voters: 2_430_613,
    yes: 2_172_577,
    no: 170_190,
    blank: 69_873,
    nullVotes: 17_973,
    boeRef: 'JEC · BOE núm. 302, de 18 de diciembre de 1981',
  }),
  makeReferendum({
    id: 'galicia-1980',
    communitySlug: 'galicia',
    communityName: 'Galicia',
    date: '1980-12-21',
    year: 1980,
    shortName: 'Estatuto Galicia 1980',
    name: 'Referéndum del Estatuto de Autonomía de Galicia',
    question: '¿Aprueba el proyecto de Estatuto de Autonomía para Galicia?',
    census: 2_172_898,
    voters: 614_218,
    yes: 450_556,
    no: 121_448,
    blank: 28_381,
    nullVotes: 13_833,
    boeRef: 'JEC · BOE núm. 9, de 10 de enero de 1981',
  }),
  makeReferendum({
    id: 'andalucia-1980',
    communitySlug: 'andalucia',
    communityName: 'Andalucía',
    date: '1980-02-28',
    year: 1980,
    shortName: 'Iniciativa 28F 1980',
    name: 'Referéndum sobre la iniciativa del proceso autonómico de Andalucía (art. 151 CE)',
    question: '¿Da usted su acuerdo a la ratificación de la iniciativa prevista en el artículo 151 de la Constitución a efectos de su tramitación por el procedimiento establecido en dicho artículo?',
    census: 4_397_029,
    voters: 2_753_296,
    yes: 2_441_345,
    no: 151_843,
    blank: 133_568,
    nullVotes: 26_540,
    boeRef: 'JEC · 28 de febrero de 1980',
    note: 'Requería mayoría absoluta del censo en cada provincia; en Almería el SÍ quedó en el 42,31 % del censo y las Cortes desbloquearon la vía del art. 151 mediante ley orgánica.',
  }),
  makeReferendum({
    id: 'cataluna-1979',
    communitySlug: 'cataluna',
    communityName: 'Cataluña',
    date: '1979-10-25',
    year: 1979,
    shortName: 'Estatut de Sau 1979',
    name: 'Referéndum del Estatuto de Autonomía de Cataluña',
    question: '¿Aprueba el proyecto de Estatuto de Autonomía de Cataluña?',
    census: 4_421_965,
    voters: 2_639_951,
    yes: 2_327_038,
    no: 204_957,
    blank: 93_784,
    nullVotes: 14_172,
    boeRef: 'JEC · BOE núm. 269, de 9 de noviembre de 1979',
  }),
  makeReferendum({
    id: 'pais-vasco-1979',
    communitySlug: 'pais-vasco',
    communityName: 'País Vasco',
    date: '1979-10-25',
    year: 1979,
    shortName: 'Estatuto de Gernika 1979',
    name: 'Referéndum del Estatuto de Autonomía del País Vasco',
    question: '¿Aprueba el proyecto de Estatuto de Autonomía para el País Vasco?',
    census: 1_565_541,
    voters: 925_692,
    yes: 832_902,
    no: 50_788,
    blank: 31_390,
    nullVotes: 10_612,
    boeRef: 'JEC · BOE núm. 269, de 9 de noviembre de 1979',
  }),
];
