/**
 * What the WebMCP tools of the site share (`tools.ts`, `archive-tools.ts`): the loader of the static data files, with
 * one cache for all the tools, and the readers of a province and of a date.
 */
import { normalizeForSearch } from '@/lib/format';

export interface ProvinceEntry {
  codigo: string;
  nombre: string;
  comunidad: string;
}

const cache = new Map<string, Promise<unknown>>();
export const load = <T>(url: string): Promise<T> => {
  if (!cache.has(url)) {
    cache.set(
      url,
      fetch(url).then((response) => {
        if (!response.ok) {
          cache.delete(url);
          throw new Error(`No se pudo cargar ${url} (${response.status})`);
        }
        return response.json();
      }),
    );
  }
  return cache.get(url) as Promise<T>;
};

/** Common Spanish names for provinces whose official INE name is co-official or in another language. */
const PROVINCE_ALIASES: Record<string, string> = {
  alava: '01',
  araba: '01',
  alicante: '03',
  alacant: '03',
  baleares: '07',
  'islas baleares': '07',
  castellon: '12',
  castello: '12',
  coruna: '15',
  'la coruna': '15',
  gerona: '17',
  guipuzcoa: '20',
  lerida: '25',
  orense: '32',
  valencia: '46',
  vizcaya: '48',
};

/** Finds a Spanish province by INE code (e.g. «28»), full name, co-official half («Araba» / «Álava») or common alias. */
export function findProvince(provinces: readonly ProvinceEntry[], text: unknown): ProvinceEntry {
  const raw = String(text ?? '').trim();
  const wanted = normalizeForSearch(raw);
  const paddedCode = /^\d{1,2}$/.test(raw) ? raw.padStart(2, '0') : '';
  const aliasCode = PROVINCE_ALIASES[wanted];
  const targetCode = paddedCode || aliasCode;

  const found = provinces.find((province) => {
    if (targetCode && province.codigo === targetCode) return true;
    const normalized = normalizeForSearch(province.nombre);
    if (normalized === wanted) return true;
    return province.nombre.split('/').some((part) => normalizeForSearch(part.trim()) === wanted);
  });

  if (!found) {
    throw new Error(
      `No hay ninguna provincia «${raw}». Indica el nombre o el código INE de dos cifras, por ejemplo «Teruel», «Illes Balears» o «28».`,
    );
  }
  return found;
}

export const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

export function assertIsoDate(value: unknown, field: string): string {
  const text = String(value ?? '').trim();
  if (!ISO_DATE.test(text)) {
    throw new Error(`El campo «${field}» debe tener formato AAAA-MM-DD, por ejemplo «2026-11-24».`);
  }
  return text;
}
