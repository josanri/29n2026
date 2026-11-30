/**
 * The municipalities of a municipal election (`src/data/<election>/municipios.json`, written by
 * `scripts/municipios_ine.py`). An election without municipalities gets the empty default file.
 *
 * The file has one line for each municipality: `[ine, nombre, slug, poblacion, concejales]`. The page of each
 * municipality is not a static file: the Worker fills the template `/municipio/` with one line of
 * `/datos/municipios.json` (`worker/municipality.ts`). So 8,000 municipalities add 3 files to `dist/`, not 8,000.
 */
import rawMunicipalities from '../data/2027/municipales/municipios.json';
import { geography } from '@/lib/geography';

export interface Municipality {
  /** INE code, five digits: the identifier. */
  code: string;
  name: string;
  /** The address of its page: `/<slug>/`. */
  slug: string;
  population: number;
  /** Councillors (LOREG, art. 179.1). */
  councillors: number;
  provinceCode: string;
}

export interface MunicipalProvince {
  code: string;
  name: string;
  slug: string;
  municipalities: Municipality[];
  population: number;
  councillors: number;
}

type Row = [code: string, name: string, slug: string, population: number, councillors: number];
const raw = rawMunicipalities as unknown as { fuente?: { nombre: string; url: string; fecha: string }; municipios: Row[] };

/** The source of the population, and its date (`AAAA-MM-DD`). `null` when the election has no municipalities. */
export const municipalSource = raw.fuente ?? null;

export const municipalities: Municipality[] = raw.municipios.map(([code, name, slug, population, councillors]) => ({
  code,
  name,
  slug,
  population,
  councillors,
  provinceCode: code.slice(0, 2),
}));

/** The slug of a name: no accents, lowercase, hyphens. The same rule as `scripts/municipios_ine.py`. */
export const slugify = (text: string) =>
  text
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');

/** Absolute majority of a council: half of the councillors plus one. */
export const councilMajority = (councillors: number) => Math.floor(councillors / 2) + 1;

/** The provinces with their municipalities, in the order of the INE code. */
export const municipalProvinces: MunicipalProvince[] = geography.provinces
  .map((province) => {
    const list = municipalities.filter((town) => town.provinceCode === province.code);
    return {
      code: province.code,
      name: province.name,
      slug: slugify(province.name),
      municipalities: list,
      population: list.reduce((sum, town) => sum + town.population, 0),
      councillors: list.reduce((sum, town) => sum + town.councillors, 0),
    };
  })
  .filter((province) => province.municipalities.length > 0)
  .sort((a, b) => a.code.localeCompare(b.code));

export const provinceByCode = new Map(municipalProvinces.map((province) => [province.code, province]));

export const totalCouncillors = municipalities.reduce((sum, town) => sum + town.councillors, 0);
