import type { KeyFinding } from '@/lib/election-data';

/**
 * Key findings of the programs of 10N 2019, by program id. They come from the working analysis of
 * `.cache/2019-11/analisis-10n-pp-psoe-podemos.md`; each measure number was checked in the program file.
 */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  pp: [
    {
      title: 'Abre con Cataluña y la Constitución',
      text:
        'Las dos primeras medidas tratan del proceso independentista: promover la «legalidad constitucional» en el ejercicio de la autonomía y enviar un requerimiento al president de la Generalitat. El bloque de la Constitución reúne 15 medidas.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Una «revolución fiscal» a la baja',
      text:
        'El PP propone una rebaja del IRPF para todos los contribuyentes, un Impuesto de Sociedades con un tipo máximo por debajo del 20 % y suprimir los impuestos de Patrimonio y de Sucesiones y Donaciones entre padres e hijos.',
      measureNumbers: [16, 17, 18],
    },
    {
      title: 'Alquiler: incentivos al propietario',
      text:
        'Seguros que cubren el impago del alquiler, más deducción fiscal para los arrendadores y 100.000 viviendas de alquiler asequible sobre suelo público. No propone limitar el precio del alquiler.',
      measureNumbers: [129, 130, 131],
    },
    {
      title: 'Más pena para la ocupación y más prisión permanente',
      text:
        'La usurpación de viviendas pasa de multa a pena de prisión y los desalojos son más rápidos. El programa amplía también los supuestos de la prisión permanente revisable.',
      measureNumbers: [133, 134, 118, 165],
    },
  ],
  psoe: [
    {
      title: 'Feminismo e igualdad, más de la mitad del programa',
      text:
        'El bloque «Feminismo, lucha contra la desigualdad y calidad democrática» reúne 91 de los 158 apartados. Es el bloque de la educación, la sanidad, la vivienda y la violencia de género.',
      measureNumbers: [15, 37, 56],
    },
    {
      title: 'Emergencia climática con ley propia',
      text:
        'El PSOE promete aprobar «con carácter inmediato» la Ley de Cambio Climático y Transición Energética, presupuestos de carbono cada cinco años, un Pacto Verde y la reforma del mercado eléctrico. El bloque tiene 26 apartados.',
      measureNumbers: [101, 102, 103, 108, 112],
    },
    {
      title: 'Empleo: un nuevo Estatuto de los Trabajadores',
      text:
        'El programa empieza por la precariedad: un nuevo Estatuto de los Trabajadores, la subida del Salario Mínimo Interprofesional y un nuevo Pacto de Toledo para las pensiones. De la reforma laboral de 2012 promete derogar «los aspectos más lesivos», no toda la reforma.',
      measureNumbers: [1, 2, 3, 9],
    },
    {
      title: 'Impuestos: que paguen las grandes empresas',
      text:
        'La reforma fiscal quiere acabar con la «escasa tributación» de las grandes corporaciones. El programa no da tipos ni cifras de recaudación.',
      measureNumbers: [53],
    },
  ],
  podemos: [
    {
      title: 'Un impuesto a las grandes fortunas',
      text:
        'Unidas Podemos propone un impuesto para los patrimonios de más de un millón de euros, que recaude un 1 % del PIB. Las «garantías fiscales» reúnen 18 medidas, y la fiscalidad sale en 20 medidas.',
      measureNumbers: [261],
    },
    {
      title: 'Control de precios del alquiler',
      text:
        'Es el único de los tres partidos que propone intervenir el mercado del alquiler con control de precios. Pide también contratos de alquiler estables y prohibir los desalojos sin alternativa habitacional.',
      measureNumbers: [203, 204, 208],
    },
    {
      title: 'Derogar las dos reformas laborales',
      text:
        'Unidas Podemos quiere derogar la reforma laboral de Zapatero de 2010 y la de Rajoy de 2012, y devolver la fuerza a la negociación colectiva. El empleo es la categoría con más medidas (33).',
      measureNumbers: [161, 165, 177],
    },
    {
      title: 'La Corona y las instituciones',
      text:
        'Suprimir los aforamientos y «acabar con la irresponsabilidad del Rey», derogar el voto rogado y cambiar los nombramientos del Tribunal Constitucional. PP y PSOE no tienen medidas sobre la Corona.',
      measureNumbers: [124, 129, 156],
    },
    {
      title: 'Horizonte verde: el primer bloque',
      text:
        'El programa empieza con la transición ecológica: reducir a la mitad la energía de combustibles fósiles en una década, cerrar las centrales de carbón antes de 2025 y recuperar la gestión pública de las hidroeléctricas.',
      measureNumbers: [1, 4, 6],
    },
  ],
};
