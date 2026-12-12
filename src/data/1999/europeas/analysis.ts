import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'bng': [
    {
      title: 'Presencia institucional de Galiza, lengua gallega y relación con Portugal',
      text:
        'Reclama representación directa de Galiza en las instituciones europeas, una concepción de la UE basada en los pueblos, protección lingüística y cultural y el refuerzo de la cooperación con Portugal.',
      measureNumbers: [1, 2, 3, 4],
    },
    {
      title: 'Defensa de la ganadería, las OCM y el sector forestal',
      text:
        'Critica los recortes en fondos estructurales y exige reformar la política agraria y las organizaciones comunes de mercado de leche, carne y vino junto a una política forestal adaptada a Galiza.',
      measureNumbers: [5, 6, 7, 8, 10],
    },
    {
      title: 'Nuevo estatus pesquero para Galiza y reforma de la PCP',
      text:
        'Demanda un estatus específico para Galiza como región altamente dependiente de la pesca, una Política Común de Pesca no discriminatoria, reparto justo de TAC y derechos para trabajadores de sociedades mixtas.',
      measureNumbers: [11, 12, 13, 16, 17],
    },
    {
      title: 'Redes transeuropeas, política industrial y defensa del bienestar',
      text:
        'Pide integrar a Galiza en las redes transeuropeas de transporte y energía, respaldar la industria y la I+D y defender el empleo, la salud, la educación pública, la igualdad y el Estado del bienestar.',
      measureNumbers: [18, 20, 22, 26, 28],
    },
  ],
};
