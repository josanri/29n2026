/**
 * Builds the totals of the votes of the plenary of the Congress for the legislatures I to IX (1979–2011), which have
 * no open data of each vote, from the «Diario de Sesiones» of each session:
 *   src/data/congreso/<legislatura>/totales.json   every vote: date, item, what is voted, totals, result
 *
 * Input, in `.cache/congreso/ds/L<n>/PL_<nnn>.pdf` (not in git; see `docs/votaciones-congreso.md` to download it
 * again). The script makes the text of each PDF with `pdftotext` (Poppler) next to it, once.
 *
 *   node scripts/congreso/diarios.ts [--legislatura ix]
 */
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { parseArgs } from 'node:util';
import { TOTALS_LEGISLATURES } from '../../src/lib/congress-legislatures.ts';
import { parseSessionText, type CongressTotalsFile, type TotalsVote } from '../../src/lib/congress-session-text.ts';

const { values } = parseArgs({ options: { legislatura: { type: 'string' } } });
const CACHE = '.cache/congreso/ds';

for (const config of TOTALS_LEGISLATURES) {
  if (values.legislatura && values.legislatura !== config.id) continue;
  const dir = `${CACHE}/L${config.number}`;
  if (!existsSync(dir)) {
    console.warn(`${config.roman}: no hay diarios en ${dir}`);
    continue;
  }

  const materias: string[] = [];
  const materiaIndex = new Map<string, number>();
  const votaciones: TotalsVote[] = [];
  const missing: number[] = [];
  const undated: number[] = [];
  let lastDate = '';
  let downloaded = '';

  const sessions = new Map<number, ReturnType<typeof parseSessionText>>();
  for (let n = 1; n <= config.sessions; n++) {
    const name = `PL_${String(n).padStart(3, '0')}`;
    const pdf = `${dir}/${name}.pdf`;
    const txt = `${dir}/${name}.txt`;
    if (!existsSync(pdf)) {
      missing.push(n);
      continue;
    }
    if (!existsSync(txt)) execFileSync('pdftotext', ['-enc', 'UTF-8', pdf, txt]);
    const modified = statSync(pdf).mtime.toISOString().slice(0, 10);
    if (modified > downloaded) downloaded = modified;
    sessions.set(n, parseSessionText(readFileSync(txt, 'utf8')));
  }

  for (const [n, session] of sessions) {
    // The Diarios go in date order. A date read wrong (an OCR error: 1984 for 1983) is after the dates of the next
    // Diarios; a Diario without a readable date, or with a wrong one, takes the date of the Diario before it.
    const next = [1, 2, 3].map((d) => sessions.get(n + d)?.fecha).filter((date): date is string => Boolean(date) && date! >= lastDate);
    const fits = session.fecha && session.fecha >= lastDate && (next.length === 0 || session.fecha <= next.sort()[0]);
    const fecha = fits ? session.fecha! : lastDate;
    if (!fits) undated.push(n);
    lastDate = fecha;

    session.votes.forEach(({ materia, ...vote }, k) => {
      let m: number | undefined;
      if (materia) {
        m = materiaIndex.get(materia);
        if (m === undefined) {
          m = materias.push(materia) - 1;
          materiaIndex.set(materia, m);
        }
      }
      votaciones.push({ id: `${n}-${k + 1}`, fecha, sesion: n, ...(m !== undefined ? { m } : {}), ...(session.permanente ? { permanente: true } : {}), ...vote });
    });
  }

  const file: CongressTotalsFile = {
    legislatura: config.id,
    fuente: 'https://www.congreso.es/es/indice-de-publicaciones',
    diario: `https://www.congreso.es/public_oficiales/L${config.number}/CONG/DS/PL/PL_{n}.PDF`,
    descargado: downloaded,
    materias,
    votaciones,
  };
  const out = `src/data/congreso/${config.id}`;
  mkdirSync(out, { recursive: true });
  const json = JSON.stringify(file);
  writeFileSync(`${out}/totales.json`, json);

  const review = votaciones.filter((vote) => vote.revisar).length;
  const noText = votaciones.filter((vote) => !vote.texto).length;
  const noResult = votaciones.filter((vote) => !vote.resultado).length;
  console.log(
    `${config.roman}: ${votaciones.length} votaciones de ${config.sessions - missing.length} diarios, ${(json.length / 1e6).toFixed(1)} MB; ` +
      `${review} no suman, ${noText} sin texto, ${noResult} sin resultado; diarios sin fecha: ${undated.length}`,
  );
  if (missing.length) console.warn(`  faltan ${missing.length} diarios: ${missing.slice(0, 20).join(', ')}${missing.length > 20 ? '…' : ''}`);
}
