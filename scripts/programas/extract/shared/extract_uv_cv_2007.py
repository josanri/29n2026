"""Extrae las 218 propuestas del programa autonómico de Unió Valenciana (UV) de 2007 (52 páginas).

Maquetación del PDF:
- Páginas 1-5: presentación del proyecto e índice (con marca de agua superpuesta en fuente `TTE19245A8t00`).
- Páginas 6-50: 7 bloques temáticos (`Bienestar social`, `Patrimonio cultural valenciano`, `Seguridad ciudadana`, `Educación`, `Deporte`, `Juventud`, `Sanidad`; págs. 51-52 contienen un apéndice vacío/error PostScript).
- Cada propuesta es una viñeta `•` (fuente `Symbol`) sangrada (`x ≈ 103` o `x ≈ 121`). Los párrafos de análisis en prosa normal (`x = 85.1` tras sangría inicial `x = 120.5`) no se cuentan.

Uso: python scripts/programas/extract_uv_cv_2007.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from extract_junts import limpiar, titulo_y_texto  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402
from prog_lib import unir  # noqa: E402
import fitz  # noqa: E402

BLOCKS = [
    (1, 'Bienestar social', 6, 'social'),
    (2, 'Patrimonio cultural valenciano', 16, 'identidad'),
    (3, 'Seguridad ciudadana', 26, 'seguridad'),
    (4, 'Educación', 30, 'educacion'),
    (5, 'Deporte', 40, 'identidad'),
    (6, 'Juventud', 42, 'social'),
    (7, 'Sanidad', 49, 'sanidad'),
]


def spans_text(spans):
    out = ''
    prev = None
    for s in spans:
        piece = s['text']
        gap = s['bbox'][0] - prev['bbox'][2] if prev else 0
        if (out and not out.endswith((' ', '\t')) and not piece.startswith((' ', '\t'))
                and gap > 0.14 * s['size'] and not re.match(r'^[,.;:)]', piece)):
            out += ' '
        out += piece
        prev = s
    return out.replace('\xa0', ' ').strip()


def extract(pdf_path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 52

    bloques = [
        {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag}
        for bid, tit, pag, _ in BLOCKS
    ]
    cat_by_block = {bid: cat for bid, _, _, cat in BLOCKS}

    def block_of(pno):
        bid = 1
        for b_id, _, start_p, _ in BLOCKS:
            if pno >= start_p:
                bid = b_id
        return bid

    secciones = [
        {
            'id': f'{bid}.1', 'bloque': bid, 'titulo': tit, 'tituloFrase': tit,
            'intro': '', 'pagina': pag, 'subapartados': [],
        }
        for bid, tit, pag, _ in BLOCKS
    ]

    medidas = []
    cur_m = None
    cur_bullet_x = None

    def flush_m():
        nonlocal cur_m, cur_bullet_x
        if cur_m is None:
            return
        completo = unir(cur_m['piezas']).rstrip(' ,;')
        if not completo:
            cur_m = None
            cur_bullet_x = None
            return
        if not completo.endswith('.'):
            completo += '.'
        completo = completo[0].upper() + completo[1:]
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = sigue
        bid = cur_m['bloque']
        medidas.append({
            'n': len(medidas) + 1,
            'bloque': bid,
            'seccion': f'{bid}.1',
            'subapartado': None,
            'pagina': cur_m['pagina'],
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': cat_by_block[bid],
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
            '_completo': completo,
        })
        cur_m = None
        cur_bullet_x = None

    for pno in range(6, 51):
        page = doc[pno - 1]
        bid = block_of(pno)
        rows = []
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip() and 'TTE' not in s['font']]
                if not spans:
                    continue
                x0, y0 = l['bbox'][0], l['bbox'][1]
                t = spans_text(spans)
                if not t or t == 'PROGRAMA AUTONÓMICO 2007' or re.fullmatch(r'\d{1,2}', t):
                    continue
                rows.append((y0, x0, spans[0]['font'], spans[0]['size'], t))

        rows.sort(key=lambda r: (r[0], r[1]))
        lines = []
        for r in rows:
            if lines and abs(lines[-1][0][0] - r[0]) < 3.5:
                lines[-1].append(r)
            else:
                lines.append([r])
        merged = []
        for grp in lines:
            grp.sort(key=lambda r: r[1])
            y0, x0, fn, sz, _ = grp[0]
            t = ' '.join(r[4] for r in grp)
            merged.append((y0, x0, fn, sz, t))

        for y0, x0, fn, sz, t in merged:
            if t.startswith('•'):
                flush_m()
                cur_bullet_x = x0
                rest = t[1:].strip()
                cur_m = {'bloque': bid, 'pagina': pno, 'piezas': [rest] if rest else []}
                continue

            if sz >= 13.5 or 'Bold' in fn:
                flush_m()
                continue

            if cur_m is not None:
                if not cur_m['piezas']:
                    cur_m['piezas'].append(t)
                    continue
                # Si la línea vuelve al margen de prosa normal (x ≈ 85.1) o sangría de párrafo nuevo (x ≈ 120.5 cuando bullet estaba en 85.1), cerrar
                if x0 < cur_bullet_x + 5:
                    flush_m()
                elif cur_bullet_x < 92 and abs(x0 - 120.5) < 3.0:
                    flush_m()
                else:
                    cur_m['piezas'].append(t)

    flush_m()

    # Refinar categorías por contenido en bloques transversales (Bienestar, Juventud)
    for m in medidas:
        full = m['_completo'].lower()
        if m['bloque'] == 1:
            if any(w in full for w in ('violencia', 'maltrato', 'malos tratos', 'agresor', 'orden de alejamiento')):
                m['categoria'] = 'seguridad'
            elif any(w in full for w in ('inmigrante', 'extranjero', 'extranjería', 'asilo')):
                m['categoria'] = 'inmigracion'
            elif any(w in full for w in ('conciliación', 'guardería', 'natalidad', 'familia', 'maternidad', 'paternidad')):
                m['categoria'] = 'familia'
            elif any(w in full for w in ('vivienda', 'alquiler', 'sin techo')):
                m['categoria'] = 'vivienda'
            elif any(w in full for w in ('empleo', 'contratación', 'formación profesional', 'laboral', 'salario')):
                m['categoria'] = 'empleo'
        elif m['bloque'] == 6:
            if 'vivienda' in full or 'alquiler' in full:
                m['categoria'] = 'vivienda'
            elif any(w in full for w in ('empleo', 'laboral', 'trabajo', 'becas de formación', 'contrato')):
                m['categoria'] = 'empleo'
            elif any(w in full for w in ('medio ambiente', 'reciclaje', 'energía', 'ecológic')):
                m['categoria'] = 'energia'
            elif any(w in full for w in ('drog', 'salud', 'tabaco', 'alcohol', 'sexual')):
                m['categoria'] = 'sanidad'
            elif any(w in full for w in ('ocio', 'cultura', 'museo', 'teatro')):
                m['categoria'] = 'identidad'
            elif any(w in full for w in ('participación', 'consejo', 'asociacionismo')):
                m['categoria'] = 'democracia'

    # Extraer cifras
    cifras = []
    for valor, unidad, texto, contexto in [
        ('10.000', 'habitantes', 'Reducir a 10.000 habitantes el máximo por zona básica de salud', '10.000 habitantes'),
        ('1.500', 'pacientes', 'Un médico o pediatra por cada 1.500 pacientes', '1.500 pacientes'),
        ('24', 'horas', 'Servicio de urgencias 24 horas en todo CAP', 'urgencia 24 horas'),
        ('20.000', 'habitantes', 'Competencias policiales en municipios de más de 20.000 habitantes', '20.000 habitantes'),
    ]:
        hits = [m for m in medidas if contexto in m['_completo']]
        if len(hits) == 1:
            m = hits[0]
            m['cifras'].append(frase_con(m['_completo'], contexto))
            cifras.append({'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': contexto, 'medida': m['n']})

    for m in medidas:
        del m['_completo']

    pres = (
        'Un proyecto necesario, pensado por y para la Comunidad Valenciana, al servicio de los hombres y mujeres '
        'de la Comunidad Valenciana, que apuesta por la innovación, la competitividad y el desarrollo sostenible.'
    )

    programa = {
        'id': 'uv',
        'partido': 'Unió Valenciana',
        'siglas': 'UV',
        'comunidad': 'Comunitat Valenciana',
        'color': '#1d4ed8',
        'colorClaro': '#bfdbfe',
        'vacio': False,
        'programa': 'Programa Autonómico 2007',
        'subtitulo': 'Programa de Unió Valenciana para las elecciones a las Corts Valencianes del 27 de mayo de 2007',
        'elecciones': 'Elecciones a las Corts Valencianes · 27 de mayo de 2007',
        'pdf': '/2007/autonomicas/comunitat-valenciana/programas/uv-corts-2007.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/uv2007.pdf',
        'paginas': 52,
        'fechaPdf': '2007-02-23',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'Documento oficial de Unió Valenciana para las elecciones autonómicas de 2007 (52 páginas), archivado por la Biblioteca de la Generalitat Valenciana.',
            'Recoge las 218 propuestas formuladas en viñetas dentro de los 7 bloques temáticos (páginas 6 a 50); la presentación inicial y los párrafos de análisis en prosa no se cuentan.',
        ],
        'presentacion': {'titulo': 'Un proyecto necesario', 'texto': pres},
        'cifras': cifras,
        'plazos': [],
        'ordenPlazos': [],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }
    programa['notaMetodo'] = (
        f"El texto se extrae del PDF oficial de Unió Valenciana de 2007 ({programa['pdf']}). "
        f"Cada uno de los 7 capítulos es un bloque y cada propuesta en viñeta cuenta como una propuesta ({len(medidas)} en total); "
        f"el título es la primera frase. Los párrafos introductorios de diagnóstico no se cuentan. "
        f"Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. "
        f"El número de página es el del PDF."
    )
    return programa


if __name__ == '__main__':
    prog = extract(sys.argv[1])
    out = sys.argv[2]
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(prog, f, ensure_ascii=False, indent=1)
        f.write('\n')
    if '--depurar' in sys.argv:
        idx = sys.argv.index('--depurar')
        with open(sys.argv[idx + 1], 'w', encoding='utf-8') as f:
            for b in prog['bloques']:
                f.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for m in (m for m in prog['medidas'] if m['bloque'] == b['id']):
                    f.write(f"  #{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n  {m['texto']}\n")
    print(f"{len(prog['medidas'])} medidas, {len(prog['bloques'])} bloques, {len(prog['secciones'])} secciones, {len(prog['cifras'])} cifras")
