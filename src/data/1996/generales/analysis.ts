import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 3 de marzo de 1996, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'bng': [
    {
      title: 'Primera representación gallega en las Cortes y reforma plurinacional del Estado',
      text:
        'Con el objetivo de entrar por primera vez en el Congreso en 1996, propone reformar la Constitución para reconocer un Estado plurinacional con derecho de autodeterminación, convertir el Senado en cámara paritaria con derecho de veto y suprimir diputaciones y gobiernos civiles.',
      measureNumbers: [40, 41, 42, 43],
    },
    {
      title: 'Sectores productivos gallegos, 12 millas marítimas y responsabilidad por el Mar Egeo',
      text:
        'Abre con nueve medidas económicas centradas en tarifa eléctrica más barata, defensa del sector lácteo y pesquero, transferencia de los puertos gallegos y las 12 millas litorales, y exige al Estado asumir las indemnizaciones por la catástrofe del Mar Egeo.',
      measureNumbers: [2, 5, 7, 8, 22],
    },
    {
      title: 'Tres derogaciones explícitas y fin del servicio militar obligatorio',
      text:
        'Pide derogar la Ley de Participación, Evaluación y Gobierno de Centros Docentes, la Ley de Extranjería y la Ley de Infraestructuras de Defensa, además de eliminar la obligatoriedad del servicio militar y despenalizar la insumisión.',
      measureNumbers: [14, 38, 39, 47],
    },
    {
      title: 'Oposición al Tratado de Maastricht y renegociación de la adhesión a la CEE',
      text:
        'Dedica su bloque final a rechazar la Europa de Maastricht y reclamar la renegociación del Tratado de Adhesión a la CEE, la supresión de las cuotas lácteas de la PAC y la participación directa de Galicia en acuerdos pesqueros y comunitarios.',
      measureNumbers: [48, 49, 50, 51],
    },
  ],
  psoe: [
    {
      title: 'Doce capítulos y 1.258 medidas en defensa del empleo y del Estado de Bienestar',
      text:
        'Objetivos principales (245 medidas), Un país bien comunicado (143) y España somos todos (141) concentran el grueso de un programa de 12 capítulos. En la taxonomía común destacan Infraestructuras y agua (147), Empleo y emprendimiento (130), Pensiones y cohesión social (123) y Productividad e innovación (98).',
      measureNumbers: [1, 10, 671, 1258],
    },
    {
      title: 'Desarrollo del Pacto de Toledo y extensión de prestaciones sociales',
      text:
        'Plantea desarrollar los principios del Pacto de Toledo en la reforma de la Seguridad Social, reforzar los centros de salud y ampliar la formación y el reparto del tiempo de trabajo para impulsar la creación de empleo.',
      measureNumbers: [1, 10, 671],
    },
    {
      title: 'Medio millón de viviendas protegidas, reserva de suelo y exención sucesoria',
      text:
        'Fija como compromiso medio millón de viviendas protegidas junto a reservas obligatorias de suelo urbano y urbanizable, control sobre viviendas vacías y apoyo fiscal al alquiler y primer acceso para jóvenes.',
      measureNumbers: [465, 467, 474, 489],
    },
    {
      title: 'Objetivo del 0,7 % para cooperación e inversiones en red viaria',
      text:
        'Mantiene el objetivo del 0,7 % del PIB en ayuda al desarrollo para el año 2000, actuaciones viarias para 20 millones de habitantes y un papel de las Fuerzas Armadas en emergencias y cooperación civil.',
      measureNumbers: [346, 897, 1258],
    },
  ],
  pp: [
    {
      title: 'Siete bloques y 1.193 medidas bajo «Con la nueva mayoría»',
      text:
        'Una política para crear empleo (353 medidas), La cultura: herencia y proyecto (169) y Fortalecer el Estado de Derecho (149) encabezan el programa con el que el PP llegó al Gobierno en 1996.',
      measureNumbers: [1, 22, 50, 142],
    },
    {
      title: 'Empleo estable, contención del gasto y reforma fiscal',
      text:
        'Combina el fomento de la contratación indefinida, la reforma de la empresa pública, el apoyo a las pymes, la bajada fiscal al ahorro y la inversión y el cumplimiento de Maastricht.',
      measureNumbers: [2, 23, 51, 55],
    },
    {
      title: 'Infraestructuras, cultura, Estado de Derecho y España plural',
      text:
        'Dedica amplio espacio a infraestructuras (115 medidas), identidad y cultura (128), independencia judicial, lucha contra la corrupción y lealtad constitucional en el Estado de las Autonomías.',
      measureNumbers: [143, 210, 255, 267],
    },
  ],
  iu: [
    {
      title: 'Seis bloques y 500 propuestas por el Estado social y el federalismo',
      text:
        'Una distribución justa (219 propuestas), Estado social, federalismo y democracia participativa (117) y Migraciones y minorías étnicas (112) concentran el programa de 1996.',
      measureNumbers: [1, 3, 11, 12],
    },
    {
      title: 'Regeneración democrática, federalización y derechos sociales',
      text:
        'Democracia (66), Educación (62) y Empleo (48) lideran la taxonomía, con propuestas de Estado federal, reforma de la Justicia, banca pública y política energética sostenible.',
      measureNumbers: [2, 4, 45, 70],
    },
  ],
};
