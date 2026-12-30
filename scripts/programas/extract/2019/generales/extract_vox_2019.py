"""Extrae las «100 medidas para la España viva» de VOX (generales de 2019) y completa su ficha del 28A y del 10N.

Estructura del PDF (33 páginas apaisadas, tipografía PxGrotesk, 12 pt):
- Bloque: PxGrotesk-Bold 16 pt azul. Debajo, su introducción, hasta la primera medida.
- Medida: «N.» al principio de la línea; las líneas siguientes son suyas hasta el número o el bloque siguiente. Los
  márgenes cambian entre páginas pares e impares. El número de página es blanco, 10 pt.

La primera extracción dejaba dentro de algunas medidas el número de página y la introducción del bloque siguiente:
este script vuelve a leer el texto del PDF. Conserva del programa del 28A el título corto y la categoría de cada
medida. VOX concurrió el 10 de noviembre con las mismas 100 medidas, más un resumen de su programa económico, que
no se cuenta aquí.

Uso: python scripts/extract_vox_2019.py <pdf> [--depurar <volcado.txt>]
Escribe src/data/2019/generales/programas/vox.json y src/data/repeticiones/2019/generales/programas/vox.json.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import fitz

RAIZ = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(RAIZ / 'scripts'))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

PAGINAS = 33
TOTAL_MEDIDAS = 100
TOTAL_BLOQUES = 15
FUENTE = 'https://www.voxespana.es/wp-content/uploads/2019/04/maqueta_100_medidas_2019.pdf'
NOMBRE_PDF = 'vox-100-medidas-2019.pdf'

# (valor, unidad, descripción, número de medida, prueba literal)
CIFRAS = [
    ('22 %', 'IRPF', 'tipo único fijo hasta los 60.000 euros anuales, y 30 % por encima', 39, 'Tipo único fijo del 22%'),
    ('12,5 %', 'Impuesto de Sociedades', 'tipo general: primero el 22 % y de forma paulatina el 12,5 %', 40,
     'de forma paulatina hasta el 12,5%'),
    ('4 %', 'IVA', 'para productos y fármacos infantiles y geriátricos', 41, 'Reducción del IVA al 4%'),
    ('50 %', 'menos IBI', 'como mínimo, para las familias con hijos; las numerosas quedan exentas', 44,
     'Reducción mínima del 50% en el Impuesto sobre Bienes Inmuebles'),
    ('50 €', 'cuota de autónomos', 'cuota progresiva desde esa cantidad, según los ingresos', 48,
     'cuota progresiva desde los 50 euros'),
    ('10 años', 'de permanencia', 'para que los residentes legales no paguen copago en la sanidad', 59,
     'un mínimo de 10 años de permanencia'),
    ('100 €', 'al mes por hijo', 'como mínimo, en una prestación universal para las familias españolas', 73,
     'por un mínimo de 100 euros al mes'),
    ('180 días', 'de maternidad', 'de permiso, y un año si el hijo tiene discapacidad', 78,
     'permiso por maternidad a 180 días'),
]
PLAZOS = [
    (6, 'De inmediato', 'Devolver al Estado las competencias de Educación, Sanidad, Seguridad y Justicia',
     'devolución inmediata al Estado'),
    (9, 'De inmediato', 'Derogar la Ley de Memoria Histórica', 'Derogación inmediata de la Ley de Memoria Histórica'),
    (40, 'De inmediato', 'Bajar el Impuesto de Sociedades al 22 %', 'hasta el 22% de manera inmediata'),
]
DEROGA = {
    9: 'Ley de Memoria Histórica',
    70: 'Las leyes basadas en la «perspectiva de género»',
}


def limpiar(texto):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', texto)).strip()


def filas(documento):
    for numero, pagina in enumerate(documento, start=1):
        if numero == 1:
            continue
        piezas = []
        for bloque in pagina.get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for span in linea['spans']:
                    if span['text'].strip() and span['color'] != 0xFFFFFF:
                        piezas.append(span)
        piezas.sort(key=lambda s: s['origin'][1])
        grupos = []
        for pieza in piezas:
            if grupos and abs(grupos[-1][0]['origin'][1] - pieza['origin'][1]) < 4:
                grupos[-1].append(pieza)
            else:
                grupos.append([pieza])
        for grupo in grupos:
            grupo.sort(key=lambda s: s['bbox'][0])
            texto = ''
            for anterior, span in zip([None] + grupo[:-1], grupo):
                if anterior and span['bbox'][0] - anterior['bbox'][2] > 1.5:
                    texto += ' '
                texto += span['text']
            yield numero, grupo[0], limpiar(texto)


def extraer(pdf):
    documento = fitz.open(pdf)
    if len(documento) != PAGINAS:
        raise ValueError(f'Se esperaban {PAGINAS} páginas; el PDF tiene {len(documento)}')
    bloques, medidas = [], {}
    actual = None
    titulo_abierto = False
    for pagina, span, texto in filas(documento):
        tam = round(span['size'])
        if tam == 16 and 'Bold' in span['font']:
            if titulo_abierto:
                bloques[-1]['titulo'] += f' {texto}'
            else:
                bloques.append({'titulo': texto, 'intro': [], 'pagina': pagina})
            actual, titulo_abierto = None, True
            continue
        titulo_abierto = False
        if tam != 12 or not bloques:
            continue
        numero = re.match(r'^(\d{1,3})\.\s+(.*)$', texto)
        if numero and int(numero.group(1)) == len(medidas) + 1:
            actual = int(numero.group(1))
            medidas[actual] = {'pagina': pagina, 'bloque': len(bloques), 'lineas': [numero.group(2)]}
        elif actual is not None:
            medidas[actual]['lineas'].append(texto)
        else:
            bloques[-1]['intro'].append(texto)
    if len(medidas) != TOTAL_MEDIDAS or len(bloques) != TOTAL_BLOQUES:
        raise ValueError(f'Se esperaban {TOTAL_MEDIDAS} medidas y {TOTAL_BLOQUES} bloques; '
                         f'hay {len(medidas)} y {len(bloques)}')
    return documento, bloques, medidas


def main():
    pdf = Path(sys.argv[1])
    documento, bloques, leidas = extraer(pdf)
    ruta = RAIZ / 'src/data/2019/generales/programas/vox.json'
    base = json.loads(ruta.read_text(encoding='utf-8'))
    for bloque, leido in zip(base['bloques'], bloques):
        bloque['intro'] = limpiar(' '.join(leido['intro']))
    for medida in base['medidas']:
        leida = leidas[medida['n']]
        if leida['bloque'] != medida['bloque']:
            raise ValueError(f"La medida {medida['n']} cambia de bloque")
        medida['pagina'] = leida['pagina']
        medida['texto'] = limpiar(' '.join(leida['lineas']))
        completo = medida['texto']
        medida['colectivos'] = coincidencias(completo, COLECTIVOS)
        medida['palancas'] = coincidencias(completo, PALANCAS)
        medida['territorios'] = coincidencias(completo, TERRITORIOS)
        medida['cifras'], medida['plazo'] = [], None
        medida['deroga'] = DEROGA.get(medida['n'])
        if medida['deroga'] and not re.search('derog', completo, re.I):
            raise ValueError(f"La medida {medida['n']} no dice «derogar»")
    por_n = {m['n']: m for m in base['medidas']}
    base['cifras'] = []
    for valor, unidad, descripcion, n, prueba in CIFRAS:
        if prueba not in por_n[n]['texto']:
            raise ValueError(f'La cifra «{valor}» no aparece en la medida {n}: «{prueba}»')
        base['cifras'].append({'valor': valor, 'unidad': unidad, 'texto': descripcion, 'contexto': prueba, 'medida': n})
        entera = frase_con(por_n[n]['texto'], prueba)
        if entera not in por_n[n]['cifras']:
            por_n[n]['cifras'].append(entera)
    base['plazos'] = []
    for n, plazo, descripcion, prueba in PLAZOS:
        if prueba not in por_n[n]['texto']:
            raise ValueError(f'El plazo «{plazo}» no aparece en la medida {n}: «{prueba}»')
        por_n[n]['plazo'] = plazo
        base['plazos'].append({'plazo': plazo, 'texto': descripcion, 'medida': n})
    base.update({
        'vacio': False, 'ordenPlazos': ['De inmediato'],
        'paginas': len(documento), 'programa': '100 medidas para la España viva', 'fuentePdf': FUENTE,
        'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
    })
    # El PDF no trae fecha en sus metadatos: la ficha la omite.
    base.pop('fechaPdf', None)
    escribir(ruta, base)

    ruta10 = RAIZ / 'src/data/repeticiones/2019/generales/programas/vox.json'
    vacio = json.loads(ruta10.read_text(encoding='utf-8'))
    destino = RAIZ / 'public/repeticiones/2019/generales/programas' / NOMBRE_PDF
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(pdf, destino)
    diez = dict(base)
    for clave in ('partido', 'color', 'colorClaro', 'resultados'):
        if clave in vacio:
            diez[clave] = vacio[clave]
    diez.update({
        'subtitulo': 'Elecciones generales del 10 de noviembre de 2019',
        'elecciones': 'Elecciones generales · 10 de noviembre de 2019',
        'pdf': f'/programas/{NOMBRE_PDF}',
        'observaciones': base['observaciones'] + [
            'VOX concurrió el 10 de noviembre con las mismas 100 medidas del 28 de abril: el documento es el de abril. '
            'Para el 10N publicó además un resumen de su programa económico, que no se cuenta aquí.',
        ],
    })
    escribir(ruta10, diez)
    if '--depurar' in sys.argv:
        with open(sys.argv[sys.argv.index('--depurar') + 1], 'w', encoding='utf-8') as archivo:
            for m in base['medidas']:
                archivo.write(f"{m['n']} p.{m['pagina']} {m['categoria']} | {m['texto']}\n")
    print('medidas', len(base['medidas']), 'cifras', len(base['cifras']), 'plazos', len(base['plazos']))


def escribir(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
