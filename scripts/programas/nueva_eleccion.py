"""Crea una elección autonómica nueva para los programas: páginas, `analysis.ts` vacío, manifiesto vacío y la entrada en
`src/lib/program-election.ts`. Los datos (fecha, nombre, lugar) salen del resumen de resultados del archivo.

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
PAGINAS = {
    'index.astro': ("GeneralPartyPage", "@/components/generales/GeneralPartyPage.astro",
                    "export function getStaticPaths() {{\n  return municipalPrograms('{id}').map((program) => ({{ params: {{ party: program.id }} }}));\n}}\n---\n\n<GeneralPartyPage electionId=\"{id}\" partyId={{Astro.params.party!}} />\n"),
    'medidas.astro': ("GeneralMeasuresPage", "@/components/generales/GeneralMeasuresPage.astro",
                      "export function getStaticPaths() {{\n  return municipalPrograms('{id}').map((program) => ({{ params: {{ party: program.id }} }}));\n}}\n---\n\n<GeneralMeasuresPage electionId=\"{id}\" partyId={{Astro.params.party!}} />\n"),
    'bloque/[id].astro': ("GeneralBlockPage", "@/components/generales/GeneralBlockPage.astro",
                          "export function getStaticPaths() {{\n  return municipalPrograms('{id}').flatMap((program) =>\n    program.blocks.map((block) => ({{ params: {{ party: program.id, id: String(block.id) }} }})),\n  );\n}}\n---\n\n<GeneralBlockPage electionId=\"{id}\" partyId={{Astro.params.party!}} blockId={{Number(Astro.params.id)}} />\n"),
}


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
    ident = re.sub(r'-(\w)', lambda x: x.group(1).upper(), lugar)
    ident = ident[:1].upper() + ident[1:]
    variable = f'findings{ident}{anio}'

    fichero = RAIZ / 'src/lib/program-election.ts'
    texto = fichero.read_text(encoding='utf-8')
    if f"'{id_}': {{" in texto:
        print('Ya existe:', id_)
        return
    # páginas
    for nombre_pagina, (comp, ruta, cuerpo) in PAGINAS.items():
        destino = RAIZ / 'src/pages' / id_ / 'partidos/[party]' / nombre_pagina
        destino.parent.mkdir(parents=True, exist_ok=True)
        escribir(destino, f"---\nimport {comp} from '{ruta}';\nimport {{ municipalPrograms }} from '@/lib/program-election';\n\n" + cuerpo.format(id=id_))
    # analysis.ts y manifiesto
    analisis = RAIZ / 'src/data' / id_ / 'analysis.ts'
    analisis.parent.mkdir(parents=True, exist_ok=True)
    if not analisis.exists():
        escribir(analisis, f"import type {{ KeyFinding }} from '@/lib/election-data';\n\n/** «Las claves» of the programs of the {sitio} regional election of {larga}. */\nexport const keyFindingsByParty: Record<string, KeyFinding[]> = {{\n}};\n")
    manifiesto = RAIZ / 'scripts/data' / f'{id_}.json'
    manifiesto.parent.mkdir(parents=True, exist_ok=True)
    if not manifiesto.exists():
        escribir(manifiesto, '{}\n')
    # program-election.ts: importación y entrada
    ancla = "import { keyFindingsByParty as findingsEuropeas1994 }"
    assert texto.count(ancla) == 1
    texto = texto.replace(ancla, f"import {{ keyFindingsByParty as {variable} }} from '@/data/{id_}/analysis';\n{ancla}")
    fin = "};\n\nexport type AutonomicProgramElectionId"
    assert texto.count(fin) == 1
    entrada = f"""  '{id_}': {{
    election: {{
      id: '{id_}',
      year: {a},
      kind: 'autonomicas',
      place: '{sitio}',
      shortName: '{corto}',
      name: '{nombre}',
      date: '{fecha}',
      longDate: '{larga}',
      sections: [],
    }} satisfies ElectionInfo,
    keyFindingsByParty: {variable},
    downloadFileNames: {{
    }} as Record<string, string>,
  }},
"""
    texto = texto.replace(fin, entrada + fin)
    escribir(fichero, texto)
    print('Creada:', id_, corto, larga, nombre)


if __name__ == '__main__':
    main(sys.argv[1])
