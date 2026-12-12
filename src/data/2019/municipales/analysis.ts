import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pnv': [
    {
      title: 'Industria 4.0, innovación, emprendimiento y empleo local',
      text:
        'Articula la reactivación local en torno a la industria 4.0, el primer sector, el comercio urbano, la I+G+b, el emprendimiento, la internacionalización y la formación profesional vinculada al empleo.',
      measureNumbers: [1, 2, 4, 5, 6, 8],
    },
    {
      title: 'Eficiencia energética, movilidad sostenible y regeneración urbana',
      text:
        'Propone impulsar el ahorro y la eficiencia energética, la responsabilidad ambiental, el equilibrio territorial, el transporte sostenible, la rehabilitación urbana y los entornos saludables.',
      measureNumbers: [9, 10, 11, 12, 13, 14],
    },
    {
      title: 'Euskera, cultura, igualdad, juventud y policía de proximidad',
      text:
        'Sitúa la promoción del euskera y la cultura junto a la educación inclusiva, el apoyo a familias, jóvenes, mayores y dependencia, la igualdad de género y la policía municipal comunitaria.',
      measureNumbers: [15, 16, 17, 20, 22, 25],
    },
    {
      title: 'Rigor presupuestario, transparencia, e-administración y ética pública',
      text:
        'Defiende gobiernos locales y forales abiertos con rigor presupuestario, rendición de cuentas, administración electrónica, control y evaluación, colaboración público-privada y compromiso ético en EUDEL.',
      measureNumbers: [26, 27, 28, 30, 32, 35],
    },
  ],
  'erc': [
    {
      title: 'Gobierno abierto, rendición de cuentas y pactos de integridad',
      text:
        'Plantea reforzar la transparencia municipal, implantar rendición de cuentas periódica, pactos de integridad en la contratación pública, compras centralizadas y procesos estables de participación ciudadana.',
      measureNumbers: [5, 6, 13, 14, 26],
    },
    {
      title: 'Vivienda juvenil, movilización de pisos vacíos y empadronamiento',
      text:
        'Propone recuperar viviendas vacías para alquiler asequible, ampliar las ayudas de acceso a la vivienda para jóvenes, explorar nuevas formas de tenencia y garantizar la inscripción en el padrón.',
      measureNumbers: [71, 72, 73, 74, 81],
    },
    {
      title: 'Planes de igualdad, pacto contra la violencia machista y movilidad segura',
      text:
        'Defiende aprobar planes municipales de igualdad, impulsar un pacto social contra la violencia machista, integrar la perspectiva de género en las políticas locales y mejorar el transporte nocturno.',
      measureNumbers: [45, 46, 47, 48, 77],
    },
    {
      title: 'Ocupación local, comercio y territorio cohesionado',
      text:
        'Incluye acompañamiento laboral para jóvenes, planes de empleo inclusivos, apoyo al asociacionismo empresarial y un despliegue amplio de medidas en dinamización económica, educación y cohesión territorial.',
      measureNumbers: [66, 100, 101, 355, 678],
    },
  ],
};
