import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pnv': [
    {
      title: 'Parlamento Europeo reforzado y subsidiariedad descentralizada',
      text:
        'Defiende candidaturas europeas a la presidencia de la Comisión, mayor peso legislativo para el Parlamento y una aplicación descentralizada del principio de subsidiariedad que incorpore a las naciones históricas.',
      measureNumbers: [1, 3, 4],
    },
    {
      title: 'Plan europeo de relanzamiento, fiscalidad y política común de I+D+i',
      text:
        'Propone un plan europeo de inversión contra la crisis, comunitarizar gradualmente la política fiscal y social y articular una estrategia europea compartida de investigación e innovación.',
      measureNumbers: [8, 9, 71],
    },
    {
      title: 'Eje Atlántico ferroviario y nueva política energética',
      text:
        'Impulsa el transporte de mercancías por ferrocarril y mar, la participación regional en las redes transeuropeas y una nueva política energética común frente al cambio climático.',
      measureNumbers: [14, 15, 18, 28],
    },
    {
      title: 'Uso oficial del euskera, Erasmus universal y acción exterior común',
      text:
        'Reclama traducir al euskera las normas comunitarias y eliminar trabas a su uso, generalizar el programa Erasmus en las universidades y dotar a Europa de servicio diplomático propio y asiento en la ONU.',
      measureNumbers: [22, 26, 49, 64],
    },
  ],
  'iu': [
    {
      title: 'Alternativa a la Europa neoliberal y defensa de derechos laborales',
      text:
        'Rechaza la Directiva Bolkestein y la privatización postal, defiende el reparto del trabajo, la economía social y el refuerzo de los derechos laborales frente a las políticas de flexibilidad.',
      measureNumbers: [1, 3, 5, 6, 12, 23],
    },
    {
      title: 'Abolición de paraísos fiscales y parque público de alquiler',
      text:
        'Propone abolir los paraísos fiscales, perseguir la delincuencia financiera, proteger a las familias del sobreendeudamiento y adquirir 100.000 viviendas para alquiler protegido.',
      measureNumbers: [32, 33, 37, 41, 46],
    },
    {
      title: 'Servicios públicos protegidos e igualdad de derechos',
      text:
        'Plantea blindar los servicios públicos frente a la lógica de mercado y regular en toda la Unión las uniones de hecho y la igualdad efectiva de derechos sociales.',
      measureNumbers: [2, 100, 240],
    },
    {
      title: 'Inmigración con derechos y cooperación al desarrollo',
      text:
        'Defiende una política común de inmigración integradora que reconozca el derecho al trabajo y los derechos sociales de las personas migrantes y reoriente la cooperación europea al desarrollo.',
      measureNumbers: [27, 270, 271, 280],
    },
  ],
};
