/**
 * Extracts `candidaturas.json` from official BOE XML proclamations (2008–2019).
 * Usage: node scripts/extract_candidaturas_xml.ts <xmlPath> <electionId>
 */
import fs from 'node:fs';
import path from 'node:path';

type Chamber = 'Congreso' | 'Senado';
interface Person {
  numero: number;
  nombre: string;
  suplentes?: Person[];
}
interface Candidacy {
  circunscripcion: string;
  camara: Chamber;
  orden: number;
  partido: string;
  titulares: Person[];
  suplentes: Person[];
}

const PROVINCES: Record<string, [string, string[]]> = {
  '01': ['Araba/Álava', ['ALAVA', 'ARABA', 'ARABA ALAVA']],
  '02': ['Albacete', ['ALBACETE']],
  '03': ['Alicante', ['ALICANTE', 'ALACANT', 'ALICANTE ALACANT']],
  '04': ['Almería', ['ALMERIA']],
  '05': ['Ávila', ['AVILA']],
  '06': ['Badajoz', ['BADAJOZ']],
  '07': ['Illes Balears', ['BALEARES', 'ILLES BALEARS', 'ISLAS BALEARES']],
  '08': ['Barcelona', ['BARCELONA']],
  '09': ['Burgos', ['BURGOS']],
  '10': ['Cáceres', ['CACERES']],
  '11': ['Cádiz', ['CADIZ']],
  '12': ['Castellón', ['CASTELLON', 'CASTELLO', 'CASTELLON CASTELLO']],
  '13': ['Ciudad Real', ['CIUDAD REAL']],
  '14': ['Córdoba', ['CORDOBA']],
  '15': ['A Coruña', ['A CORUNA', 'LA CORUNA', 'CORUNA A', 'CORUNA']],
  '16': ['Cuenca', ['CUENCA']],
  '17': ['Girona', ['GIRONA', 'GERONA']],
  '18': ['Granada', ['GRANADA']],
  '19': ['Guadalajara', ['GUADALAJARA']],
  '20': ['Gipuzkoa', ['GUIPUZCOA', 'GIPUZKOA']],
  '21': ['Huelva', ['HUELVA']],
  '22': ['Huesca', ['HUESCA']],
  '23': ['Jaén', ['JAEN']],
  '24': ['León', ['LEON']],
  '25': ['Lleida', ['LLEIDA', 'LERIDA']],
  '26': ['La Rioja', ['LA RIOJA', 'RIOJA']],
  '27': ['Lugo', ['LUGO']],
  '28': ['Madrid', ['MADRID']],
  '29': ['Málaga', ['MALAGA']],
  '30': ['Murcia', ['MURCIA']],
  '31': ['Navarra', ['NAVARRA']],
  '32': ['Ourense', ['OURENSE', 'ORENSE']],
  '33': ['Asturias', ['ASTURIAS']],
  '34': ['Palencia', ['PALENCIA']],
  '35': ['Las Palmas', ['LAS PALMAS']],
  '36': ['Pontevedra', ['PONTEVEDRA']],
  '37': ['Salamanca', ['SALAMANCA']],
  '38': ['Santa Cruz de Tenerife', ['SANTA CRUZ DE TENERIFE']],
  '39': ['Cantabria', ['CANTABRIA']],
  '40': ['Segovia', ['SEGOVIA']],
  '41': ['Sevilla', ['SEVILLA']],
  '42': ['Soria', ['SORIA']],
  '43': ['Tarragona', ['TARRAGONA']],
  '44': ['Teruel', ['TERUEL']],
  '45': ['Toledo', ['TOLEDO']],
  '46': ['Valencia', ['VALENCIA', 'VALENCIA VALENCIA']],
  '47': ['Valladolid', ['VALLADOLID']],
  '48': ['Bizkaia', ['VIZCAYA', 'BIZKAIA']],
  '49': ['Zamora', ['ZAMORA']],
  '50': ['Zaragoza', ['ZARAGOZA']],
  '51': ['Ceuta', ['CEUTA']],
  '52': ['Melilla', ['MELILLA']],
};

const norm = (s: string) =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toUpperCase()
    .replace(/[^A-Z0-9]+/g, ' ')
    .trim();

const PROVINCE_LOOKUP = new Map<string, string>();
for (const [code, [, aliases]] of Object.entries(PROVINCES)) {
  for (const alias of aliases) {
    PROVINCE_LOOKUP.set(norm(alias), code);
  }
}

function resolveProvince(header: string): string | null {
  const cleaned = norm(header)
    .replace(/^JUNTA ELECTORAL PROVINCIAL (?:DE )+/, '')
    .replace(/^JUNTA ELECTORAL (?:DE )+/, '')
    .replace(/^JUNTA ELECTORAL /, '')
    .replace(/^(?:DE )+/, '')
    .trim();
  if (PROVINCE_LOOKUP.has(cleaned)) return PROVINCE_LOOKUP.get(cleaned)!;
  const withoutArticle = cleaned.replace(/^(?:LA|LAS|LOS|DEL)\s+/, '').trim();
  if (PROVINCE_LOOKUP.has(withoutArticle)) return PROVINCE_LOOKUP.get(withoutArticle)!;
  for (const [alias, code] of PROVINCE_LOOKUP) {
    if (cleaned === alias || cleaned.startsWith(`${alias} `) || cleaned.endsWith(` ${alias}`)) return code;
  }
  return null;
}

const decodeXml = (s: string) =>
  s
    .replace(/<[^>]+>/g, '')
    .replace(/&nbsp;|&#160;/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&apos;/g, "'")
    .replace(/\u00a0/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();

const cleanName = (s: string) => s.replace(/\.$/, '').trim();

export function parseBoeXml(xml: string) {
  const start = xml.lastIndexOf('<texto>');
  const end = xml.lastIndexOf('</texto>');
  if (start === -1 || end === -1 || end <= start) throw new Error('No <texto> element in XML');
  const body = xml.slice(start + 7, end);

  const byProvince = new Map<string, Candidacy[]>();
  for (const code of Object.keys(PROVINCES)) byProvince.set(code, []);

  let currentCode: string | null = null;
  let currentChamber: Chamber | null = null;
  let currentConstituency = '';
  let currentList: Candidacy | null = null;
  let inSuplentes = false;
  let currentTitular: Person | null = null;

  const flushList = () => {
    if (currentList && currentCode) {
      byProvince.get(currentCode)!.push(currentList);
    }
    currentList = null;
    inSuplentes = false;
    currentTitular = null;
  };

  const hasSlashCandidates = body.includes('. / ');
  for (const match of body.matchAll(/<p[^>]*class="([^"]*)"[^>]*>([\s\S]*?)<\/p>/g)) {
    const cls = match[1];
    const isHeadingClass =
      cls === 'centro_negrita' || cls === 'JUNTA_ELEC' || cls === 'NBC_NEGRA_CENTRO_ELEC' || cls === '[No paragraph style]';
    const lines = match[2]
      .split(/\r?\n/)
      .map(decodeXml)
      .filter(Boolean);

    for (const line of lines) {
      if (isHeadingClass || hasSlashCandidates) {
        const introMatch = line.match(/^La Junta Electoral(?: Provincial)? de ([^,]+), en su reuni/i);
        if (introMatch) {
          const code = resolveProvince(introMatch[1]);
          if (code) {
            flushList();
            currentCode = code;
            currentChamber = null;
            currentConstituency = PROVINCES[code][0];
            continue;
          }
        }
        if (/^junta electoral/i.test(line) || (isHeadingClass && /junta electoral/i.test(line))) {
          const code = resolveProvince(line);
          if (code) {
            flushList();
            currentCode = code;
            currentChamber = null;
            currentConstituency = PROVINCES[code][0];
            continue;
          }
        }
        if (/^CONGRESO DE LOS DIPUTADOS\.?$/i.test(line)) {
          flushList();
          currentChamber = 'Congreso';
          if (currentCode) currentConstituency = PROVINCES[currentCode][0];
          continue;
        }
        if (/^SENADO\.?$/i.test(line)) {
          flushList();
          currentChamber = 'Senado';
          if (currentCode) currentConstituency = PROVINCES[currentCode][0];
          continue;
        }
        const circMatch = line.match(/^Circunscripci[oó]n(?:\s+electoral)?\s*:\s*(.+)$/i);
        if (circMatch) {
          flushList();
          currentConstituency = cleanName(circMatch[1]);
          continue;
        }
      }

      if (!currentCode || !currentChamber) continue;

      const isSlashPartyHeader =
        hasSlashCandidates &&
        (/^\d+\.\s+(?![/])/.test(line) ||
          (!/^\d+\.\s*\//.test(line) &&
            !/^Suplente/i.test(line) &&
            /[A-ZÁÉÍÓÚÑ]/.test(line) &&
            line === line.toUpperCase() &&
            (!currentList || currentList.titulares.length > 0)));
      if (cls === 'centro_redonda' || cls === 'RBC_REDONDO_CENTRADA' || cls === 'RVC_VERSAL_CENTRADA' || isSlashPartyHeader) {
        const partyMatch = line.match(/^(\d+)\.\s*(.+)$/);
        flushList();
        const orden = partyMatch ? Number(partyMatch[1]) : byProvince.get(currentCode)!.filter((c) => c.camara === currentChamber && c.circunscripcion === currentConstituency).length + 1;
        const partido = cleanName(partyMatch ? partyMatch[2] : line);
        currentList = {
          circunscripcion: currentConstituency,
          camara: currentChamber,
          orden,
          partido,
          titulares: [],
          suplentes: [],
        };
        continue;
      }

      if (!currentList) continue;

      if (hasSlashCandidates && currentList.titulares.length === 0 && !/^\d+\.\s*\//.test(line) && !/^Suplente/i.test(line)) {
        currentList.partido = cleanName(`${currentList.partido} ${line}`);
        continue;
      }

      if (/^Suplentes\s*:?$/i.test(line)) {
        inSuplentes = true;
        currentTitular = null;
        continue;
      }

      const supMatch = line.match(/^Suplente(?:\s+(\d+))?\s*:\s*(.+)$/i);
      if (supMatch) {
        const numero = supMatch[1] ? Number(supMatch[1]) : (currentTitular?.suplentes?.length ?? 0) + 1;
        const nombre = cleanName(supMatch[2]);
        if (currentTitular) {
          (currentTitular.suplentes ??= []).push({ numero, nombre });
        } else {
          currentList.suplentes.push({ numero, nombre });
        }
        continue;
      }

      const personMatch = line.match(/^(\d+)\.\s*(?:\/\s*)?(.+)$/);
      if (personMatch) {
        const numero = Number(personMatch[1]);
        const nombre = cleanName(personMatch[2]);
        if (inSuplentes) {
          currentList.suplentes.push({ numero, nombre });
        } else {
          const person: Person = currentChamber === 'Senado' ? { numero, nombre, suplentes: [] } : { numero, nombre };
          currentList.titulares.push(person);
          currentTitular = person;
        }
      }
    }
  }
  flushList();

  return {
    provincias: Object.entries(PROVINCES)
      .sort(([a], [b]) => a.localeCompare(b))
      .map(([codigo, [nombre]]) => ({
        codigo,
        nombre,
        candidaturas: byProvince.get(codigo)!,
      })),
  };
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/, '$1'))) {
  const [, , xmlPath, electionId] = process.argv;
  if (!xmlPath || !electionId) {
    console.error('Usage: node scripts/extract_candidaturas_xml.ts <xmlPath> <electionId>');
    process.exit(1);
  }
  const xml = fs.readFileSync(xmlPath, 'utf8');
  const parsed = parseBoeXml(xml);
  const outPath = path.resolve('public', electionId, 'datos-electorales', 'candidaturas.json');
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, `${JSON.stringify(parsed)}\n`, 'utf8');
  const empty = parsed.provincias.filter((p) => p.candidaturas.length === 0).map((p) => p.nombre);
  const total = parsed.provincias.reduce((sum, p) => sum + p.candidaturas.length, 0);
  console.log(`${electionId}: ${total} candidaturas across ${parsed.provincias.length} provinces (empty: ${empty.length ? empty.join(', ') : 'none'})`);
}
