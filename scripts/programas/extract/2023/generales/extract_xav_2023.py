"""Extrae el programa de Por Ávila (XAV) para las Cortes Generales del 23 de julio de 2023.

El PDF (20 páginas, Word) numera sus 59 medidas y las reparte en 12 bloques:
- Páginas 1 a 5: portada, índice (páginas 2 y 3, con los mismos títulos que el cuerpo), presentación y preguntas.
- Desde la página 6: bloque (romano en MyriadPro-Bold de 12 puntos en x=103 y título en x=139), medida (número
  «N.» en MyriadPro-Bold de 11 en x=85 y título en x=103) y texto en MyriadPro-Regular de 11.
- Los números de página («N», Bold de 10,1 en x=554) y los pies en ArialMT de 10,1 van fuera.
- Un párrafo nuevo empieza cuando la separación es de más de 26 puntos.
- Una viñeta del texto (Wingdings) se escribe como «– » al principio de párrafo.

Uso: python scripts/programas/extract_xav_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402

from extract_junts import limpiar  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

PARTIDO = 'Por Ávila'
SIGLAS = 'XAV'
COMUNIDAD = 'Castilla y León'
COLOR = '#ffd100'
CLARO = '#ffed99'
PAGINAS = 20
DESDE = 6
TOTAL = 59
FUENTE = ('http://poravila.es/wp-content/uploads/2023/07/'
          'XAV_programaCortesGenerales2023actualizado3dejulio23.OK_.pdf')
PDF_PUBLICO = '/programas/xav-programa-cortes-generales-2023.pdf'

# Categoría base de cada bloque y excepciones por medida. Es una candidatura provincial: casi todo es territorial.
CATEGORIAS = {1: 'territorio', 2: 'infraestructuras', 3: 'sanidad', 4: 'educacion', 5: 'innovacion',
              6: 'identidad', 7: 'energia', 8: 'social', 9: 'rural', 10: 'empleo', 11: 'seguridad',
              12: 'territorio'}
EXCEPCIONES = {
    'infraestructuras': [4, 34, 35, 36],
    'fiscalidad': [5],
    'administracion': [6, 7, 46, 47, 48, 54],
    'empleo': [23],
    'rural': [26, 27],
    'emergencias': [30, 31, 32],
    'social': [37, 39, 56, 57, 58, 59],
    'innovacion': [40],
    'territorio': [38, 52, 53],
    'identidad': [55],
}
CIFRAS = [
    {'valor': '10.000', 'unidad': 'habitantes', 'texto': 'como máximo, en los municipios donde pide rebajar el IRPF',
     'contexto': 'menores de 10.000 habitantes'},
    {'valor': '80 %', 'unidad': 'de bonificación', 'texto': 'en el peaje para los vecinos censados en Ávila y su provincia',
     'contexto': 'bonificaciones de hasta el 80%'},
]
CIFRAS_MEDIDA: list[str] = []
PLAZOS = [
    {'plazo': 'En 2024', 'texto': 'Acabar la concesión de las autopistas AP-51, AP-6 y AP-61, en lugar de en 2029',
     'prueba': 'sea 2024, y no 2029'},
]
ORDEN_PLAZOS = ['En 2024']
DEROGA: dict[str, str] = {}


def unir(piezas):
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if re.search(r'[a-záéíóúñ]-$', resultado) and re.match(r'[a-záéíóúñ]', pieza):
            resultado = resultado[:-1] + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return limpiar(resultado)


def lineas(doc, numero):
    resultado = []
    for b in doc[numero - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans)
            if not texto.strip():
                continue
            if spans[0]['font'].startswith('Wingdings'):
                texto = '– ' + ''.join(s['text'] for s in spans[1:]).strip()
                if texto == '– ':
                    continue
            primero = spans[0]
            if primero['font'] == 'ArialMT' or (primero['size'] < 10.5 and primero['bbox'][0] > 500):
                continue
            resultado.append({'pagina': numero, 'y': l['bbox'][1], 'x': l['bbox'][0], 'texto': limpiar(texto),
                              'negrita': primero['font'].endswith('Bold') or 'Bold' in primero['font']})
    return sorted(resultado, key=lambda f: f['y'])


class Parrafos:
    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila):
        if self.ultimo is None:
            salto = False
        elif self.ultimo[0] == fila['pagina']:
            salto = fila['y'] - self.ultimo[1] > 26
        else:
            salto = self.grupos[-1][-1].rstrip().endswith(('.', ':'))
        if fila['texto'].startswith('– '):
            salto = True
        if not self.grupos or salto:
            self.grupos.append([])
        self.grupos[-1].append(fila['texto'])
        self.ultimo = (fila['pagina'], fila['y'])

    def texto(self):
        return '\n\n'.join(p for p in (unir(g) for g in self.grupos) if p)


def extraer(doc):
    bloques, puntos, punto = [], [], None
    for numero in range(DESDE, PAGINAS + 1):
        for f in lineas(doc, numero):
            texto = f['texto']
            romano = re.match(r'^([IVX]+)\.$', texto) if f['negrita'] and f['x'] < 110 else None
            if romano:
                bloques.append({'titulo': [], 'pagina': numero})
                punto = None
                continue
            if bloques and not bloques[-1]['titulo'] and f['x'] > 130 and f['negrita']:
                bloques[-1]['titulo'].append(texto)
                continue
            numerado = re.match(r'^(\d{1,2})\.\s*(.*)$', texto) if f['negrita'] and f['x'] < 110 else None
            if numerado and int(numerado[1]) == len(puntos) + 1:
                punto = {'bloque': len(bloques), 'pagina': numero, 'titulo': [numerado[2]] if numerado[2] else [],
                         'cuerpo': Parrafos(), 'y': f['y']}
                puntos.append(punto)
            elif punto is not None:
                if not punto['cuerpo'].grupos and f['negrita'] and f['y'] - punto['y'] < 20 and f['x'] > 100:
                    punto['titulo'].append(texto)
                else:
                    punto['cuerpo'].linea(f)
    return bloques, puntos


def frase_titulo(texto):
    texto = texto.strip().rstrip('.').strip()
    return texto[:1].upper() + texto[1:].lower() if texto.isupper() else texto


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    bloques_raw, puntos = extraer(doc)
    assert len(puntos) == TOTAL, f'Esperadas {TOTAL} medidas, hay {len(puntos)}'
    bloques = [{'id': i, 'titulo': frase_titulo(unir(b['titulo'])), 'lema': '', 'cita': '', 'intro': '',
                'pagina': b['pagina']} for i, b in enumerate(bloques_raw, 1)]
    secciones = [{'id': f'{i}.1', 'bloque': i, 'titulo': b['titulo'], 'tituloFrase': b['titulo'], 'intro': '',
                  'pagina': b['pagina'], 'subapartados': []} for i, b in enumerate(bloques, 1)]
    excepciones = {n: c for c, lista in EXCEPCIONES.items() for n in lista}
    medidas = []
    for n, p in enumerate(puntos, 1):
        titulo = unir(p['titulo'])
        texto = p['cuerpo'].texto()
        i = p['bloque']
        medidas.append({
            'n': n, 'bloque': i, 'seccion': f'{i}.1', 'subapartado': None, 'pagina': p['pagina'],
            'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': excepciones.get(n) or CATEGORIAS.get(i, 'territorio'),
            'colectivos': coincidencias(titulo + ' ' + texto, COLECTIVOS),
            'palancas': coincidencias(titulo + ' ' + texto, PALANCAS),
            'territorios': coincidencias(titulo + ' ' + texto, TERRITORIOS), 'cifras': [], 'plazo': None,
            'deroga': None, '_completo': titulo + '. ' + texto,
        })
    usados = {m['bloque'] for m in medidas}
    assert usados == set(range(1, len(bloques) + 1)), f'Bloques sin medidas: {set(range(1, len(bloques) + 1)) - usados}'

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CIFRAS:
        m = buscar(cifra['contexto'])
        c = frase_con(m['_completo'], cifra['contexto'])
        if c not in m['cifras']:
            m['cifras'].append(c)
        cifras.append({**cifra, 'medida': m['n']})
    for prueba in CIFRAS_MEDIDA:
        m = buscar(prueba)
        c = frase_con(m['_completo'], prueba)
        if c not in m['cifras']:
            m['cifras'].append(c)
    for plazo in PLAZOS:
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La medida {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"La medida {m['n']} no dice «derog»"
        m['deroga'] = ley
    for m in medidas:
        del m['_completo']

    return {
        'id': 'por-avila', 'partido': PARTIDO, 'siglas': SIGLAS, 'comunidad': COMUNIDAD, 'color': COLOR,
        'colorClaro': CLARO, 'vacio': False, 'programa': 'Una voz reivindicativa en el Congreso y el Senado',
        'subtitulo': 'Programa de Por Ávila para las elecciones generales de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS, 'fechaPdf': '2023-07-04',
        'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
        'observaciones': [
            'El PDF es la versión actualizada del 3 de julio de 2023. Las 59 medidas llevan la numeración del PDF.',
            'Es una candidatura provincial (Ávila): sus medidas hablan de la provincia y de sus pueblos.',
        ],
        'presentacion': {'titulo': 'Una voz reivindicativa en el Congreso y el Senado', 'texto': presentacion(doc)},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)], 'verbos': [],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }


def presentacion(doc):
    parrafos = Parrafos()
    for f in lineas(doc, 4):
        if f['texto'].startswith('UNA VOZ REIVINDICATIVA'):
            continue
        parrafos.linea(f)
    return parrafos.texto()


def main():
    args = sys.argv[1:]
    programa = construir(args[0])
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as volcado:
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    main()
