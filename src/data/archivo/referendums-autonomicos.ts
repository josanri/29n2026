/**
 * Official autonomous community referendums in Spain (1979–2007).
 * Source: Junta Electoral Central (JEC) agreements published in the Boletín Oficial del Estado (BOE).
 */
export interface RegionalReferendumProvince {
  code: string;
  name: string;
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
  yesCensusShare: number;
}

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
  /** True when approval required an absolute majority of the census in every province (art. 151 CE). */
  censusMajorityRequired?: boolean;
  provinces: readonly RegionalReferendumProvince[];
}

const pct = (part: number, total: number) => (total > 0 ? Math.round((part / total) * 10000) / 100 : 0);

type RawProvince = Omit<RegionalReferendumProvince, 'valid' | 'turnout' | 'yesShare' | 'noShare' | 'yesCensusShare'> & {
  valid?: number;
};

function makeProvince(raw: RawProvince): RegionalReferendumProvince {
  const valid = raw.valid ?? raw.yes + raw.no + raw.blank;
  return {
    ...raw,
    valid,
    turnout: pct(raw.voters, raw.census),
    yesShare: pct(raw.yes, valid),
    noShare: pct(raw.no, valid),
    yesCensusShare: pct(raw.yes, raw.census),
  };
}

function makeReferendum(
  raw: Omit<RegionalReferendum, 'valid' | 'turnout' | 'yesShare' | 'noShare' | 'blankShare' | 'provinces'> & {
    valid?: number;
    provinces: readonly RawProvince[];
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
    provinces: raw.provinces.map(makeProvince),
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
    provinces: [
      { code: '04', name: 'Almería', census: 444_202, voters: 140_985, yes: 119_707, no: 16_108, blank: 4_372, nullVotes: 798 },
      { code: '11', name: 'Cádiz', census: 952_169, voters: 291_127, yes: 251_467, no: 28_901, blank: 8_801, nullVotes: 1_958 },
      { code: '14', name: 'Córdoba', census: 639_725, voters: 257_816, yes: 220_793, no: 26_337, blank: 8_507, nullVotes: 2_179 },
      { code: '18', name: 'Granada', census: 711_533, voters: 256_885, yes: 222_716, no: 24_301, blank: 8_014, nullVotes: 1_854 },
      { code: '21', name: 'Huelva', census: 384_488, voters: 134_458, yes: 120_844, no: 9_163, blank: 3_805, nullVotes: 646 },
      { code: '23', name: 'Jaén', census: 529_033, voters: 230_614, yes: 206_047, no: 17_904, blank: 5_637, nullVotes: 1_026 },
      { code: '29', name: 'Málaga', census: 1_065_869, voters: 341_146, yes: 295_214, no: 33_707, blank: 10_522, nullVotes: 1_703 },
      { code: '41', name: 'Sevilla', census: 1_459_053, voters: 564_802, yes: 484_156, no: 51_534, blank: 18_195, nullVotes: 10_917 },
    ],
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
    provinces: [
      { code: '08', name: 'Barcelona', census: 3_986_210, voters: 1_940_964, yes: 1_422_609, no: 400_571, blank: 100_739, nullVotes: 17_045 },
      { code: '17', name: 'Girona', census: 482_010, voters: 242_555, yes: 178_813, no: 46_203, blank: 14_688, nullVotes: 2_851 },
      { code: '25', name: 'Lleida', census: 310_990, voters: 157_172, yes: 116_468, no: 30_374, blank: 8_962, nullVotes: 1_368 },
      { code: '43', name: 'Tarragona', census: 530_893, voters: 253_476, yes: 182_007, no: 56_594, blank: 12_818, nullVotes: 2_057 },
    ],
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
    provinces: [
      { code: '04', name: 'Almería', census: 285_699, voters: 126_775, yes: 109_426, no: 12_228, blank: 4_141, nullVotes: 980 },
      { code: '11', name: 'Cádiz', census: 689_367, voters: 344_537, yes: 314_679, no: 16_842, blank: 9_957, nullVotes: 3_059 },
      { code: '14', name: 'Córdoba', census: 531_456, voters: 329_055, yes: 294_850, no: 23_101, blank: 9_437, nullVotes: 1_667 },
      { code: '18', name: 'Granada', census: 547_285, voters: 280_213, yes: 243_890, no: 25_809, blank: 8_084, nullVotes: 2_430 },
      { code: '21', name: 'Huelva', census: 299_136, voters: 155_959, yes: 142_072, no: 7_891, blank: 5_086, nullVotes: 910 },
      { code: '23', name: 'Jaén', census: 481_521, voters: 277_287, yes: 239_077, no: 28_760, blank: 7_618, nullVotes: 1_832 },
      { code: '29', name: 'Málaga', census: 684_292, voters: 354_375, yes: 316_210, no: 25_160, blank: 9_880, nullVotes: 3_125 },
      { code: '41', name: 'Sevilla', census: 1_025_080, voters: 562_402, yes: 512_373, no: 30_399, blank: 15_670, nullVotes: 3_960 },
    ],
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
    provinces: [
      { code: '15', name: 'A Coruña', census: 844_268, voters: 270_827, yes: 196_736, no: 56_102, blank: 12_068, nullVotes: 5_921 },
      { code: '27', name: 'Lugo', census: 334_412, voters: 65_716, yes: 46_981, no: 13_588, blank: 3_105, nullVotes: 2_042 },
      { code: '32', name: 'Ourense', census: 355_397, voters: 75_226, yes: 58_265, no: 12_056, blank: 2_945, nullVotes: 1_960 },
      { code: '36', name: 'Pontevedra', census: 638_821, voters: 202_449, yes: 148_574, no: 39_702, blank: 10_263, nullVotes: 3_910 },
    ],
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
    boeRef: 'JEC · BOE núm. 115, de 13 de mayo de 1980',
    note: 'Requería mayoría absoluta del censo en cada provincia; en Almería el SÍ quedó en el 42,31 % del censo y las Cortes desbloquearon la vía del art. 151 mediante ley orgánica.',
    censusMajorityRequired: true,
    provinces: [
      { code: '04', name: 'Almería', census: 279_300, voters: 142_769, yes: 118_186, no: 11_092, blank: 12_307, nullVotes: 1_184 },
      { code: '11', name: 'Cádiz', census: 664_109, voters: 407_493, yes: 367_065, no: 13_412, blank: 24_147, nullVotes: 2_869 },
      { code: '14', name: 'Córdoba', census: 521_027, voters: 362_616, yes: 312_419, no: 20_339, blank: 27_528, nullVotes: 2_355 },
      { code: '18', name: 'Granada', census: 535_926, voters: 335_060, yes: 283_777, no: 20_491, blank: 29_012, nullVotes: 1_780 },
      { code: '21', name: 'Huelva', census: 307_943, voters: 186_748, yes: 165_976, no: 6_808, blank: 12_897, nullVotes: 1_067 },
      { code: '23', name: 'Jaén', census: 468_804, voters: 296_417, yes: 234_746, no: 29_610, blank: 29_876, nullVotes: 2_304 },
      { code: '29', name: 'Málaga', census: 661_825, voters: 392_379, yes: 346_819, no: 20_822, blank: 22_020, nullVotes: 2_718 },
      { code: '41', name: 'Sevilla', census: 991_422, voters: 720_338, yes: 643_299, no: 29_864, blank: 42_423, nullVotes: 4_750 },
    ],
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
    provinces: [
      { code: '08', name: 'Barcelona', census: 3_433_304, voters: 2_061_022, yes: 1_813_657, no: 164_864, blank: 71_471, nullVotes: 9_434 },
      { code: '17', name: 'Girona', census: 337_829, voters: 213_936, yes: 191_223, no: 13_322, blank: 8_480, nullVotes: 911 },
      { code: '25', name: 'Lleida', census: 265_063, voters: 154_360, yes: 139_308, no: 8_658, blank: 5_485, nullVotes: 909 },
      { code: '43', name: 'Tarragona', census: 385_949, voters: 210_633, yes: 182_850, no: 18_113, blank: 8_348, nullVotes: 1_322 },
    ],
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
    provinces: [
      { code: '01', name: 'Álava', census: 174_930, voters: 110_609, yes: 92_535, no: 10_023, blank: 6_363, nullVotes: 1_688 },
      { code: '20', name: 'Gipuzkoa', census: 507_002, voters: 302_847, yes: 278_399, no: 12_290, blank: 9_018, nullVotes: 3_140 },
      { code: '48', name: 'Bizkaia', census: 883_609, voters: 507_980, yes: 460_905, no: 25_216, blank: 16_038, nullVotes: 5_821 },
    ],
  }),
];
