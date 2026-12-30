"""Extrae el programa electoral de CC-PNC para el Cabildo de Lanzarote y La Graciosa de 2019 (30 páginas).

Maquetación del PDF (Adobe Illustrator):
- Páginas 1-11: portada, introducción y ejes generales («El Plan de Futuro»).
- Páginas 12-28: 20 áreas temáticas encabezadas en `Univers-Bold 12 pt` (`Empleo` a `Planes insulares de cooperación municipal`).
- Cada propuesta está marcada con el símbolo `§` seguido del texto en `Univers 12 pt`.
- La cabecera repetida («Programa electoral CC-PNC, Lanzarote y La Graciosa») y la nota final (pág. 28) se omiten.

Uso: python scripts/programas/extract_cc_pnc_lanzarote_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir

SKIP_BOLD = (
    'Dimensión económica',
    'Dimensión ambiental',
    'Ambiente + Residuos',
    'Dimensión cultural',
    'NOTA FINAL:',
    'algunos proyectos del pasado',
    'su ejecución.',
)

CAT_MAP = {
    'Empleo': 'empleo',
    'Bienestar Social': 'social',
    'Educación': 'educacion',
    'Participación ciudadana': 'democracia',
    'Seguridad y Emergencias': 'seguridad',
    'Turismo': 'innovacion',
    'Centros de Arte': 'identidad',
    'Energía': 'energia',
    'Aguas': 'infraestructuras',
    'Pesca': 'rural',
    'Paisaje': 'territorio',
    'Agricultura': 'rural',
    'Medio Ambiente': 'energia',
    'Residuos': 'energia',
    'Movilidad y Transportes': 'infraestructuras',
    'Cultura': 'identidad',
    'Deportes': 'identidad',
    'Patrimonio Histórico': 'identidad',
    'Arrecife': 'infraestructuras',
    'Planes insulares': 'administracion',
}


def cat_para(titulo):
    for k, v in CAT_MAP.items():
        if titulo.startswith(k):
            return v
    return 'administracion'


def parse(doc):
    apartados = []
    puntos = []
    cur_ap = 0
    cur = None

    def flush():
        nonlocal cur
        if cur and cur_ap > 0:
            completo = unir(cur['piezas'])
            if len(completo) >= 15:
                puntos.append({
                    'apartado': cur_ap,
                    'pagina': cur['pagina'],
                    'piezas': cur['piezas'],
                })
        cur = None

    for pno in range(12, min(29, len(doc) + 1)):
        page = doc[pno - 1]
        raw = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 < 50 or y0 > 800:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                bold = any('Bold' in s['font'] for s in spans)
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt or 'Programa electoral CC-PNC' in txt:
                    continue
                raw.append((y0, x0, sz, bold, txt))

        raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        lines = []
        i = 0
        while i < len(raw):
            y0, x0, sz, bold, txt = raw[i]
            if txt == '§' and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 6.0:
                ny0, nx0, nsz, nbold, ntxt = raw[i + 1]
                lines.append((y0, nx0, nsz, False, True, ntxt))
                i += 2
            elif txt.startswith('§ '):
                lines.append((y0, x0, sz, False, True, txt[2:].strip()))
                i += 1
            elif txt == '§':
                i += 1
            else:
                lines.append((y0, x0, sz, bold, False, txt))
                i += 1

        for y0, x0, sz, bold, is_bullet, txt in lines:
            if bold and not is_bullet:
                if txt.startswith('NOTA FINAL:'):
                    flush()
                    cur_ap = 0
                    break
                if any(txt.startswith(s) for s in SKIP_BOLD):
                    flush()
                    continue
                flush()
                apartados.append({'titulo': txt, 'pagina': pno})
                cur_ap = len(apartados)
                continue

            if cur_ap == 0:
                continue

            if is_bullet:
                flush()
                cur = {'pagina': pno, 'piezas': [txt]}
            elif cur is not None:
                cur['piezas'].append(txt)

    flush()
    used = sorted({p['apartado'] for p in puntos})
    mapping = {old: new for new, old in enumerate(used, 1)}
    apartados_f = [apartados[old - 1] for old in used]
    for p in puntos:
        p['apartado'] = mapping[p['apartado']]
    CFG['categorias'] = {i: cat_para(a['titulo']) for i, a in enumerate(apartados_f, 1)}
    return apartados_f, puntos


CFG = {
    'id': 'cc-pnc-lanzarote',
    'partido': 'Coalición Canaria – PNC (Cabildo de Lanzarote y La Graciosa)',
    'siglas': 'CC-PNC',
    'color': '#ffd200',
    'claro': '#fff4b8',
    'comunidad': 'Canarias',
    'programa': 'Programa electoral · Lanzarote y La Graciosa',
    'subtitulo': 'Cabildo Insular de Lanzarote 2019 (26M)',
    'elecciones': 'Elecciones municipales e insulares (26 de mayo de 2019)',
    'pdf': '/2019/municipales/programas/cc-pnc-lanzarote-2019.pdf',
    'fuente': 'https://coalicioncanaria.org/wp-content/uploads/2019/05/ProgramaCC_Cabildo_2.0.pdf',
    'paginas': 30,
    'fecha': '2019-05-16',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa electoral de Coalición Canaria – Partido Nacionalista Canario para el Cabildo de Lanzarote y La Graciosa en las elecciones del 26 de mayo de 2019 (30 páginas).',
        'Cada punto marcado con «§» en las 20 áreas temáticas (páginas 12 a 28) cuenta como una propuesta; la introducción y los ejes generales (páginas 3 a 11) no se cuentan.',
    ],
    'categorias': {},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '5 M€',
            'unidad': 'hidráulica',
            'texto': 'Encauzamiento y acondicionamiento de barrancos con ficha financiera superior a 5 millones de euros',
            'contexto': 'ficha financiera superior a 5 millones de euros',
        },
        {
            'valor': '2 M€',
            'unidad': 'La Graciosa',
            'texto': 'Conexión de la acometida de agua de La Graciosa con 2 millones de euros',
            'contexto': 'acometida de La Graciosa con 2 millones de euros',
        },
    ],
    'plazos': [
        {
            'plazo': '2019',
            'texto': 'Adjudicación de la planta fotovoltaica de la Balsa de Maneje para bombeo sostenible de agua',
            'prueba': 'Adjudicación en 2019 de la gran planta fotovoltaica',
        },
    ],
    'orden_plazos': ['2019'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial de CC-PNC para el Cabildo de Lanzarote y La Graciosa de 2019 ({pdf}). '
    'Las 20 áreas temáticas (páginas 12 a 28) forman los bloques y cada punto con viñeta «§» cuenta como una propuesta ({n} en total); '
    'la introducción (páginas 3 a 11) y la nota final (página 28) no se cuentan. '
    'La categoría es la del bloque. El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
