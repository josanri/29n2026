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
  'compromis-vilamarxant': [
    {
      title: 'Medio ambiente, Parc Natural del Túria y cultura encabezan el reparto temático',
      text:
        'Energía y clima (10 propuestas) y lengua, cultura, deporte e identidad (10) suman 20 de las 69 propuestas (29 %). Destacan la conservación del Parc Natural del Túria, las renovables en edificios públicos y privados, una planta de biomasa, la Oficina d’Ús i Promoció del Valencià y la recuperación de la toponimia local.',
      measureNumbers: [9, 40, 42, 67, 69],
    },
    {
      title: 'Auditoría externa, presupuestos participativos y plenos en vídeo',
      text:
        'Abre el programa con una auditoría externa de las cuentas municipales y acciones legales ante una posible deuda ilegítima. En participación (9 propuestas) plantea racionalizar cargos liberados, implantar presupuestos participativos, fijar los plenos por la tarde-noche y retransmitirlos por radio y vídeo en la web.',
      measureNumbers: [1, 26, 27, 28, 31],
    },
    {
      title: 'Metro hasta Vilamarxant, conexión con Riba-roja y circunvalación',
      text:
        'El bloque de movilidad (7 propuestas) exige que la línea de metro llegue a Vilamarxant y se prolongue hasta Llíria, prioriza un autobús coordinado con la estación de metro de Riba-roja con billete integrado, reclama vías de circunvalación y propone una red de carriles bici y caminos rurales.',
      measureNumbers: [49, 50, 53, 54, 55],
    },
    {
      title: 'Sanidad comarcal, comedores escolares todo el año y vivienda juvenil',
      text:
        'El bloque social (13 propuestas) exige mejoras en el Centre de Salut y el hospital comarcal de Llíria como referencia, propone comedores escolares con tres comidas al día durante todo el año, un plan contra la discriminación LGTB y machista, y un censo de viviendas vacías para alquiler social y jóvenes.',
      measureNumbers: [13, 14, 18, 21, 23],
    },
    {
      title: 'Empleo local, agricultura ecológica y reactivación de la ADL',
      text:
        'El bloque de Economia local (12 propuestas) combina apoyo al pequeño comercio, escuelas-taller con el SERVEF, una bolsa de trabajo municipal transparente, la reactivación de la Agència de Desenvolupament Local para el cooperativismo y medidas de impulso agrícola.',
      measureNumbers: [2, 6, 10, 11, 12],
    },
  ],
  'guanyem-palma': [
    {
      title: 'Presupuestos participativos vinculantes y consultas ciudadanas',
      text:
        'Propone un nuevo Reglamento de Participación con consultas vinculantes y referéndums, también por iniciativa ciudadana, y un protocolo de presupuestos participativos cuya votación obligue al Ayuntamiento y alcance el seguimiento de su ejecución. Quiere derogar la Ordenanza Cívica.',
      measureNumbers: [1, 5, 7],
    },
    {
      title: 'Ayuntamiento honesto: auditorías civiles, revocatorios y límite de sueldos',
      text:
        'Plantea auditorías civiles anuales, revocatorios de los cargos que incumplan el código ético o su programa, un día de audiencia pública, incompatibilidades para los cargos con dedicación exclusiva y la devolución a la gestión pública de los servicios esenciales.',
      measureNumbers: [12, 13, 17, 18, 21, 22],
    },
    {
      title: 'Frenar los desahucios y crear suelo público para vivienda protegida',
      text:
        'Propone un gabinete jurídico para las personas en riesgo de desahucio, alquileres sociales en lugar de desahucios, más intervenciones de prevención y un Patrimonio Municipal de Suelo para construir vivienda de protección oficial.',
      measureNumbers: [93, 94, 99, 166],
    },
    {
      title: 'Transporte público: tarifa plana de bus, carriles bus y tranvía',
      text:
        'Plantea más carriles bus, una tarifa plana por la que los viajes sean gratuitos a partir de una cantidad mensual, culminar el proyecto de tranvía, un tren-tram circular del aeropuerto al puerto y potenciar la bicicleta pública.',
      measureNumbers: [146, 147, 150, 153, 158],
    },
    {
      title: 'Protección animal: sin animales en espectáculos ni corridas en espacios municipales',
      text:
        'Propone prohibir el uso de animales en espectáculos y atracciones, impedir las corridas de toros en espacios municipales, sustituir los carruajes de caballos por taxis históricos eléctricos y crear el Consejo Municipal de Protección Animal.',
      measureNumbers: [291, 292, 293, 294, 296],
    },
  ],
  'erc-vilanova': [
    {
      title: 'Infraestructuras, espacio público y movilidad concentran el 40 % de las propuestas',
      text:
        'Diez de las 25 propuestas corresponden a infraestructuras y urbanismo: impulsar el Port del Penedès, abordar los peajes, llevar fibra óptica a los polígonos industriales, peatonalizar el centro, limitar la ocupación de la vía pública y dignificar la fachada marítima.',
      measureNumbers: [9, 10, 11, 21, 22, 24],
    },
    {
      title: 'Servicios sociales, salud mental y asesoría jurídica gratuita contra los desahucios',
      text:
        'El eje «Ciutat Cohesionada» (8 propuestas) plantea aumentar el presupuesto de servicios sociales, reforzar las viviendas solidarias con un servicio jurídico gratuito ante desahucios y mejorar la atención a la salud mental mediante la Taula de Salut Mental del Garraf.',
      measureNumbers: [1, 2, 3, 4, 6],
    },
    {
      title: 'Industria tecnológica y náutica, comercio de Km 0 y capitalidad del Garraf y del Penedès',
      text:
        'El eje «Ciutat Emprenedora» (8 propuestas) apuesta por reforzar la ingeniería robótica y los complementos láser, impulsar la industria náutica y sociosanitaria, revitalizar los mercados locales con producto de Km 0, crear un nuevo eje comercial y ejercer la capitalidad del Garraf y del Penedès.',
      measureNumbers: [12, 13, 14, 15, 16],
    },
    {
      title: 'Anella verda natural y estudio de ahorro energético en los equipamientos',
      text:
        'El eje «Ciutat sostenible» (9 propuestas) propone una anella verda que conecte la Platja Llarga, Sant Gervasi y l’Ortoll, un planeamiento urbanístico equilibrado y un estudio de modelos de ahorro energético y consumo responsable en los equipamientos públicos.',
      measureNumbers: [17, 19, 23, 25],
    },
  ],
  'pcpe-catalunya': [
    {
      title: 'Plan de Emergencia para las familias trabajadoras',
      text:
        'Pide un Plan de Emergencia inmediato con planes de ocupación específicos, rebajas fiscales sobre bienes de primera necesidad y vivienda, y planes de choque contra el desabastecimiento y la pobreza.',
      measureNumbers: [1],
    },
    {
      title: 'Parar y revertir las privatizaciones, con control obrero y popular',
      text:
        'Plantea paralizar las privatizaciones en marcha, revertir las ya hechas y que los servicios públicos sean exclusivamente públicos, universales y gratuitos, con mecanismos de control y decisión obrera y popular.',
      measureNumbers: [2],
    },
    {
      title: 'Cancelar unilateralmente la deuda y subir los ingresos públicos',
      text:
        'Propone cancelar la deuda de forma unilateral y aumentar los ingresos públicos, frente a las exigencias de estabilidad presupuestaria de la Unión Europea.',
      measureNumbers: [3],
    },
    {
      title: 'Romper con la UE, la OTAN y el TTIP',
      text:
        'Defiende desvincularse de las estructuras que considera imperialistas, rechaza el tratado transatlántico (TTIP) y rompe con la Unión Europea y la OTAN en favor de una economía centralizada y planificada.',
      measureNumbers: [5],
    },
  ],
  'cup-sant-celoni': [
    {
      title: 'Límite de dos legislaturas y sueldo máximo de 1.613,25 euros',
      text:
        'Sus electos asumirán el acta de regidor un máximo de dos legislaturas consecutivas, sin sueldo salvo que dediquen su jornada al gobierno o a la CUP–PC, con un máximo de 1.613,25 euros (2,5 veces el SMI) al 100 % de dedicación, sin duplicar cargos y sin pedir créditos a grupos financieros.',
      measureNumbers: [1, 2, 3, 5],
    },
    {
      title: 'Audiencias públicas, presupuestos participativos y referéndums',
      text:
        'Propone presentar los presupuestos en audiencias públicas en Sant Celoni y en la Batllòria, un proceso participativo para decidir parte de las inversiones y referéndums sobre los asuntos de interés general.',
      measureNumbers: [8, 9, 10],
    },
    {
      title: 'Ordenanza contra los desahucios y un parque público de alquiler',
      text:
        'Quiere una ordenanza aprobada por el Pleno que evite los desahucios por motivos económicos, un parque público de vivienda de alquiler con el millón de euros del Ayuntamiento (sin comprar pisos a los bancos) y movilizar los pisos vacíos.',
      measureNumbers: [24, 25, 28],
    },
    {
      title: 'Municipalización de los servicios básicos y gestión comunitaria',
      text:
        'Defiende garantizar el acceso a los servicios públicos, municipalizar los servicios básicos y apoyar la gestión comunitaria, además de mancomunar servicios y cooperar con otros municipios del Baix Montseny.',
      measureNumbers: [15, 16, 17, 20, 21],
    },
    {
      title: 'Alcaldía independentista: pagar los tributos a la hacienda catalana',
      text:
        'En el eje nacional propone pagar de inmediato los tributos municipales a la hacienda catalana, promover que los vecinos faciliten sus datos fiscales a la agencia tributaria catalana e integrar al alcalde y los regidores en la Asamblea de cargos electos de la ANC.',
      measureNumbers: [90, 91, 92],
    },
  ],
  'cup-bellpuig': [
    {
      title: 'Código ético: una legislatura, sin sueldo y sin regalos',
      text:
        'Sus electos se limitan a un máximo de una legislatura, no cobrarán por su tarea municipal salvo una remuneración puntual si la carga de trabajo lo exige, no aceptarán regalos ni tratos de favor y dejarán el cargo si son imputados por corrupción.',
      measureNumbers: [2, 3, 5, 16, 18],
    },
    {
      title: 'Plan de pobreza cero y freno a los desahucios',
      text:
        'Propone un Plan de pobreza 0 que cubra las necesidades básicas, que el Ayuntamiento actúe para parar los desahucios con los servicios sociales y la mediación, y trabajar por las daciones en pago con alquiler social.',
      measureNumbers: [48, 49, 67],
    },
    {
      title: 'Cultura y fiestas con presupuesto estable y gestión de las entidades',
      text:
        'Plantea dotar de presupuesto y planificación estable a la cultura y las fiestas, dar apoyo organizativo y financiero a las entidades, abrir el Casal d’entitats Carme Serra y dar plena decisión a la Comisión de Fiestas.',
      measureNumbers: [40, 41, 42, 44],
    },
    {
      title: 'Energía renovable y biomasa con los pueblos vecinos',
      text:
        'Propone una fiscalidad que promueva las energías renovables (solar y minieólica) y estudiar con ayuntamientos cercanos una planta de biomasa.',
      measureNumbers: [91, 92],
    },
    {
      title: 'Suelo agrario y agroecología',
      text:
        'Plantea ordenanzas del suelo agrario para aprovechar tierras infrautilizadas, planes formativos en prácticas agroecológicas, financiación y desgravaciones para la producción de proximidad y compra pública alimentaria agroecológica.',
      measureNumbers: [112, 114, 117, 125],
    },
  ],
  'cs-barcelona': [
    {
      title: 'Regeneración democrática: límite de dos legislaturas, incompatibilidades y rendición de cuentas',
      text:
        'El bloque de gobernanza (3 propuestas) propone listas abiertas, limitar el mandato de los alcaldes a dos legislaturas, cinco años de incompatibilidad para altos cargos con empresas contratistas, separación inmediata de imputados por corrupción y un portal de transparencia que abarque las empresas municipales.',
      measureNumbers: [1, 2, 3],
    },
    {
      title: 'Alquiler social limitado al 30 % de los ingresos y atención a los colectivos vulnerables',
      text:
        'El bloque social es el más extenso (15 apartados, 19 % del programa). Garantiza a las familias afectadas un alquiler social que no supere el 30 % de sus ingresos, exige el 2 % de cuota de discapacidad en concursos públicos y dedica apartados específicos a pobreza energética, dependencia, infancia y tercera edad.',
      measureNumbers: [5, 6, 9, 10, 11, 13],
    },
    {
      title: 'Emprendedores, rebaja del 10 % en el recargo del IBI y 80 % de la tasa turística',
      text:
        'Combina bonificaciones fiscales durante los dos primeros años y ayudas a las cuotas de autónomos durante 18 meses con la rebaja del 10 % en el recargo municipal «TM» del IBI y la congelación de valores catastrales. Reclama para Barcelona la gestión del 80 % de la tasa turística para los barrios afectados.',
      measureNumbers: [21, 22, 24, 27, 71],
    },
    {
      title: 'Movilidad e infraestructuras: Línea 9 en la legislatura y cobertura de vías en La Sagrera',
      text:
        'Infraestructuras y urbanismo suman 14 propuestas (18 % del total). Incluye poner en servicio con urgencia la Línea 9 al aeropuerto y la Zona Franca, financiar su tramo central durante la legislatura, abaratar las tarifas del transporte público y completar la cobertura de vías en Sant Andreu y Sant Martí.',
      measureNumbers: [28, 53, 54, 57, 63],
    },
    {
      title: 'Seguridad con 4,5 agentes por 1.000 habitantes y lealtad constitucional',
      text:
        'En seguridad (9 propuestas) propone elevar la ratio conjunta de Guàrdia Urbana, Mossos y Policía Nacional hasta 4,5 agentes por cada 1.000 habitantes, crear la figura del policía escolar y reforzar el control de pisos ocupados. Cierra con un bloque propio sobre lealtad constitucional, cumplimiento de sentencias y respeto a las lenguas y símbolos oficiales.',
      measureNumbers: [34, 35, 38, 74, 76, 77],
    },
  ],
};
