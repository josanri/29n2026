"""Traducción al castellano de un programa escrito en otro idioma, en capa aparte y marcada (src/lib/translations.ts).

El texto original no se toca. El proceso tiene cinco pasos:
  1. preparar: corta las medidas del programa en trozos (`in-NN.json`, una lista de {n, titulo, texto}).
  2. Un modelo traduce los trozos (`out-NN.json`, la misma lista, con el título y el texto en castellano).
  3. comprobar: valida `out-*.json` (o `rev-*.json`) contra el original sin generar el archivo final.
  4. Un segundo modelo revisa las traducciones y escribe solo los parches (`patch-*.json` o `patch.json`), que
     `aplicar` fusiona sobre `out-*.json` para crear `rev-*.json`.
  5. unir: junta los `rev-NN.json`, comprueba el resultado y escribe `traducciones/<id>.json`.

Comprobaciones: las mismas medidas que el programa; ningún título vacío; el texto está vacío solo si el
original lo está; los mismos párrafos y viñetas («– »); y las mismas cifras (números, años, porcentajes).
Una diferencia para el proceso: se corrige y se vuelve a comprobar/unir.

Uso:
  python scripts/programas/traducir.py preparar <id> <carpeta> [<medidas por trozo, por defecto 180>]
  python scripts/programas/traducir.py comprobar <id> <carpeta> [out|rev]
  python scripts/programas/traducir.py aplicar <id> <carpeta>
  python scripts/programas/traducir.py unir <id> <carpeta> <idioma de origen>
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ELECCION = os.environ.get('ELECTION', '2026/generales')
PROGRAMAS = RAIZ / 'src' / 'data' / ELECCION / 'programas'
SALIDA = RAIZ / 'src' / 'data' / ELECCION / 'traducciones'
FECHA = os.environ.get('FECHA', '2026-11-18')


def cargar(id_programa):
    programa = json.loads((PROGRAMAS / f'{id_programa}.json').read_text(encoding='utf-8'))
    return [m for m in programa['medidas'] if not m.get('oculta')]


def preparar(id_programa, carpeta, tamano):
    medidas = cargar(id_programa)
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    trozos = [medidas[i:i + tamano] for i in range(0, len(medidas), tamano)]
    for numero, trozo in enumerate(trozos, start=1):
        datos = [{'n': m['n'], 'titulo': m['titulo'], 'texto': m['texto']} for m in trozo]
        (carpeta / f'in-{numero:02d}.json').write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(medidas)} medidas en {len(trozos)} trozos, en {carpeta}')


def cifras(texto):
    """Los números del texto, sin espacios: «0,6 %» → «0,6», «12/2023» → «12», «2023»."""
    # «1.540» y «1540» son el mismo número: se quita el punto de los millares.
    return sorted(re.sub(r'\.(?=\d{3}(?!\d))', '', n) if re.fullmatch(r'\d{1,3}(?:\.\d{3})+', n) else n
                  for n in re.findall(r'\d+(?:[.,]\d+)*', texto))


def parrafos(texto):
    return [p for p in texto.split('\n\n') if p.strip()]


def leer_trozos(carpeta, prefijo):
    archivos = sorted(Path(carpeta).glob(f'{prefijo}-*.json'))
    if not archivos:
        raise SystemExit(f'No hay archivos {prefijo}-*.json en {carpeta}')
    traducidas = {}
    for archivo in archivos:
        for item in json.loads(archivo.read_text(encoding='utf-8')):
            if item['n'] in traducidas:
                raise SystemExit(f'La medida {item["n"]} está en dos trozos')
            traducidas[item['n']] = item
    return traducidas


def validar(originales, traducidas):
    problemas = []
    faltan = sorted(set(originales) - set(traducidas))
    sobran = sorted(set(traducidas) - set(originales))
    if faltan:
        problemas.append(f'faltan {len(faltan)} medidas: {faltan[:15]}')
    if sobran:
        problemas.append(f'sobran medidas que no existen: {sobran[:15]}')
    for n, original in originales.items():
        t = traducidas.get(n)
        if not t:
            continue
        if not t.get('titulo', '').strip():
            problemas.append(f'{n}: título vacío')
        if bool(original['texto'].strip()) != bool(t.get('texto', '').strip()):
            problemas.append(f'{n}: el texto está vacío en uno de los dos')
        if len(parrafos(original['texto'])) != len(parrafos(t.get('texto', ''))):
            problemas.append(f'{n}: distinto número de párrafos o viñetas')
        a = cifras(original['titulo'] + ' ' + original['texto'])
        b = cifras(t.get('titulo', '') + ' ' + t.get('texto', ''))
        if a != b:
            problemas.append(f'{n}: cifras distintas {sorted((Counter(a) - Counter(b)).elements())} / {sorted((Counter(b) - Counter(a)).elements())}')
    if problemas:
        print(f'{len(problemas)} problemas:')
        for p in problemas[:80]:
            print(' -', p)
        raise SystemExit(1)


def comprobar(id_programa, carpeta, prefijo='out'):
    originales = {m['n']: m for m in cargar(id_programa)}
    traducidas = leer_trozos(carpeta, prefijo)
    validar(originales, traducidas)
    print(f'OK: {len(traducidas)} medidas ({prefijo}-*.json) pasan todas las comprobaciones')


def aplicar(id_programa, carpeta):
    carpeta = Path(carpeta)
    archivos_out = sorted(carpeta.glob('out-*.json'))
    if not archivos_out:
        raise SystemExit(f'No hay archivos out-*.json en {carpeta}')
    parches = {}
    archivos_parche = sorted(carpeta.glob('patch*.json'))
    if not archivos_parche:
        raise SystemExit(f'No hay archivos patch*.json en {carpeta}')
    for archivo in archivos_parche:
        for cambio in json.loads(archivo.read_text(encoding='utf-8')):
            n = int(cambio['n'])
            if n in parches:
                raise SystemExit(f'La medida {n} aparece en dos parches')
            parches[n] = cambio
    aplicados = 0
    vistos = set()
    for archivo in archivos_out:
        items = json.loads(archivo.read_text(encoding='utf-8'))
        for item in items:
            cambio = parches.get(item['n'])
            if cambio:
                if 'titulo' in cambio and cambio['titulo'] is not None:
                    item['titulo'] = cambio['titulo']
                if 'texto' in cambio and cambio['texto'] is not None:
                    item['texto'] = cambio['texto']
                aplicados += 1
                vistos.add(item['n'])
        destino = carpeta / archivo.name.replace('out-', 'rev-', 1)
        destino.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding='utf-8')
    no_encontrados = sorted(set(parches) - vistos)
    if no_encontrados:
        raise SystemExit(f'Parches para medidas inexistentes: {no_encontrados[:15]}')
    print(f'{aplicados} correcciones aplicadas desde {len(archivos_parche)} parche(s) -> {len(archivos_out)} rev-*.json')
    comprobar(id_programa, carpeta, 'rev')


def unir(id_programa, carpeta, idioma_origen):
    originales = {m['n']: m for m in cargar(id_programa)}
    # ESTADO=automatica: sin segundo modelo que revise; se unen los `out-*.json` y la ficha avisa «Sin revisar».
    estado = os.environ.get('ESTADO', 'revisada')
    traducidas = leer_trozos(carpeta, 'out' if estado == 'automatica' else 'rev')
    validar(originales, traducidas)
    SALIDA.mkdir(parents=True, exist_ok=True)
    resultado = {
        'id': id_programa,
        'idiomaOrigen': idioma_origen,
        'estado': estado,
        'fecha': FECHA,
        'medidas': {str(n): {'titulo': t['titulo'].strip(), 'texto': t.get('texto', '').strip()} for n, t in sorted(traducidas.items())},
    }
    # Títulos cortos (bloques, lemas, secciones) y citas de «Los números del programa»: <carpeta>/titulos.json.
    titulos = Path(carpeta) / 'titulos.json'
    if titulos.exists():
        extra = json.loads(titulos.read_text(encoding='utf-8'))
        for clave in ('bloques', 'lemas', 'secciones', 'citas'):
            if extra.get(clave):
                resultado[clave] = extra[clave]
    (SALIDA / f'{id_programa}.json').write_text(json.dumps(resultado, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{len(traducidas)} medidas traducidas y revisadas -> {SALIDA / (id_programa + ".json")}')


if __name__ == '__main__':
    orden = sys.argv[1] if len(sys.argv) > 1 else ''
    if orden == 'preparar' and len(sys.argv) >= 4:
        preparar(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 180)
    elif orden == 'comprobar' and len(sys.argv) >= 4:
        comprobar(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else 'out')
    elif orden == 'aplicar' and len(sys.argv) == 4:
        aplicar(sys.argv[2], sys.argv[3])
    elif orden == 'unir' and len(sys.argv) == 5:
        unir(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        raise SystemExit(__doc__)
