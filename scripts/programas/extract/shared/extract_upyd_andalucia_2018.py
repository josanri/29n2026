"""Extrae las propuestas de UPyD para las elecciones al Parlamento de Andalucía de 2018 (7 páginas).

El PDF es una impresión web de Chrome con fuentes Type3 sin tabla ToUnicode; se lee mediante OCR de Windows
(`scripts/programas/ocr_pages.ps1` sobre PNGs a 200 DPI en `--ocr <carpeta>` o renderizado temporal).
- Secciones: Regeneración de la política, Administración pública, Economía y empleo, Educación, Sanidad y Políticas sociales.
- El aviso de cookies tapa parcialmente algunas líneas al pie de las páginas 1, 3, 4 y 5 (incluido el punto 3 de Administración pública).

Uso: python scripts/programas/extract_upyd_andalucia_2018.py <pdf> <salida.json> [--ocr <carpeta>] [--depurar <volcado.txt>]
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
import subprocess
import sys
import tempfile
from pathlib import Path

import fitz
from prog_lib import ejecutar

SECTIONS = [
    ('Regeneración de la política', 'democracia'),
    ('Administración pública', 'administracion'),
    ('Economía y empleo', 'empleo'),
    ('Educación', 'educacion'),
    ('Sanidad', 'sanidad'),
    ('Políticas sociales', 'social'),
]

CORRECTIONS = [
    ('1 . ', '1. '),
    ('1 1 . ', '11. '),
    ('interiory', 'interior y'),
    ('cnoperativas', 'cooperativas'),
    ('oductores,', 'productores,'),
    ('aum on aprovechado', 'aun no aprovechado'),
    ('Fspecial atención', 'Especial atención'),
    ('Igtbfobia', 'lgtbfobia'),
    ('mínimo,cuyo', 'mínimo, cuyo'),
    ('sociales.Este', 'sociales. Este'),
    ('la tasa e impuestos', 'las tasas e impuestos'),
    ('Está partida', 'Esta partida'),
    ('que que los centros', 'que los centros'),
    ('conciliación lahnral de nadres Fnmentn de la escnlaridad de colectivnq cnn altas taqas de ahqentiqrna cnrna inmigrantes de',
     'conciliación laboral de sus padres. Fomento de la escolaridad de colectivos con altas tasas de absentismo, como inmigrantes de'),
]


def load_ocr_lines(doc, ocr_dir: Path):
    if not ocr_dir.exists() or not any(ocr_dir.glob('*.json')):
        ocr_dir.mkdir(parents=True, exist_ok=True)
        for i, pg in enumerate(doc, 1):
            pg.get_pixmap(dpi=200).save(ocr_dir / f'p{i:03d}.png')
        ps1 = Path(__file__).resolve().parent / 'ocr_pages.ps1'
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(ps1), str(ocr_dir)], check=True)
    pages = {}
    for p in range(1, len(doc) + 1):
        lines = json.loads((ocr_dir / f'p{p:03d}.json').read_text(encoding='utf-8'))
        pages[p] = sorted(lines, key=lambda r: (r['y0'], r['x0']))
    return pages


def clean_ocr_line(t: str) -> str:
    for bad, good in CORRECTIONS:
        t = t.replace(bad, good)
    return re.sub(r'\s+', ' ', t).strip()


def make_parser(ocr_dir: Path):
    def parse(doc):
        ocr_pages = load_ocr_lines(doc, ocr_dir)
        apartados = []
        puntos = []
        actual = None

        def add_block(idx, pag):
            nonlocal actual
            apartados.append({'titulo': SECTIONS[idx][0], 'pagina': pag})
            actual = None

        for pag in range(1, 7):
            for l in ocr_pages[pag]:
                if l['y0'] < 85 or l['y0'] > 1435:
                    continue
                t = clean_ocr_line(l['t'])
                if not t or t in ('UPYD', 'Aviso de cookies', 'plugin cookies', 'Buscar', 'ACEPTAR'):
                    continue
                if t == 'Programa elecciones Andalucía':
                    continue
                # Títulos de bloque (incluidos los parcialmente tapados por la pestaña de cookies)
                if t == 'Regeneración de la política':
                    add_block(0, pag)
                    continue
                if t == 'Administración pública':
                    add_block(1, pag)
                    continue
                if t == 'Economía y empleo':
                    add_block(2, pag)
                    continue
                if t in ('-ducación', '_ducación', 'Educación'):
                    add_block(3, pag)
                    continue
                if t in ('-anidad', '_anidad', 'Sanidad'):
                    add_block(4, pag)
                    continue
                # Políticas sociales empieza justo arriba de p6 (su título quedó tapado al pie de p5)
                if pag == 6 and len(apartados) == 5:
                    add_block(5, pag)

                # Corrección para el punto 4 de Políticas sociales (el «4.» quedó tapado por «Aviso de cookies»)
                if pag == 6 and t.startswith('Mejora de los procedimientos de primer contacto'):
                    t = '4. ' + t

                m = re.match(r'^(\d{1,2})\.\s+(.*)$', t)
                if m and apartados:
                    actual = {'apartado': len(apartados), 'pagina': pag, 'piezas': [m.group(2).strip()]}
                    puntos.append(actual)
                elif actual is not None:
                    if pag == 2 and l['x0'] >= 325 and actual['apartado'] == 2:
                        actual['piezas'].append('• ' + t)
                    else:
                        actual['piezas'].append(t)
        return apartados, puntos
    return parse


CFG = {
    'id': 'upyd', 'partido': 'Unión Progreso y Democracia', 'siglas': 'UPyD',
    'comunidad': 'Andalucía', 'color': '#e11d74', 'claro': '#fbcfe8',
    'programa': 'Programa elecciones Andalucía 2018',
    'subtitulo': 'Programa de Unión Progreso y Democracia (UPyD) para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
    'pdf': '/programas/upyd-programa-andalucia-2018.pdf', 'paginas': 7, 'fecha': '2018-12-01',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/Andalucia/2018/UPyD.pdf',
    'fuenteNoOficial': True,
    'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Programa elecciones Andalucía',
    'observaciones': [
        'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, como impresión web de la página del partido.',
        'El aviso de cookies tapa parcialmente algunas líneas al pie de página (como el punto 3 de Administración pública).',
        'Cada punto numerado dentro de cada área temática cuenta como una medida.',
    ],
    'categorias': {i: cat for i, (_, cat) in enumerate(SECTIONS, 1)},
    'excepciones': {
        'democracia': [1, 2, 3, 4, 5],
        'administracion': [6, 7, 8],
        'innovacion': [10, 11, 16, 19],
        'rural': [13],
        'energia': [14, 20],
        'identidad': [17],
        'familia': [27, 48],
        'vivienda': [44],
        'inmigracion': [47],
        'seguridad': [46],
    },
    'cifras': [
        {'valor': '9', 'unidad': 'consejerías', 'texto': 'reducción del número de consejerías de 13 a 9',
         'contexto': 'Reducción del número de consejerías de 13 a 9'},
        {'valor': '0-3', 'unidad': 'años escolarización gratuita',
         'texto': 'escolarización gratuita de 0 a 3 años',
         'contexto': 'Escolarización gratuita de 0 a 3 años'},
    ],
    'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae mediante OCR del PDF de UPyD para Andalucía 2018 ({pdf}), copia impresa de su web. '
        'Cada área es un bloque y cada punto numerado visible es una medida ({n} en total); el título es su primera frase. '
        'La categoría parte del área y se ajusta por tema. Los colectivos, las palancas y los territorios se detectan '
        'con palabras clave. El número de página es el del PDF.')

if __name__ == '__main__':
    args = sys.argv[1:]
    if '--ocr' in args:
        idx = args.index('--ocr')
        ocr_path = Path(args[idx + 1])
        clean_args = args[:idx] + args[idx + 2:]
    else:
        ocr_path = Path(tempfile.mkdtemp(prefix='upyd_ocr_'))
        clean_args = args
    ejecutar(CFG, make_parser(ocr_path), argv=clean_args)
    salida = clean_args[1]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
