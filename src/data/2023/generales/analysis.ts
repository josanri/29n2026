import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 23 de julio de 2023, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'por-avila': [
    {
      title: 'Todo gira en torno a Ávila',
      text:
        'Casi todas las 59 medidas hablan de la provincia de Ávila y de sus pueblos: inversiones, despoblación, comunicaciones y servicios. El programa dice que apoyará a quien se comprometa con inversiones para Ávila.',
      measureNumbers: [1, 2, 3, 38],
    },
    {
      title: 'Peajes, tren y autovías',
      text:
        'Pide que las autopistas AP-51, AP-6 y AP-61 acaben su concesión en 2024 y no en 2029, bonificaciones de hasta el 80 % para los vecinos, la entrada en la red de Cercanías de Madrid, el Corredor Atlántico y acabar la A-40.',
      measureNumbers: [8, 9, 10, 11, 12],
    },
    {
      title: 'Rebaja del IRPF y sedes de organismos públicos en las zonas despobladas',
      text:
        'Plantea rebajar el IRPF en los municipios de menos de 10.000 habitantes, instalar sedes de organismos públicos en las provincias periféricas y dar ayudas técnicas a los pueblos para acceder a los Fondos Next Generation.',
      measureNumbers: [5, 6, 7],
    },
    {
      title: 'Sanidad sin fronteras entre comunidades',
      text:
        'Defiende que los derechos sanitarios no cambien al pasar de comunidad y que los vecinos de zonas periféricas, como el Valle del Tiétar, puedan usar los sistemas de salud de las comunidades vecinas.',
      measureNumbers: [15, 17],
    },
    {
      title: 'Unidad territorial, castellano y igualdad entre territorios',
      text:
        'Defiende la unidad territorial de España, que no haya «ciudadanos de primera y de segunda» según el lugar de residencia y el castellano como lengua vehicular en los centros educativos.',
      measureNumbers: [38, 52, 53, 55],
    },
  ],
  fo: [
    {
      title: 'Fuera de la UE y de la OTAN, y nacionalización de los sectores estratégicos',
      text:
        'Propone la salida de la Unión Europea y la salida inmediata de la OTAN, expulsar las bases militares extranjeras, empezando por Gibraltar, y nacionalizar los sectores estratégicos de la economía.',
      measureNumbers: [11, 12, 13, 18],
    },
    {
      title: 'Inmigración, el capítulo más largo',
      text:
        'Inmigración tiene 15 de las 128 medidas, más que ningún otro capítulo: control absoluto de las fronteras, expulsión inmediata de los irregulares, cese de nacionalidades, retirada de la nacionalidad a quien cometa un delito grave y el ius sanguinis.',
      measureNumbers: [101, 103, 106, 107, 114],
    },
    {
      title: 'Energía nuclear y fin de la «transición ecológica»',
      text:
        'Quiere poner fin a la transición ecológica, frenar el cierre de centrales, ampliar el parque nuclear y explotar el uranio nacional. Las renovables quedan como complemento de la nuclear.',
      measureNumbers: [20, 23, 24, 25],
    },
    {
      title: 'Siete derogaciones, de las reformas laborales a la Ley Trans',
      text:
        'Deroga las reformas laborales, el Real Decreto de 1977 sobre relaciones de trabajo, la Ley Trans, las leyes de discriminación positiva, las que permiten la contratación colectiva en sectores precarizados, las que dañan el campo y toda normativa que ataque las libertades.',
      measureNumbers: [3, 7, 8, 57, 58, 68, 79],
    },
    {
      title: 'Bajar el IRPF a los trabajadores y subirlo a las rentas altas',
      text:
        'Reduce el impuesto sobre la renta a las rentas bajas y lo sube a las altas con más tramos, baja el IVA de los productos de primera necesidad y sube los impuestos de sociedades y patrimonio a las grandes empresas.',
      measureNumbers: [26, 28, 30, 31],
    },
    {
      title: 'Un Estado centralizado',
      text:
        'Pide las mismas competencias y el mismo régimen fiscal para todas las comunidades, centralizar sanidad, educación y emergencias, fusionar ayuntamientos y suprimir las policías autonómicas.',
      measureNumbers: [116, 117, 119, 128],
    },
  ],
  pcte: [
    {
      title: 'Control obrero y propiedad estatal de la industria y la energía',
      text:
        'Aspira al control obrero de la industria y de los sectores estratégicos y a la socialización de los medios de producción. Pone las empresas de energía bajo propiedad estatal y control obrero y rechaza cualquier deslocalización.',
      measureNumbers: [3, 4, 17, 18],
    },
    {
      title: 'Salida unilateral de la UE, el euro y la OTAN',
      text:
        'Exige la salida unilateral de la UE y del euro, unida a la implantación del poder obrero, y la de la OTAN, junto con el cierre inmediato de las bases militares extranjeras y la ruptura del concordato con el Vaticano.',
      measureNumbers: [37, 38, 39, 52],
    },
    {
      title: '35 horas, cinco semanas de vacaciones y jubilación a los 60',
      text:
        'Plantea una jornada de 35 horas semanales como máximo, al menos cinco semanas de vacaciones pagadas y una jubilación a los 60 años (a los 55 en los trabajos muy duros), además de prohibir las ETT.',
      measureNumbers: [1, 2, 15, 16],
    },
    {
      title: 'Vivienda: sin desahucios y con expropiación sin indemnización',
      text:
        'Pide prohibir todos los desahucios de familias trabajadoras y los cortes de suministros, expropiar sin indemnización las viviendas vacías de bancos y fondos y limitar los alquileres.',
      measureNumbers: [8, 24, 25, 26],
    },
    {
      title: 'Sanidad, educación y servicios sociales sin empresas privadas',
      text:
        'Defiende la expulsión de todas las empresas privadas de la educación, la sanidad y los servicios sociales, un único sistema de enseñanza público y laico y una sanidad pública y gratuita que incluya la atención bucodental.',
      measureNumbers: [6, 7, 20, 22],
    },
    {
      title: 'Prohibir la prostitución y cerrar las casas de apuestas',
      text:
        'Propone prohibir la prostitución con medidas de integración de las mujeres afectadas, mantener la ilegalidad de la gestación subrogada, cerrar las casas de apuestas y oponerse a la legalización de nuevas drogas.',
      measureNumbers: [30, 34],
    },
  ],
  'fe-jons': [
    {
      title: 'Sin autonomías, sin monarquía y sin democracia de partidos',
      text:
        'Propone retirar todas las competencias a las comunidades para disolverlas, abolir la monarquía, disolver el «régimen de 1978» y sustituir la democracia de partidos por una participación a través de la familia, el municipio y el sindicato.',
      measureNumbers: [2, 7, 13, 14],
    },
    {
      title: 'Fuera de la OTAN, de la UE y del euro',
      text:
        'Pide el abandono inmediato de la OTAN, el FMI, la UE y la ONU, la salida inmediata del euro, dejar el espacio Schengen y, para la permanencia en la Unión, una salida escalonada y pactada.',
      measureNumbers: [17, 24, 25, 27, 150],
    },
    {
      title: 'Nacionalizar la banca, la energía y los sectores estratégicos',
      text:
        'Dice que quiere desmontar el capitalismo. Nacionaliza la banca, la producción y la distribución de energía y la industria farmacéutica, y propone la nacionalización o la participación del Estado en todos los sectores e industrias estratégicos.',
      measureNumbers: [41, 42, 43, 56, 83, 100],
    },
    {
      title: 'Inmigración: fronteras cerradas, revisión de nacionalidades y expulsiones',
      text:
        'El bloque de inmigración tiene 9 de las 176 propuestas: fronteras cerradas, una visa, la revisión de las nacionalidades concedidas en 35 años, tres generaciones de ius sanguinis, expulsar a los extranjeros con antecedentes penales y un muro en la frontera sur.',
      measureNumbers: [27, 28, 29, 31, 33],
    },
    {
      title: 'Cuatro derogaciones explícitas y el fin del aborto y la eutanasia',
      text:
        'Deroga las leyes LGTBI y de género (incluida la de Violencia de Género), las reformas laborales de PP, PSOE y Podemos, las leyes de memoria y el decreto de zonas de bajas emisiones. Además, quiere ilegalizar las leyes del aborto y de la eutanasia.',
      measureNumbers: [37, 40, 106, 126, 160],
    },
    {
      title: 'Servicios públicos unificados y de titularidad estatal',
      text:
        'Quiere una sanidad y una educación únicas para toda España, acabar con la privatización de la sanidad, crear un Instituto Nacional de Vivienda y fijar un precio máximo del alquiler.',
      measureNumbers: [52, 54, 60, 72, 78],
    },
  ],
  'mundo-mas-justo': [
    {
      title: 'Las personas ocupan casi tres cuartas partes del programa',
      text:
        'De las 125 medidas, 91 están en el bloque de cuidar a las personas y derrotar las desigualdades, con 16 apartados: de la sanidad y la crianza a las prisiones o los autónomos.',
      measureNumbers: [22, 27, 40, 84, 90],
    },
    {
      title: 'Renta básica, 35 horas y pensiones en la Constitución',
      text:
        'Propone implantar en tres años una Renta Básica Universal de forma gradual, reducir la jornada a 35 horas y reconocer las pensiones como derecho fundamental con una reforma constitucional.',
      measureNumbers: [54, 55, 57],
    },
    {
      title: 'Regularización, vías seguras y fin de los CIE',
      text:
        'Quiere aprobar la iniciativa popular de regularización extraordinaria, establecer vías seguras de migración, eliminar los Centros de Internamiento de Extranjeros y acabar con las devoluciones en caliente.',
      measureNumbers: [58, 59, 60, 61, 64],
    },
    {
      title: 'Apoyo a la ley de vivienda, con mejoras',
      text:
        'Apoya la aplicación de la Ley por el Derecho a la Vivienda y quiere completarla con fórmulas como el cohousing, además de un fondo estatal contra el chabolismo.',
      measureNumbers: [34, 35, 38, 83],
    },
    {
      title: 'Cooperación y justicia fiscal mundial',
      text:
        'Pide un impuesto mínimo global del 25 % a las multinacionales, el 0,7 % de la renta nacional para ayuda al desarrollo en 2030 y al menos 2.000 millones de euros para la agencia de cooperación.',
      measureNumbers: [120, 123, 124],
    },
    {
      title: 'Reglas para la política',
      text:
        'Plantea elegir el Consejo General del Poder Judicial por tercios, exigir el cumplimiento de más de dos tercios de los programas, cinco años de incompatibilidad contra las puertas giratorias y rebajar los avales electorales.',
      measureNumbers: [4, 5, 7, 14],
    },
  ],
  'soria-ya': [
    {
      title: 'La despoblación es el eje',
      text:
        'El programa dice que la despoblación es el eje sobre el que se articula. 22 de las 73 propuestas la nombran o hablan de zonas escasamente pobladas, desde un pacto de Estado con el 1 % del PIB hasta la vivienda y el teletrabajo.',
      measureNumbers: [1, 4, 5, 8, 38],
    },
    {
      title: 'Infraestructuras, el bloque más largo',
      text:
        'Infraestructuras tiene 18 de las 73 propuestas: las autovías del Duero, de Navarra y Celtíbera, la carretera 2+1 entre Soria y Logroño y dos líneas de tren con doble vía electrificada.',
      measureNumbers: [10, 11, 13, 14, 17, 18],
    },
    {
      title: 'Rebajas fiscales y ayudas para atraer empresas',
      text:
        'Pide reducir un 50 % la cuota íntegra de los principales impuestos en las zonas escasamente pobladas, ayudas hasta el 20 % de los costes laborales, una tarifa plana de 80 euros para autónomos y financiación al 0 % de interés.',
      measureNumbers: [27, 29, 30, 35, 36],
    },
    {
      title: 'Las promesas de 2005, pendientes',
      text:
        'Cinco propuestas reclaman obras o proyectos que cita el PAES o prometidos desde 2005: la línea de tren a Zaragoza, la presa del Río Mayor, el puerto seco, la banda ancha y el centro de calidad de los alimentos.',
      measureNumbers: [18, 20, 22, 23, 45],
    },
    {
      title: 'Un fondo y organismos para los territorios despoblados',
      text:
        'Pide un Fondo de Inversiones de Soria como el de Teruel, una agencia de desarrollo, ventanillas comarcales contra la despoblación, que se instalen allí organismos del Estado y más inversión en los Presupuestos.',
      measureNumbers: [2, 3, 4, 37, 41],
    },
    {
      title: 'Que los recursos naturales dejen valor en la provincia',
      text:
        'Pide compensaciones por los bosques como sumidero de CO2 y beneficios para las provincias que dan energía renovable, para no ser un «territorio de sacrificio».',
      measureNumbers: [6, 53, 54],
    },
  ],
  upl: [
    {
      title: 'Separar la Región Leonesa de Castilla',
      text:
        'Propone reformar el Estatuto de Castilla y León para promover la segregación de la Región Leonesa, y pide que se la identifique por separado en la documentación y en las estadísticas, con unidades europeas propias para la región y el Bierzo.',
      measureNumbers: [1, 2, 3, 51, 52],
    },
    {
      title: 'Carreteras: el bloque más largo',
      text:
        'Carreteras tiene 14 de las 70 propuestas: autovías, vías rápidas con circunvalaciones, túneles, las rondas de León y Ponferrada y quitar los peajes con el rescate de la autopista León-Astorga.',
      measureNumbers: [9, 10, 15, 18, 21, 22],
    },
    {
      title: 'Tren y mercancías en el Corredor Atlántico',
      text:
        'Pide velocidad alta hacia Monforte y en la Ruta de la Plata, recuperar la vía estrecha de Guardo a León, resolver el bucle de Pajares y apartaderos para trenes de 1.000 metros.',
      measureNumbers: [23, 24, 25, 26, 27],
    },
    {
      title: 'Compensación por las renovables',
      text:
        'Quiere respetar el impacto ambiental, un fondo para las zonas que generan energía, contratos equilibrados con las juntas vecinales y obligar por ley a rehabilitar los terrenos, con efecto retroactivo.',
      measureNumbers: [41, 43, 44, 45],
    },
    {
      title: 'Defensa, ciberseguridad y ciencia con sede en la provincia',
      text:
        'Plantea un polígono de industrias de defensa y un centro de informática de defensa en Astorga, ampliar INCIBE y nuevos centros científicos en Ponferrada y con el CSIC.',
      measureNumbers: [35, 53, 54, 56, 57],
    },
  ],
  'aragon-existe': [
    {
      title: 'Un programa escrito para Teruel y contra la despoblación',
      text:
        'Es el texto de Teruel Existe y se dirige a la provincia. Pide un Pacto de Estado de desarrollo rural y repoblación con financiación estable, y que las políticas se diseñen con el equilibrio territorial como objetivo.',
      measureNumbers: [14, 15, 43, 78, 87],
    },
    {
      title: 'Plan 100/30/30: Internet, servicios y autovías cerca',
      text:
        'Propone 100 megas simétricos en todos los municipios, los servicios públicos básicos a 30 minutos como máximo y una vía de alta capacidad a no más de 30 kilómetros de cada municipio despoblado.',
      measureNumbers: [47, 91, 92, 97],
    },
    {
      title: 'Rebajas e incentivos para las zonas que pierden población',
      text:
        'En pueblos de menos de 5.000 habitantes afectados plantea exenciones de IBI para rentas bajas y medias y un 80 % de rebaja en transmisiones al comprar vivienda. Añade un complemento para empleados públicos y las ayudas máximas a las empresas.',
      measureNumbers: [44, 51, 56, 57],
    },
    {
      title: 'Renovables sí, pero con moratoria a los grandes parques',
      text:
        'Pide frenar los grandes parques y las líneas de muy alta tensión mientras se ordena su despliegue, cobrar un canon a los macroparques y reservar el 20 % de la capacidad de los nudos de transporte para pequeñas instalaciones.',
      measureNumbers: [17, 21, 22, 23, 29],
    },
    {
      title: 'Autovías y tren, con nombres y tramos',
      text:
        'Detalla la A-68, la A-40, la A-25, una autovía nueva entre Teruel y Almansa y variantes de varios pueblos. En ferrocarril pide el corredor Cantábrico-Mediterráneo, electrificar la línea Zaragoza-Teruel-Sagunto y un tren directo a Madrid.',
      measureNumbers: [93, 94, 95, 96],
    },
    {
      title: 'Atención primaria con el 25 % del presupuesto sanitario',
      text:
        'En sanidad propone un pacto nacional para la atención primaria con hasta el 25 % del gasto sanitario, reducir las listas de espera y políticas para atraer y retener personal en el medio rural.',
      measureNumbers: [58, 59, 62, 64],
    },
  ],
  'pdecat-espai-ciu': [
    {
      title: 'Un concierto económico propio para Cataluña',
      text:
        'Pide salir del régimen común con un sistema análogo al foral: todos los impuestos bajo la titularidad de la Generalitat y la Agència Tributària de Catalunya para recaudarlos. A corto plazo reclama entre 7.000 y 10.000 millones de euros más al año.',
      measureNumbers: [3, 154, 155, 156, 157],
    },
    {
      title: 'Bajadas y supresiones de impuestos',
      text:
        'Economía y trabajo es el bloque más largo, con 84 de las 260 propuestas. Quiere eliminar el impuesto a las grandes fortunas y el de envases de plástico, que en Cataluña no se paguen Patrimonio ni Sucesiones y bajar Sociedades para las pymes del 23 % al 20 %.',
      measureNumbers: [166, 167, 168, 169, 170, 171],
    },
    {
      title: 'Más autogobierno, sin hablar de referéndum ni amnistía',
      text:
        'El programa pide las máximas cuotas de autogobierno mediante el diálogo, la bilateralidad y traspasos de competencias. El texto no menciona un referéndum, la autodeterminación ni una amnistía.',
      measureNumbers: [1, 2, 157, 213],
    },
    {
      title: 'Contra la ocupación y la ley de vivienda',
      text:
        'Quiere derogar la Ley 12/2023 por el derecho a la vivienda, endurecer las penas por ocupación y que el desalojo sea posible en 48 horas. A la vez pide doblar las transferencias para alquiler social.',
      measureNumbers: [58, 60, 66, 67, 68],
    },
    {
      title: 'Inversiones pendientes del Estado y gestión propia de trenes y aeropuertos',
      text:
        'Reclama 3.367 millones de euros de inversión no ejecutada y 894 millones para carreteras, la titularidad de toda la red ferroviaria en Cataluña y un modelo propio de gestión de sus cuatro aeropuertos de interés general.',
      measureNumbers: [141, 142, 147, 150, 153],
    },
    {
      title: 'Mochila austríaca e indemnización creciente',
      text:
        'En empleo propone una indemnización que crece con el tiempo, un fondo de capitalización por trabajador al estilo austríaco y un sistema de bonus y malus en las cotizaciones. Pide también una cuota cero para algunos autónomos.',
      measureNumbers: [197, 199, 200, 206],
    },
  ],
  'nc-bc': [
    {
      title: 'El REF abre el programa y es su bloque más largo',
      text:
        'El bloque «Elegimos Canarias. Siempre» tiene 41 de las 195 propuestas, y 21 de ellas son del apartado de los fueros históricos: el Régimen Económico y Fiscal, sus programas en los Presupuestos y sus incentivos. Pide además que el Estado no pueda modificarlo sin acuerdo de Canarias.',
      measureNumbers: [2, 3, 15, 16, 19],
    },
    {
      title: 'Más competencias del Estado para Canarias',
      text:
        'Pide la asunción o el traspaso de la seguridad privada, el salvamento marítimo con un cuerpo de guardacostas propio, los recursos de protección civil, el tráfico y la Justicia, y la cogestión de los aeropuertos.',
      measureNumbers: [22, 100, 127, 129, 130, 131],
    },
    {
      title: 'Trenes en Gran Canaria y Tenerife y vuelos con el 75 % de rebaja',
      text:
        'Reclama que el Estado y la Unión Europea participen en los proyectos de tren, alimentados con hidrógeno, mantener el 75 % de rebaja en los billetes aéreos y marítimos y sacar a Canarias del comercio de emisiones.',
      measureNumbers: [4, 24, 38, 65, 144],
    },
    {
      title: 'Límites al alquiler, a la compra por extranjeros y al crecimiento de población',
      text:
        'Es favorable a topar los alquileres en zonas tensionadas, quiere limitar la compra de viviendas por extranjeros no residentes o no arraigados, regular el alquiler vacacional y explorar medidas temporales para frenar el crecimiento demográfico de las Islas.',
      measureNumbers: [135, 138, 172, 174, 175],
    },
    {
      title: 'Energía renovable al 100 % en 2040 y sin gas',
      text:
        'Plantea un modelo energético 100 % renovable en 2040, rechaza la implantación del gas y detalla medidas para eólica marina, hidrógeno verde, redes inteligentes y geotermia.',
      measureNumbers: [57, 58, 60, 61],
    },
    {
      title: 'Un bloque propio contra la extrema derecha, con veto a los pactos',
      text:
        'El programa dedica un bloque de 5 propuestas a combatir la extrema derecha y afirma que NC-bc no aceptará en ningún caso acuerdos políticos con ella, ni en Canarias, ni en el Estado, ni en la Unión Europea.',
      measureNumbers: [34, 176, 177, 180],
    },
  ],
  jxcat: [
    {
      title: 'Casi tres de cada cuatro propuestas son de economía o de derechos sociales',
      text:
        'El bloque de economía y empleo tiene 241 de las 644 propuestas y el de políticas sociales, 220: suman el 72 %. El déficit fiscal, con el que Junts abre su capítulo económico, tiene 2, y el déficit de inversiones, 4.',
      measureNumbers: [54, 55, 125, 182],
    },
    {
      title: 'Todos los impuestos, para la Generalitat',
      text:
        'Pide que la Generalitat sea titular de todos los impuestos soportados en Cataluña y que su agencia tributaria los recaude, la condonación del Fondo de Liquidez Autonómico y el pago de dos deudas por la disposición adicional 3.ª del Estatuto, de 759 y 3.052 millones de euros.',
      measureNumbers: [149, 150, 55, 58, 59],
    },
    {
      title: 'El traspaso como respuesta al déficit de infraestructuras',
      text:
        'El bloque de infraestructuras tiene 64 propuestas. Junts reclama la titularidad de toda la red ferroviaria que pasa por Cataluña, la gestión de los puertos de Barcelona y Tarragona y las competencias estatales de aviación civil.',
      measureNumbers: [70, 71, 72, 81],
    },
    {
      title: 'La amnistía y la autodeterminación, al principio',
      text:
        'El primer bloque, sobre represión y regeneración democrática, tiene 16 propuestas, entre ellas la ley de amnistía y la derogación del artículo 384 bis de la Ley de Enjuiciamiento Criminal. El bloque exterior defiende el derecho de autodeterminación. El apartado de agravios de las páginas 8 a 20 no tiene propuestas.',
      measureNumbers: [9, 13, 17, 31],
    },
    {
      title: 'Trece derogaciones',
      text:
        'Entre ellas, la ley de unidad de mercado, la ley de racionalización de la Administración local (LRSAL), la «ley mordaza» y la declaración de la tauromaquia como patrimonio cultural.',
      measureNumbers: [124, 513, 545, 637],
    },
    {
      title: 'Los autónomos tienen un capítulo detallado',
      text:
        'Dentro del empleo propone cotizaciones según los ingresos, una tarifa cero para quienes ingresan poco y una bonificación del 50 % durante dos años por contratar al primer trabajador. Para las pymes, el tipo nominal de Sociedades bajaría del 25 % al 20 %.',
      measureNumbers: [213, 214, 216, 159],
    },
  ],
  'escanos-en-blanco': [
    {
      title: 'Un programa de artículo único para dejar escaños vacíos',
      text:
        'La única propuesta es no adquirir la condición plena de diputado, no percibir sueldo, dietas ni complementos y no solicitar ni aceptar subvenciones públicas.',
      measureNumbers: [1],
    },
    {
      title: 'El texto incluye el desacuerdo con el sistema representativo',
      text:
        'El programa se dirige a los electores que no están conformes con el sistema representativo vigente y/o no se encuentran representados. Las versiones de 2015 a 2019 hablaban de electores que deseaban participar.',
      measureNumbers: [1],
    },
  ],
};
