#!/usr/bin/env python3
"""Import the May 2015 Cabildos Insulares results (Canary Islands) from the Ministerio del Interior (stdlib only).

Reads `.cache/interior/cabildos_2015/06_201505_1.zip` (one XLSX inside, votes per municipality) and writes:
  - `public/2015/cabildos/resultados/datos/municipios.json`: votes of each candidacy in each municipality.
  - `public/2015/cabildos/resultados/datos/islas.json`: the same, added by island.

The file has no island column. Each municipality is assigned to its island by name (88 municipalities, 7 islands).
No seats are computed: the seats of each Cabildo and its threshold are not in the file.
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))

from import_2023_results import read_xlsx_rows  # noqa: E402

ZIP = ROOT / '.cache' / 'interior' / 'cabildos_2015' / '06_201505_1.zip'
OUT = ROOT / 'public' / '2015' / 'cabildos' / 'resultados' / 'datos'

# Province code (INE) and municipality code inside it -> island. The codes come from the file.
ISLAND_BY_MUNICIPALITY: dict[tuple[str, str], str] = {}
ISLANDS: dict[str, list[str]] = {
    'Lanzarote': ['Arrecife', 'Haría', 'San Bartolomé', 'Teguise', 'Tinajo', 'Tías', 'Yaiza'],
    'Fuerteventura': ['Antigua', 'Betancuria', 'La Oliva', 'Pájara', 'Puerto del Rosario', 'Tuineje'],
    'Gran Canaria': [
        'Agaete', 'Agüimes', 'Artenara', 'Arucas', 'Firgas', 'Gáldar', 'Ingenio', 'Mogán', 'Moya',
        'Las Palmas de Gran Canaria', 'San Bartolomé de Tirajana', 'La Aldea de San Nicolás', 'Santa Brígida',
        'Santa Lucía de Tirajana', 'Santa María de Guía de Gran Canaria', 'Tejeda', 'Telde', 'Teror',
        'Valsequillo de Gran Canaria', 'Valleseco', 'Vega de San Mateo',
    ],
    'Tenerife': [
        'Adeje', 'Arafo', 'Arico', 'Arona', 'Buenavista del Norte', 'Candelaria', 'Fasnia', 'Garachico',
        'La Guancha', 'Guía de Isora', 'Güímar', 'Icod de los Vinos', 'San Cristóbal de La Laguna',
        'La Matanza de Acentejo', 'La Orotava', 'Puerto de la Cruz', 'Los Realejos', 'El Rosario',
        'San Juan de la Rambla', 'San Miguel de Abona', 'Santa Cruz de Tenerife', 'Santa Úrsula',
        'Santiago del Teide', 'El Sauzal', 'Los Silos', 'Tacoronte', 'El Tanque', 'Tegueste', 'La Victoria de Acentejo',
        'Vilaflor de Chasna', 'Granadilla de Abona',
    ],
    'La Palma': [
        'Barlovento', 'Breña Alta', 'Breña Baja', 'Fuencaliente de la Palma', 'Garafía', 'Los Llanos de Aridane',
        'El Paso', 'Puntagorda', 'Puntallana', 'San Andrés y Sauces', 'Santa Cruz de la Palma', 'Tazacorte',
        'Tijarafe', 'Villa de Mazo',
    ],
    'La Gomera': ['Agulo', 'Alajeró', 'Hermigua', 'San Sebastián de la Gomera', 'Valle Gran Rey', 'Vallehermoso'],
    'El Hierro': ['Frontera', 'Valverde', 'El Pinar de El Hierro'],
}
# Municipality names are compared without accents and in lower case.
_NAME_TO_ISLAND = {
    name.lower(): island for island, names in ISLANDS.items() for name in names
}


def normalize(text: str) -> str:
    import unicodedata

    decomposed = unicodedata.normalize('NFKD', text.strip())
    return ''.join(ch for ch in decomposed if not unicodedata.combining(ch)).lower()


_NORMAL_TO_ISLAND = {normalize(name): island for name, island in _NAME_TO_ISLAND.items()}


def ensure_xlsx() -> Path:
    xlsx = ZIP.with_suffix('.xlsx')
    if not xlsx.exists():
        with zipfile.ZipFile(ZIP) as zf:
            names = [n for n in zf.namelist() if n.lower().endswith('.xlsx')]
            if len(names) != 1:
                raise ValueError(f'{ZIP} must hold one XLSX, found {names}')
            xlsx.write_bytes(zf.read(names[0]))
    return xlsx


def main() -> None:
    rows = read_xlsx_rows(ensure_xlsx())
    header = rows[6]
    candidacy_columns = [c for c in sorted(header) if c >= 14]
    municipalities = [r for r in sorted(rows) if r >= 7 and rows[r].get(4, '').strip().isdigit()]
    if len(municipalities) != 88:
        raise ValueError(f'Expected 88 municipalities, found {len(municipalities)}')

    records = []
    islands: dict[str, dict] = {}
    for r in municipalities:
        row = rows[r]
        name = row[5].strip()
        island = _NORMAL_TO_ISLAND.get(normalize(name))
        if island is None:
            raise KeyError(f'No island for municipality {name!r}')
        votes = {header[c].strip(): int(float(row.get(c, '0') or 0)) for c in candidacy_columns}
        valid = int(float(row[10]))
        record = {
            'provincia': row[2].strip().zfill(2),
            'codigo': row[4].strip().zfill(3),
            'municipio': name,
            'isla': island,
            'censo': int(float(row[8])),
            'votantes': int(float(row[9])),
            'validos': valid,
            'candidaturas': {k: v for k, v in votes.items() if v > 0},
        }
        records.append(record)

        agg = islands.setdefault(island, {'isla': island, 'municipios': 0, 'censo': 0, 'votantes': 0, 'validos': 0, 'candidaturas': {}})
        agg['municipios'] += 1
        agg['censo'] += record['censo']
        agg['votantes'] += record['votantes']
        agg['validos'] += valid
        for k, v in record['candidaturas'].items():
            agg['candidaturas'][k] = agg['candidaturas'].get(k, 0) + v

    if len(islands) != 7:
        raise ValueError(f'Expected 7 islands, found {sorted(islands)}')
    # Each island has the municipalities of the list above.
    for island, names in ISLANDS.items():
        found = islands[island]['municipios']
        if found != len(names):
            raise ValueError(f'{island}: {found} municipalities in the file, {len(names)} in the list')

    for agg in islands.values():
        agg['candidaturas'] = dict(sorted(agg['candidaturas'].items(), key=lambda kv: -kv[1]))

    OUT.mkdir(parents=True, exist_ok=True)
    meta = {'eleccion': 'Cabildos Insulares', 'fecha': '2015-05-24', 'fuente': 'Ministerio del Interior (06_201505_1)'}
    (OUT / 'municipios.json').write_text(
        json.dumps({**meta, 'municipios': records}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    (OUT / 'islas.json').write_text(
        json.dumps({**meta, 'islas': sorted(islands.values(), key=lambda a: a['isla'])}, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8')
    print(f'{len(records)} municipalities, 7 islands: ' + ', '.join(f"{i} {a['validos']}" for i, a in islands.items()))


if __name__ == '__main__':
    main()
