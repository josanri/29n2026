import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pacma': [
    {
      title: 'Sacrificio cero, colonias felinas y Concejalía de Defensa Animal',
      text:
        'Propone reformar las ordenanzas de protección animal, implantar el sacrificio cero en refugios y perreras, gestionar éticamente las colonias felinas, crear una concejalía específica y prohibir espectáculos con animales.',
      measureNumbers: [1, 2, 3, 6, 7],
    },
    {
      title: 'Plan municipal de vivienda, suministros básicos y empleo verde',
      text:
        'Plantea un plan municipal de vivienda, garantizar el acceso a agua, luz y gas, impulsar el empleo en energías renovables y cobrar el IBI a la Iglesia y otras confesiones religiosas.',
      measureNumbers: [28, 31, 32, 33],
    },
    {
      title: 'Democracia participativa, lucha anticorrupción y urbanismo verde',
      text:
        'Defiende abrir mecanismos de democracia participativa, medidas contra la corrupción, planes de reducción de la contaminación, fomento del reciclaje, huertos urbanos y transporte limpio.',
      measureNumbers: [43, 44, 47, 48, 51, 52],
    },
  ],
  'iu': [
    {
      title: 'Presupuestos participativos, ley anticorrupción y transparencia',
      text:
        'Propone implantar presupuestos participativos, una ley integral anticorrupción, eliminar la inmunidad en delitos de corrupción, limitar cargos de confianza y crear un registro público de recalificaciones.',
      measureNumbers: [12, 15, 19, 25, 30],
    },
    {
      title: 'Derecho a la vivienda, agua pública y reforma del régimen local',
      text:
        'Defiende reformar la Ley de Bases de Régimen Local para fortalecer la autonomía municipal, garantizar la vivienda como derecho y reforzar el control público del agua y de los residuos.',
      measureNumbers: [29, 52, 115, 116, 123],
    },
    {
      title: 'Generación eléctrica pública y transición energética local',
      text:
        'Impulsa la generación pública de electricidad desde los ayuntamientos con fuentes renovables y el aumento de la inversión en I+D en energías limpias.',
      measureNumbers: [227, 229],
    },
    {
      title: 'Igualdad, derechos LGTBI y lucha contra la discriminación',
      text:
        'Dedica un bloque íntegro de 84 medidas a políticas municipales y autonómicas de igualdad de género, derechos LGTBI, integración de personas migrantes y solidaridad internacional.',
      measureNumbers: [231, 260, 290, 310],
    },
  ],
  'pnv': [
    {
      title: 'Industria vasca 4.0, innovación y apoyo al comercio urbano',
      text:
        'Sitúa la creación de empleo como primera prioridad mediante la industria 4.0, sectores emergentes, innovación, internacionalización empresarial y el impulso al comercio urbano y el empleo inclusivo.',
      measureNumbers: [1, 2, 3, 4, 6, 12],
    },
    {
      title: 'Alquiler social, dependencia, discapacidad y uso del euskera',
      text:
        'Propone priorizar el alquiler social y la rehabilitación de viviendas, garantizar las ayudas a la dependencia y la inclusión de la discapacidad, fomentar la participación juvenil y ampliar el uso social del euskera.',
      measureNumbers: [15, 16, 19, 21, 24],
    },
    {
      title: 'Paredes de cristal, compromiso ético y participación ciudadana',
      text:
        'Establece la ética como principio rector de los cargos locales y forales, con medidas de transparencia, rendición de cuentas y participación ciudadana en municipios y territorios históricos.',
      measureNumbers: [48, 49, 50],
    },
    {
      title: 'Administración electrónica, evaluación y lucha contra el fraude fiscal',
      text:
        'Apuesta por la e-Administración, la evaluación del impacto de cada euro público, la colaboración institucional y público-privada, una fiscalidad equitativa y tolerancia cero contra el fraude fiscal.',
      measureNumbers: [52, 54, 55, 57, 58],
    },
  ],
};
