import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 22 de junio de 1986, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  iu: [
    {
      title: 'Dieciséis capítulos temáticos con 343 propuestas',
      text:
        'Economía y trabajo (Bloque III) reúne 77 de las 343 propuestas, seguido de Libertades públicas, seguridad ciudadana y reforma de la Justicia (Bloque XI, 37) y La liberación de las mujeres (Bloque XIV, 35). En la taxonomía común destacan Empleo y emprendimiento (47), Educación (29) y Energía y clima (28).',
      measureNumbers: [20, 42, 211, 284, 305],
    },
    {
      title: 'Salida de la OTAN, cierre de bases estadounidenses y 0,7 % del PIB',
      text:
        'Exige la salida inmediata del Comité Militar de la OTAN, denunciar el convenio militar con EE.UU. para que salgan sus efectivos de Torrejón, Zaragoza, Morón y Rota a más tardar en 1988, reducir los gastos militares, disolver la Legión y destinar el 0,7 % del PIB a ayuda al desarrollo.',
      measureNumbers: [1, 3, 7, 18, 19],
    },
    {
      title: 'Jornada de 35 horas, SMI de 50.000 pesetas y nacionalización bancaria',
      text:
        'Plantea nacionalizar grandes bancos, reducir la jornada laboral a 35 horas semanales con una ley inmediata de 38 horas, subir el salario mínimo interprofesional a 50.000 pesetas, ampliar la cobertura del desempleo al menos al 60 % y equiparar la pensión mínima al SMI.',
      measureNumbers: [20, 42, 58, 59, 64],
    },
    {
      title: 'Moratoria nuclear, 6,5 % del PIB sanitario y 300.000 puestos escolares',
      text:
        'Propone no autorizar nuevas centrales nucleares y paralizar de inmediato las que presenten irregularidades, llevar el gasto sanitario público al 6,5 % del PIB, alcanzar en torno al 1,5 % del PIB en I+D al final de la legislatura y sustituir 300.000 puestos escolares públicos de EGB.',
      measureNumbers: [102, 109, 139, 147, 267],
    },
    {
      title: 'Cuatro derogaciones y reforma de las instituciones y los derechos',
      text:
        'Pide derogar la Ley de Pensionistas, la Ley Antiterrorista, el artículo 9.20 del Régimen Disciplinario del Ejército y el cuadro médico de exclusiones del Servicio Militar. También propone listas abiertas, ampliar el Congreso a 400 diputados, un Senado territorial y suprimir la Audiencia Nacional.',
      measureNumbers: [62, 156, 159, 211, 242, 243],
    },
  ],
  psoe: [
    {
      title: 'Nueve capítulos temáticos y 602 medidas bajo «Por buen camino»',
      text:
        'Una sociedad más justa (Capítulo IV, 158 medidas) y Reforma y renovación de la economía (Capítulo III, 134) concentran casi la mitad del programa, seguidos de Las nuevas tecnologías (75), Crecimiento y concertación (61) y Administración moderna (61).',
      measureNumbers: [1, 150, 295, 301, 480],
    },
    {
      title: 'Consolidación económica tras el ingreso en la CEE e impulso al I+D',
      text:
        'Plantea contener la inflación hacia los niveles comunitarios, reducir el déficit público, fomentar el cooperativismo con el Consejo Superior de Cooperativismo y reforzar las nuevas tecnologías en la industria y la empresa pública.',
      measureNumbers: [1, 12, 62, 150],
    },
    {
      title: 'Educación infantil desde los 4 años, becas universitarias y vivienda',
      text:
        'Propone alcanzar la escolarización infantil de cuatro a cinco años, ampliar las becas universitarias y la formación continuada, rehabilitar viviendas y personalizar las ayudas públicas según renta y composición familiar.',
      measureNumbers: [281, 296, 301, 316],
    },
    {
      title: 'Igualdad de la mujer, seguridad, Alianza Atlántica, Gibraltar y UMD',
      text:
        'Incluye incorporar mujeres policías y crear un banco de datos sobre agresiones, perfilar la presencia de España en la Alianza Atlántica sin incorporación a su estructura militar integrada, negociar sobre Gibraltar y rehabilitar a los militares de la extinta UMD.',
      measureNumbers: [451, 554, 559, 602],
    },
  ],
  pp: [
    {
      title: 'Cinco bloques y 443 medidas con eje en la libertad individual',
      text:
        'Para que la Sociedad funcione mejor (139 medidas) y Para ser más libres (106) encabezan el programa de Coalición Popular, con fuerte peso de Productividad e innovación (66) y Democracia (62).',
      measureNumbers: [1, 3, 6, 14],
    },
    {
      title: 'Independencia judicial, seguridad ciudadana y libertades',
      text:
        'Propone garantías frente a la Administración, libertad de información y enseñanza, independencia del Ministerio Fiscal y una estrategia firme frente al terrorismo.',
      measureNumbers: [2, 5, 13, 15],
    },
    {
      title: 'Reducción del déficit, fiscalidad y Europa tras el ingreso en la CEE',
      text:
        'Aboga por contener el gasto público, rebajar impuestos, privatizar empresas públicas no estratégicas y consolidar la integración de España en la Comunidad Económica Europea y la OTAN.',
      measureNumbers: [7, 9, 17, 22],
    },
  ],
};
