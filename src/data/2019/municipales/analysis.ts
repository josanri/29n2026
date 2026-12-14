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
  'compromis-novelda': [
    {
      title: 'Cultura, patrimonio y fiestas son el primer apartado y el más largo junto al de bienestar social',
      text:
        'El apartado de cultura, patrimonio, fiestas y turismo reúne 39 de las 253 propuestas (15 %), las mismas que el de solidaridad y bienestar social. Incluye una política activa para el valenciano, un Centro de Cultura Popular en las antiguas instalaciones de l’Illa y la finalización del Órgano de Piedra.',
      measureNumbers: [2, 3, 8, 17, 19, 29],
    },
    {
      title: 'Un Departamento y una Concejalía de Igualdad con planes bianuales',
      text:
        'Propone un Departamento de Igualdad que dependa de Alcaldía, una Concejalía de Igualdades, un Plan de Igualdad aprobado cada dos años y el regreso del Observatorio Municipal contra la Violencia Machista.',
      measureNumbers: [204, 206, 208, 213, 216],
    },
    {
      title: 'Impuestos congelados y bonificaciones para atraer empresas',
      text:
        'Plantea congelar los impuestos directos e indirectos y subir solo el IPC. Combina bonificaciones (Impuesto de Obras en los polígonos, licencias de actividad, comercios nuevos) con un IBI más alto para el suelo industrial en desuso.',
      measureNumbers: [42, 44, 52, 102, 103],
    },
    {
      title: 'Vivienda: registro de pisos vacíos, alquiler social y vivienda protegida',
      text:
        'Propone una Agencia Municipal de Alquiler Social, un Registro Municipal de Viviendas Desocupadas, vivienda social en el Plan General y más impuestos a los pisos vacíos de los bancos que hayan participado en desahucios.',
      measureNumbers: [105, 219, 247, 248, 249],
    },
    {
      title: 'Ahorro energético: LED, solar en los colegios y bicicleta',
      text:
        'Sustituir las luminarias de sodio por LED, adaptar edificios municipales a la energía solar con un Proyecto 50/50 en los colegios (la mitad del ahorro vuelve a eficiencia y la otra mitad al AMPA) y ampliar bicicletas eléctricas y carril bici.',
      measureNumbers: [134, 136, 175, 176],
    },
  ],
  'compromis-betera': [
    {
      title: 'Transporte urbano propio y mejor conexión con Valencia',
      text:
        'Propone una red de transporte urbano que una las urbanizaciones y los barrios (un nuevo bus urbano EMT y un bus municipal), más frecuencia y precio más bajo en el Metro con doble vía y trenes cada 15 minutos, y una mejor frecuencia de la nueva línea 8 de autobús.',
      measureNumbers: [57, 58, 59, 60],
    },
    {
      title: 'Participación ciudadana y presupuestos participativos',
      text:
        'Quiere dotar de contenido a la Concejalía de Participación, reforzar el Consejo de participación ciudadana para que el pueblo priorice las inversiones, crear nuevos consejos sectoriales y abrir consultas digitales con presupuestos participativos.',
      measureNumbers: [1, 2, 3, 12],
    },
    {
      title: 'Escuela Oficial de Idiomas y seguimiento del plan Edificant',
      text:
        'Plantea poner en marcha la Escuela Oficial de Idiomas para 1.800 alumnos, reforzar la Escuela de Adultos, vigilar las obras del plan Edificant (nuevo colegio y nuevo instituto en Torre en Conill) y ayudar con el transporte de los estudiantes según su renta.',
      measureNumbers: [5, 6, 7],
    },
    {
      title: 'Impuestos más justos y rebaja del IBI condicionada',
      text:
        'Propone adecuar los tramos de todas las ordenanzas a una tributación proporcional, crear una guía de tributos y rebajar el IBI urbano solo si el Ministerio de Hacienda retira o flexibiliza la regla de gasto para los ayuntamientos con superávit.',
      measureNumbers: [49, 50, 51, 52],
    },
    {
      title: 'Urbanizaciones: plan de inversiones en la zona sur y servicios',
      text:
        'Prevé un Plan de inversiones en la zona sur desde 2020 y durante al menos los tres últimos años de la legislatura, mejores accesos por carreteras municipales y servicios para las urbanizaciones no consolidadas con contribuciones especiales, de las que el Ayuntamiento asumiría el 10 %.',
      measureNumbers: [71, 72, 73, 74],
    },
  ],
  'compromis-benifaio': [
    {
      title: 'Cultura, fiestas y deporte concentran casi una quinta parte del programa',
      text:
        'Doce de las 63 propuestas (19 %) corresponden a cultura, fiestas, lengua, memoria histórica y deporte. Incluye un Pla Estratègic Cultural, la declaración de Bé d’Interès Cultural Immaterial para la Processó del Foc, la Cordà en la Plaça Major sin jaula, un voluntariado lingüístico por el valenciano y el impulso al deporte femenino.',
      measureNumbers: [26, 39, 40, 41, 44, 47],
    },
    {
      title: 'Cohesión social: mayores, juventud y voluntariado local',
      text:
        'Los apartados de Benestar social, Joventut y Tercera edat reúnen 15 propuestas (24 % del total). Plantea viviendas tuteladas y planes contra la soledad no deseada para mayores, alquiler social juvenil, rehabilitación de la Llar del Jubilat, más ayuda a domicilio y un voluntariado social de acompañamiento.',
      measureNumbers: [27, 29, 52, 55, 56, 58],
    },
    {
      title: 'Urbanismo de proximidad, carriles bici y mejora de accesos',
      text:
        'Urbanisme (7 propuestas) y Urbanitzacions (3) suman 10 propuestas centradas en actuaciones locales: estudio de aparcamiento, planes graduales de carril bici y carriles de peatones en las partidas, mejora del acceso desde la carretera de Algemesí y al Pla de les Clotxes y Sant Pere, y la finalización de la Ronda del Cementeri.',
      measureNumbers: [1, 4, 5, 6, 7, 61],
    },
    {
      title: 'Educación: rehabilitación del IES Enric Soler i Godes, FP nocturna y etapa 0-3 años',
      text:
        'El bloque de Educació (7 propuestas, empatado con Urbanisme como el más largo) propone rehabilitar el IES Enric Soler i Godes, aumentar las ayudas para material escolar, pedir a la Conselleria una línea de Formación Profesional nocturna y trabajar con la Generalitat para la escolarización total de 0 a 3 años.',
      measureNumbers: [32, 33, 34, 37, 38],
    },
    {
      title: 'Agricultura ecológica, banco de tierras y nuevo modelo de Mercat Municipal',
      text:
        'En Agricultura (6 propuestas) y Desenvolupament local i comerç (4) apuesta por un vivero de empresas agrarias para jóvenes, subvenciones a cultivos y semillas autóctonas, un censo municipal de parcelas abandonadas, el banco de tierras y un Mercat Municipal orientado al producto ecológico y de proximidad.',
      measureNumbers: [13, 20, 21, 23, 24],
    },
  ],
  'prune-algeciras': [
    {
      title: 'El empleo es el primer punto, con la bolsa pública rotativa',
      text:
        'Abre con el empleo y la formación para parados de larga duración y familias en riesgo de exclusión. Propone una bolsa de empleo público rotativa con preferencia para las familias que más lo necesiten y apoyo a quien quiera abrir un negocio.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Un cementerio islámico para los vecinos musulmanes',
      text:
        'Se compromete a crear un cementerio islámico, una petición que según el programa se hace desde hace años, para los vecinos de esa confesión y para los musulmanes cuyos cuerpos no reclame la familia.',
      measureNumbers: [11],
    },
    {
      title: 'Viviendas sociales para emergencias y desahucios',
      text:
        'Propone crear y rehabilitar viviendas sociales para familias en riesgo extremo o desahuciadas, y construir más centros de acogida temporal para descongestionar los que existen.',
      measureNumbers: [10],
    },
    {
      title: 'Espacios para jóvenes, con denuncia anónima del acoso',
      text:
        'Plantea espacios socio juveniles, al aire libre o en salas, donde se pueda denunciar de forma anónima el acoso escolar y la violencia en el hogar, con terapias de grupo para quien quiera desintoxicarse.',
      measureNumbers: [6, 3],
    },
    {
      title: 'Derechos LGTB y una red contra el acoso en los colegios',
      text:
        'Ofrece asesoramiento para denunciar la homofobia, espacios de encuentro y una red de padres, profesores y servicios psicológicos y sociales contra el acoso a jóvenes LGTB.',
      measureNumbers: [12],
    },
  ],
  'unidas-pinto': [
    {
      title: 'Volver a hacer pública la limpieza',
      text:
        'Promete remunicipalizar los servicios de limpieza, que el PP concedió a una empresa privada y que, según el resumen, funcionan peor desde entonces.',
      measureNumbers: [1],
    },
    {
      title: 'Contra el vertedero y sin dinero para actos que maltraten animales',
      text:
        'Se opone a que la Comunidad de Madrid construya un nuevo vertedero en Pinto y no subvencionará corridas de toros, encierros ni otros actos que maltraten a los animales.',
      measureNumbers: [2, 3],
    },
    {
      title: 'Un polideportivo con piscina climatizada y más centro de mayores',
      text:
        'Plantea un nuevo polideportivo con piscina climatizada porque la actual no basta para el crecimiento de la población, y ampliar el Centro de Mayores Santa Rosa de Lima.',
      measureNumbers: [4, 5],
    },
    {
      title: 'Un nuevo PGOU con aportaciones de los vecinos',
      text:
        'Propone un nuevo Plan General de Ordenación Urbana hecho con las aportaciones de los ciudadanos, para que la población crezca a la vez que los servicios, y más dinero para el transporte público de los barrios nuevos y los polígonos.',
      measureNumbers: [7, 9],
    },
    {
      title: 'El «Concejal 26»: un vecino con voz en el pleno',
      text:
        'Entre sus proyectos nuevos crea la figura del «Concejal 26», un vecino o vecina que podrá exponer en el pleno sus demandas y las de otros vecinos, junto a un plan contra las adicciones, una Casa de la Juventud y una escuela feminista.',
      measureNumbers: [11],
    },
  ],
};
