import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the elections to the European Parliament of 12 June 1994, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'ruiz-mateos': [
    {
      title: 'Salir del Mercado Común para volver a entrar en otras condiciones',
      text:
        'Diez de las 37 propuestas son de Exterior y Unión Europea. El programa pide un referéndum para rechazar el Tratado de Maastricht, la retirada del Mercado Común para «renegociar con fuerza una reincorporación» y seguir en el Parlamento de Estrasburgo, pero «libres de las decisiones de Bruselas» y con la peseta.',
      measureNumbers: [1, 2, 3, 25, 35, 36],
    },
    {
      title: 'Un plan de choque que repite las medidas en 15 líneas',
      text:
        'Las 22 propuestas del bloque «Medidas» tienen 3.677 palabras y los 15 puntos del plan de choque, 245. Al menos nueve de esos puntos repiten una medida anterior: el referéndum de Maastricht, la salida del Mercado Común, el dólar a 180 pesetas, la conversión de la Deuda Pública, los pisos desocupados, la Iglesia, el Decreto Boyer, las cuotas e impuestos y los intereses bancarios.',
      measureNumbers: [23, 27, 29, 31, 32, 33],
    },
    {
      title: 'Aranceles y menos cuotas e impuestos para las empresas',
      text:
        'Defiende un «proteccionismo consciente, proporcionado, moderado y gradual», aranceles para los productos agrícolas e industriales y una campaña «Compre español». Pide bajar las cuotas de la Seguridad Social, el IRPF, el IVA y los impuestos de la gasolina, y los intereses bancarios a «en torno al 6%».',
      measureNumbers: [8, 23, 24, 25, 26],
    },
    {
      title: 'Ocho cifras, ninguna con su coste',
      text:
        'Los compromisos con número son el dólar a 180 pesetas, los intereses en torno al 6 %, triplicar el presupuesto de la Iglesia Católica, tres líneas de alta velocidad, un máximo de dos reelecciones y carreras universitarias de cinco cursos. Ninguna propuesta dice cuánto cuesta ni cómo se paga.',
      measureNumbers: [13, 19, 24, 27, 32, 34],
    },
    {
      title: 'Una derogación, con el único plazo del programa',
      text:
        'La única ley que deroga es el Decreto-Ley Boyer sobre alquileres, que «debe ser inmediatamente retirado»; el plan de choque añade los horarios comerciales. Va con incentivos fiscales para sacar al mercado los pisos desocupados y suelo municipal para construir viviendas.',
      measureNumbers: [8, 10, 29, 33],
    },
    {
      title: 'La Iglesia, el aborto, la droga y la música',
      text:
        'Propone triplicar el presupuesto de la Iglesia Católica (dos veces), ayudar a las familias y a las mujeres solteras «para evitar la monstruosidad de los abortos», la desintoxicación no penal de los jóvenes, «poner coto a las músicas agresivas» y hacer del Derecho Natural la base de la legislación.',
      measureNumbers: [11, 15, 20, 21, 22, 32],
    },
  ],
};
