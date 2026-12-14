"""Crea una elección autonómica nueva para los programas: su `eleccion.json`, un `analysis.ts` vacío y un manifiesto vacío.
Los datos (fecha, nombre, lugar) salen del resumen de resultados del archivo. `src/lib/program-election.ts` encuentra la
carpeta solo, y las páginas de los partidos salen de `src/pages/[year]/autonomicas/[comunidad]/partidos/`.

Uso: python scripts/programas/nueva_eleccion.py 2015/autonomicas/andalucia
Si la elección ya existe, no hace nada. Se corre una vez, con la reserva `_build` o con una reserva del id `eleccion-<id>`.
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def escribir(ruta, contenido):
    with open(ruta, 'w', encoding='utf-8', newline='\n') as f:
        f.write(contenido)

MESES = ['E', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D']
NOMBRES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
LUGARES = {'pais-vasco': 'País Vasco', 'castilla-y-leon': 'Castilla y León', 'castilla-la-mancha': 'Castilla-La Mancha',
           'comunitat-valenciana': 'Comunitat Valenciana', 'la-rioja': 'La Rioja'}


def main(id_):
    anio, tipo, lugar = id_.split('/')
    assert tipo == 'autonomicas'
    resumen = json.loads((RAIZ / 'public/archivo/autonomicas' / lugar / anio / 'resumen.json').read_text(encoding='utf-8'))
    fecha = resumen['date']
    a, m, d = (int(x) for x in fecha.split('-'))
    corto = f'{d}{MESES[m - 1]}'
    larga = f'{d} de {NOMBRES[m - 1]} de {a}'
    nombre = re.sub(r'\s+\d{4}$', '', resumen['name'])
    sitio = LUGARES.get(lugar, resumen['communityName'])
    eleccion = RAIZ / 'src/data' / id_ / 'eleccion.json'
    if eleccion.exists():
        print('Ya existe:', id_)
        return
    eleccion.parent.mkdir(parents=True, exist_ok=True)
    datos = {'election': {'id': id_, 'year': a, 'kind': 'autonomicas', 'place': sitio, 'shortName': corto, 'name': nombre,
                          'date': fecha, 'longDate': larga, 'sections': []},
             'downloadFileNames': {}}
    escribir(eleccion, json.dumps(datos, ensure_ascii=False, indent=2) + '\n')
    # analysis.ts y manifiesto
    analisis = RAIZ / 'src/data' / id_ / 'analysis.ts'
    analisis.parent.mkdir(parents=True, exist_ok=True)
    if not analisis.exists():
        escribir(analisis, f"import type {{ KeyFinding }} from '@/lib/election-data';\n\n/** «Las claves» of the programs of the {sitio} regional election of {larga}. */\nexport const keyFindingsByParty: Record<string, KeyFinding[]> = {{\n}};\n")
    manifiesto = RAIZ / 'scripts/data' / f'{id_}.json'
    manifiesto.parent.mkdir(parents=True, exist_ok=True)
    if not manifiesto.exists():
        escribir(manifiesto, '{}\n')
    print('Creada:', id_, corto, larga, nombre)


if __name__ == '__main__':
    main(sys.argv[1])
