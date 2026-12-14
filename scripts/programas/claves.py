"""Añade «Las claves» de un partido a `src/data/<elección>/analysis.json`.

Uso: python scripts/programas/claves.py <elección> <id> <archivo.json>
El JSON es una lista de {title, text, measureNumbers}. Crea el archivo `analysis.json` si no existe.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def main():
    eleccion, ident, archivo = sys.argv[1:4]
    claves = json.loads(Path(archivo).read_text(encoding='utf-8'))
    ruta = RAIZ / 'src' / 'data' / eleccion / 'analysis.json'
    datos = json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else {'keyFindingsByParty': {}}
    por_partido = datos['keyFindingsByParty']
    assert ident not in por_partido, f'{ident} ya tiene claves en {ruta}'
    for c in claves:
        assert set(c) == {'title', 'text', 'measureNumbers'}, c
        assert len(c['measureNumbers']) >= 2, c['title']
    por_partido[ident] = claves
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(datos, ensure_ascii=False, indent=2) + '\n')
    print('claves añadidas a', ruta)


if __name__ == '__main__':
    main()
