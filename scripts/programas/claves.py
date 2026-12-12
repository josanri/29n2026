"""Añade «Las claves» de un partido a `src/data/<elección>/analysis.ts`.

Uso: python scripts/programas/claves.py <elección> <id> <archivo.json>
El JSON es una lista de {title, text, measureNumbers}. Crea el archivo `analysis.ts` si no existe.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CABECERA = ("import type { KeyFinding } from '@/lib/election-data';\n\n"
            "/** Key findings of the programs, by program id. */\n"
            "export const keyFindingsByParty: Record<string, KeyFinding[]> = {\n};\n")


def escribir(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def main():
    eleccion, ident, archivo = sys.argv[1:4]
    claves = json.loads(Path(archivo).read_text(encoding='utf-8'))
    ruta = RAIZ / 'src' / 'data' / eleccion / 'analysis.ts'
    texto = ruta.read_text(encoding='utf-8') if ruta.exists() else CABECERA
    clave = f"  '{ident}': ["
    assert clave not in texto and f'  {ident}: [' not in texto, f'{ident} ya tiene claves en {ruta}'
    bloque = clave + '\n'
    for c in claves:
        assert 3 <= len(c['measureNumbers']) <= 6 or len(c['measureNumbers']) >= 2, c['title']
        bloque += (f"    {{\n      title: {escribir(c['title'])},\n      text:\n        {escribir(c['text'])},\n"
                   f"      measureNumbers: {json.dumps(c['measureNumbers'])},\n    }},\n")
    bloque += '  ],\n'
    marcador = 'Record<string, KeyFinding[]> = {\n'
    assert marcador in texto
    texto = texto.replace(marcador, marcador + bloque, 1)
    ruta.write_text(texto, encoding='utf-8')
    print('claves añadidas a', ruta)


if __name__ == '__main__':
    main()
