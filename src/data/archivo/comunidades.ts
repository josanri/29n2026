/**
 * Canonical catalog of Spain's 17 autonomous communities and 2 autonomous cities,
 * with the official electoral results / open-data website for each territory.
 * Shared by regional referendums (`/referendums-autonomicos/`) and regional election archives (`/autonomicas/resultados/`).
 */
export interface AutonomousTerritory {
  slug: string;
  name: string;
  isCity?: boolean;
  parliament: string;
  provinces: readonly string[];
  openDataPortal: { name: string; url: string };
}

export const AUTONOMOUS_TERRITORIES: readonly AutonomousTerritory[] = [
  {
    slug: 'andalucia',
    name: 'Andalucía',
    parliament: 'Parlamento de Andalucía',
    provinces: ['04', '11', '14', '18', '21', '23', '29', '41'],
    openDataPortal: { name: 'Resultados Elecciones Andalucía (Junta de Andalucía)', url: 'https://resultadoseleccionesandalucia.es/' },
  },
  {
    slug: 'aragon',
    name: 'Aragón',
    parliament: 'Cortes de Aragón',
    provinces: ['22', '44', '50'],
    openDataPortal: { name: 'Archivo Electoral de Aragón (Gobierno de Aragón)', url: 'https://archivoelectoral.aragon.es/' },
  },
  {
    slug: 'asturias',
    name: 'Principado de Asturias',
    parliament: 'Junta General del Principado de Asturias',
    provinces: ['33'],
    openDataPortal: { name: 'SADEI · Resultados electorales de Asturias', url: 'https://www.sadei.es/' },
  },
  {
    slug: 'baleares',
    name: 'Illes Balears',
    parliament: 'Parlament de les Illes Balears',
    provinces: ['07'],
    openDataPortal: { name: 'Govern de les Illes Balears · Processos electorals', url: 'https://www.caib.es/' },
  },
  {
    slug: 'canarias',
    name: 'Canarias',
    parliament: 'Parlamento de Canarias',
    provinces: ['35', '38'],
    openDataPortal: { name: 'Sistema de Información Electoral de Canarias', url: 'https://www.gobiernodecanarias.org/administracionespublicas/elecciones/' },
  },
  {
    slug: 'cantabria',
    name: 'Cantabria',
    parliament: 'Parlamento de Cantabria',
    provinces: ['39'],
    openDataPortal: { name: 'Parlamento de Cantabria · Resultados electorales', url: 'https://parlamento-cantabria.es/' },
  },
  {
    slug: 'castilla-la-mancha',
    name: 'Castilla-La Mancha',
    parliament: 'Cortes de Castilla-La Mancha',
    provinces: ['02', '13', '16', '19', '45'],
    openDataPortal: { name: 'Junta de Comunidades de Castilla-La Mancha · Elecciones', url: 'https://www.castillalamancha.es/' },
  },
  {
    slug: 'castilla-y-leon',
    name: 'Castilla y León',
    parliament: 'Cortes de Castilla y León',
    provinces: ['05', '09', '24', '34', '37', '40', '42', '47', '49'],
    openDataPortal: { name: 'Junta de Castilla y León · Procesos electorales', url: 'https://elecciones.jcyl.es/' },
  },
  {
    slug: 'cataluna',
    name: 'Cataluña',
    parliament: 'Parlament de Catalunya',
    provinces: ['08', '17', '25', '43'],
    openDataPortal: { name: 'Generalitat de Catalunya · Resultats electorals', url: 'https://resultats.eleccionsparlament.cat/' },
  },
  {
    slug: 'comunitat-valenciana',
    name: 'Comunitat Valenciana',
    parliament: 'Corts Valencianes',
    provinces: ['03', '12', '46'],
    openDataPortal: { name: 'ARGOS · Archivo Histórico Electoral (Generalitat Valenciana)', url: 'https://www.argos.gva.es/' },
  },
  {
    slug: 'extremadura',
    name: 'Extremadura',
    parliament: 'Asamblea de Extremadura',
    provinces: ['06', '10'],
    openDataPortal: { name: 'Asamblea de Extremadura · Resultados electorales', url: 'https://www.asambleaex.es/' },
  },
  {
    slug: 'galicia',
    name: 'Galicia',
    parliament: 'Parlamento de Galicia',
    provinces: ['15', '27', '32', '36'],
    openDataPortal: { name: 'IGE · Eleccións ao Parlamento de Galicia', url: 'https://www.ige.gal/' },
  },
  {
    slug: 'madrid',
    name: 'Comunidad de Madrid',
    parliament: 'Asamblea de Madrid',
    provinces: ['28'],
    openDataPortal: { name: 'Comunidad de Madrid · Elecciones a la Asamblea', url: 'https://www.comunidad.madrid/servicios/elecciones' },
  },
  {
    slug: 'murcia',
    name: 'Región de Murcia',
    parliament: 'Asamblea Regional de Murcia',
    provinces: ['30'],
    openDataPortal: { name: 'Asamblea Regional de Murcia · Datos electorales', url: 'https://www.asambleamurcia.es/' },
  },
  {
    slug: 'navarra',
    name: 'Comunidad Foral de Navarra',
    parliament: 'Parlamento de Navarra',
    provinces: ['31'],
    openDataPortal: { name: 'Gobierno de Navarra · Resultados electorales', url: 'https://www.navarra.es/es/elecciones' },
  },
  {
    slug: 'pais-vasco',
    name: 'País Vasco',
    parliament: 'Parlamento Vasco',
    provinces: ['01', '20', '48'],
    openDataPortal: { name: 'Archivo de Resultados Electorales de Euskadi', url: 'https://www.euskadi.eus/ab12aSistemaWar/ab12aInicio.jsp' },
  },
  {
    slug: 'la-rioja',
    name: 'La Rioja',
    parliament: 'Parlamento de La Rioja',
    provinces: ['26'],
    openDataPortal: { name: 'Gobierno de La Rioja · Elecciones autonómicas', url: 'https://www.larioja.org/' },
  },
  {
    slug: 'ceuta',
    name: 'Ceuta',
    isCity: true,
    parliament: 'Asamblea de Ceuta',
    provinces: ['51'],
    openDataPortal: { name: 'Ministerio del Interior · Infoelectoral (Asamblea de Ceuta)', url: 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/resultados-electorales/' },
  },
  {
    slug: 'melilla',
    name: 'Melilla',
    isCity: true,
    parliament: 'Asamblea de Melilla',
    provinces: ['52'],
    openDataPortal: { name: 'Ministerio del Interior · Infoelectoral (Asamblea de Melilla)', url: 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/resultados-electorales/' },
  },
];

export const TERRITORY_BY_SLUG = new Map(AUTONOMOUS_TERRITORIES.map((t) => [t.slug, t]));
