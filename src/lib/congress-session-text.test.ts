import { describe, expect, it } from 'vitest';
import { parseResult, parseSessionText, parseVoteNumber, sessionDate } from '@/lib/congress-session-text';
import { legislatureTotals } from '@/lib/congress-totals-data';

describe('parseVoteNumber', () => {
  it('reads digits, words and OCR errors', () => {
    expect(parseVoteNumber('333')).toBe(333);
    expect(parseVoteNumber(' nueve.')).toBe(9);
    expect(parseVoteNumber('una')).toBe(1);
    expect(parseVoteNumber('treinta y una')).toBe(31);
    expect(parseVoteNumber('veintidós')).toBe(22);
    expect(parseVoteNumber('3O5')).toBe(305);
    expect(parseVoteNumber(' k67')).toBe(67);
    expect(parseVoteNumber('. tres')).toBe(3);
    expect(parseVoteNumber('Grupo')).toBeUndefined();
  });
});

describe('parseResult', () => {
  it('reads the totals', () => {
    expect(parseResult(' votos emitidos, 333; a favor, 154; en contra, 170; abstenciones, nueve')).toEqual({ emitidos: 333, si: 154, no: 170, abs: 9 });
  });

  it('accepts the errors of the scanned Diarios', () => {
    expect(parseResult(' votos mnitidm, 242; a favor, 234; en contra, siete; abstenciones, una')).toEqual({ emitidos: 242, si: 234, no: 7, abs: 1 });
    expect(parseResult('votae emitidos, 262; a favor, 261; en cuntrcr, uno')).toEqual({ emitidos: 262, si: 261, no: 1 });
    expect(parseResult('votos emitidos, 320 a favor, 153; en contra, 166; abstenciones, una')).toMatchObject({ emitidos: 320, si: 153, no: 166 });
  });

  it('reads the form of the first legislature, with the number first', () => {
    expect(parseResult(' 306 votos emitidos; 304favorables: uno negativo; una abstención')).toEqual({ emitidos: 306, si: 304, no: 1, abs: 1 });
  });

  it('takes the total after the remote votes', () => {
    expect(parseResult('votos emitidos, 341 más 3 votos telemáticos, 344; a favor, 344')).toEqual({ emitidos: 344, si: 344 });
  });
});

describe('sessionDate', () => {
  it('reads the date of the session, with OCR errors', () => {
    expect(sessionDate('Sesión plenaria núm. 92\ncelebrada el martes 8 de septiembre de 2009')).toBe('2009-09-08');
    expect(sessionDate('celebrada el miércoles, 18 de junio de 198O')).toBe('1980-06-18');
  });
});

describe('parseSessionText', () => {
  const text = [
    'CORTES GENERALES8 de septiembre de 2009.—Núm. 100',
    'PRESIDENCIA DEL EXCMO. SR. D. JOSÉ BONO MARTÍNEZ Sesión plenaria núm. 92',
    'celebrada el martes 8 de septiembre de 2009',
    'Toma en consideración de proposiciones de ley:',
    '— Del Grupo Parlamentario Popular en el Congreso, relativa a los incentivos fiscales a los autónomos. «BOCG. Congreso de los Diputados», serie B, número 173-1. (Número de expediente 122/000150.) . . . . 5',
    'TOMA EN CONSIDERACIÓN DE PROPOSICIONES DE LEY. (VOTACIÓN.)',
    '— DEL GRUPO PARLAMENTARIO POPULAR EN EL CONGRESO, RELATIVA A LOS INCENTIVOS FISCALES A LOS AUTÓNOMOS. (Número de expediente 122/000150.)',
    'El señor PRESIDENTE: Señorías, votamos la toma en consideración de la proposición de ley del Grupo Parlamentario Popular.',
    'Comienza la votación. (Pausa.)',
    'Efectuada la votación, dio el siguiente resultado: votos emitidos, 333; a favor, 154; en contra, 170; abstenciones, nueve.',
    'El señor PRESIDENTE: Queda rechazada. Enmienda 1256. Comienza la votación. (Pausa.)',
    'Efectuada la votación, dio el siguiente resultado: votos emitidos, 345; a favor, 149; en contra, 183.',
    'El señor PRESIDENTE: Queda aprobada.',
  ].join('\n');
  const session = parseSessionText(text);

  it('reads each vote with its item, its text and its result', () => {
    expect(session.fecha).toBe('2009-09-08');
    expect(session.votes).toHaveLength(2);
    expect(session.votes[0]).toEqual({
      materia: 'Del Grupo Parlamentario Popular en el Congreso, relativa a los incentivos fiscales a los autónomos',
      texto: 'Señorías, votamos la toma en consideración de la proposición de ley del Grupo Parlamentario Popular.',
      totales: [154, 170, 9],
      emitidos: 333,
      resultado: 'rechazada',
      presidencia: 'Queda rechazada.',
    });
  });

  it('takes the text after the result of the vote before, and marks totals that do not add up', () => {
    expect(session.votes[1]).toMatchObject({ texto: 'Enmienda 1256.', totales: [149, 183, 0], resultado: 'aprobada', revisar: true });
  });

  it('reads the short and the passive forms of the result', () => {
    const vote = (after: string) =>
      parseSessionText(`Comienza la votación. (Pausa.)\nEfectuada la votación, dio el siguiente resultado: votos emitidos, 3; a favor, 2; en contra, 1.\n${after}`).votes[0];
    expect(vote('El señor PRESIDENTE: Rechazadas. Enmienda 732. Comienza la votación. (Pausa.)')).toMatchObject({ resultado: 'rechazada', presidencia: 'Rechazadas.' });
    expect(vote('El señor PRESIDENTE: La proposición de ley ha sido tomada en consideración.')).toMatchObject({ resultado: 'aprobada' });
    expect(vote('El señor PRESIDENTE: Moción del Grupo Mixto. No ha sido aceptada.')).toMatchObject({ resultado: 'rechazada' });
    expect(vote('Aprobado el texto en una tribuna.').resultado).toBeUndefined();
  });

  it('marks a session of the Diputación Permanente', () => {
    expect(parseSessionText('Sesión de la Diputación Permanente núm. 17\ncelebrada el lunes 12 de diciembre de 2011').permanente).toBe(true);
    expect(session.permanente).toBeUndefined();
  });
});

describe('the totals of the site', () => {
  it('have dates in order and inside the years of the legislature', () => {
    for (const { config, file } of legislatureTotals) {
      const [from, to] = config.years.split('–').map(Number);
      let last = '';
      for (const vote of file.votaciones) {
        expect(vote.fecha >= last, `${config.id} ${vote.id}`).toBe(true);
        last = vote.fecha;
        const year = Number(vote.fecha.slice(0, 4));
        expect(year >= from && year <= to, `${config.id} ${vote.id} ${vote.fecha}`).toBe(true);
      }
    }
  });
});
