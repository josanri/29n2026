"""Extrae el Programa Marco Municipal 2023 del PSOE (28M 2023, 90 páginas).

Maquetación del PDF (Word / Acrobat PDFMaker, tipografía Calibri):
- Páginas 4 a 6: presentación «I. El tiempo de los gobiernos locales. Los ayuntamientos de la gente».
- Páginas 7 a 90: siete ejes («II. Municipios sostenibles» a «VIII. Municipios seguros») y un anexo
  («Anexo Diputaciones, Cabildos y Consejos Insulares»), divididos en apartados temáticos (`Calibri-Bold` 13,9 pt)
  con 550 medidas numeradas correlativamente del 1 al 550 (`N.` en x ≈ 78 y cuerpo en x ≈ 106).
- Cabeceras («PROGRAMA MARCO MUNICIPAL 2023», y < 70) y pies de página (`/N`, y > 760) se omiten.

Uso: python scripts/programas/extract_psoe_municipales_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

TOTAL = 550

CAT_POR_TITULO = [
    (r'hacer ciudad|espacios verdes|recreaci', 'vivienda'),
    (r'agua|econom[ií]a circular|sostenibilidad', 'energia'),
    (r'transportes|movilidad|seguridad vial', 'infraestructuras'),
    (r'vivienda', 'vivienda'),
    (r'empleo|emprendimiento|comercio|turismo', 'empleo'),
    (r'patrimonio|cultura|memoria|deporte', 'identidad'),
    (r'despoblaci|mundo rural', 'rural'),
    (r'bienestar|soledad|mayores|diversidad|igualdad|corresponsables', 'social'),
    (r'familias|infancia|juventud|coeducaci', 'familia'),
    (r'educaci', 'educacion'),
    (r'migraciones', 'inmigracion'),
    (r'cooperaci[oó]n internacional', 'exterior'),
    (r'violencia de g[eé]nero|explotaci[oó]n sexual|seguridad ciudadana', 'seguridad'),
    (r'saludables', 'sanidad'),
    (r'gesti[oó]n inteligente|smart', 'innovacion'),
    (r'transparencia|gobierno abierto', 'democracia'),
    (r'emergencias', 'emergencias'),
    (r'diputaciones|cabildos', 'territorio'),
]


def categoria_titulo(titulo):
    low = titulo.lower()
    for pat, cat in CAT_POR_TITULO:
        if re.search(pat, low):
            return cat
    return 'democracia'


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\xad', '').strip()
            if not txt or l['bbox'][1] < 70 or l['bbox'][1] > 760:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], txt))
    raw.sort(key=lambda r: r[0])
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 3.5:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    filas = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        filas.append({
            'y': g[0][0], 'x': g[0][1], 'tamano': g[0][2], 'color': g[0][3],
            'fuente': g[0][4], 'texto': ' '.join(r[5] for r in g),
        })
    return filas


def presentacion(doc):
    piezas = []
    for numero in (4, 5, 6):
        for f in filas_pag(doc[numero - 1]):
            if f['tamano'] == 12.0 and f['color'] == 0x0:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    candidatos, puntos = [], []
    actual = None
    for numero in range(7, len(doc) + 1):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            es_bold = 'Bold' in f['fuente']
            if f['tamano'] == 13.9 and (es_bold or f['color'] == 0xff0000):
                titulo = re.sub(r'^[IVX]+\.\s*', '', t).rstrip('.')
                if candidatos and candidatos[-1]['pagina'] == numero and not any(p['cand'] == len(candidatos) - 1 for p in puntos) and f['y'] - candidatos[-1]['y'] < 25:
                    candidatos[-1]['titulo'] += ' ' + titulo
                    candidatos[-1]['y'] = f['y']
                else:
                    candidatos.append({'titulo': titulo, 'pagina': numero, 'y': f['y']})
                actual = None
                continue
            if f['tamano'] == 16.1 and f['color'] == 0xff0000:
                actual = None
                continue
            if f['tamano'] in (11.0, 12.0) and f['color'] in (0x0, 0x231f20):
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m and f['x'] < 90:
                    actual = {'cand': len(candidatos) - 1, 'pagina': numero, 'piezas': [m.group(2)]}
                    puntos.append(actual)
                elif actual is not None and f['x'] >= 95:
                    actual['piezas'].append(t)

    # Descartar encabezados contenedores sin medidas directas
    usados = sorted({p['cand'] for p in puntos})
    mapa = {old: idx for idx, old in enumerate(usados, 1)}
    apartados = [{'titulo': candidatos[i]['titulo'], 'pagina': candidatos[i]['pagina']} for i in usados]
    for idx, ap in enumerate(apartados, 1):
        CFG['categorias'][idx] = categoria_titulo(ap['titulo'])
    for p in puntos:
        p['apartado'] = mapa[p.pop('cand')]
    return apartados, puntos


CFG = {
    'id': 'psoe', 'partido': 'Partido Socialista Obrero Español', 'siglas': 'PSOE',
    'color': '#e30613', 'claro': '#f7b4b8',
    'programa': 'Programa Marco Municipal 2023',
    'subtitulo': 'Programa marco municipal del PSOE para las elecciones del 28 de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/psoe-programa-marco-municipal-2023.pdf', 'paginas': 90, 'fecha': '2023-04-15',
    'fuente': 'https://www.psoe.es/media-content/2023/04/PROGRAMA-MARCO-MUNICIPAL-2023.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'El tiempo de los gobiernos locales',
    'retoques_titulos': {'agua': 'Agua', 'smart cities': 'Smart Cities'},
    'observaciones': [
        'Programa marco estatal del PSOE para las elecciones municipales del 28 de mayo de 2023 (cada candidatura municipal publicó además su programa local).',
        'Recoge las 550 medidas numeradas correlativamente del 1 al 550 a lo largo de sus apartados temáticos y el anexo de diputaciones, cabildos y consejos insulares.',
    ],
    'categorias': {},
    'excepciones': {},
    'cifras': [
        {'valor': '100 litros', 'unidad': 'agua/hab/día',
         'texto': 'garantizar un mínimo vital hídrico de 100 litros al día por habitante con gestión preferentemente municipal',
         'contexto': 'mínimo vital hídrico para toda la ciudadanía de 100 litros'},
        {'valor': '15 minutos', 'unidad': 'ciudad próxima',
         'texto': 'modelo de ciudad de los 15 minutos a pie o en bicicleta hasta cualquier servicio básico',
         'contexto': 'no tenga que desplazarse más de un cuarto de hora'},
        {'valor': '0 emisiones', 'unidad': 'flota municipal',
         'texto': 'ningún municipio socialista adquirirá para su flota de transporte público vehículos con combustibles fósiles',
         'contexto': 'deberá dar como resultado las cero emisiones'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
