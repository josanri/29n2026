"""Extrae el programa electoral de Esquerra Republicana de Catalunya (ERC) para las elecciones al Parlament de Catalunya del 16 de noviembre de 2003 (210 páginas, catalán).

El PDF reúne los 4 cuadernos del programa («1/4» a «4/4»), digitalizados en doble columna por la Fundació Josep Irla.
La página 210 es una página suelta repetida del cuaderno 1/4 y se excluye.

Uso: python scripts/programas/extract_erc_cataluna_2003.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cat_common import clasificar_titulo, ejecutar_programa, unir_lineas  # noqa: E402

PAGINAS_INDICE = {1, 2, 3, 61, 62, 63, 105, 106, 107, 177, 178, 209, 210}


def filas_columnas(pagina):
    """Lee primero las cabeceras de capítulo a ancho completo (sz >= 15.5) y luego ambas columnas."""
    cabeceras = []
    cols = [[], []]
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                y = s['bbox'][1]
                if y < 38 or y > 785:
                    continue
                if s['size'] >= 15.5:
                    cabeceras.append((y, s['bbox'][0], s['size'], s['font'], s['text']))
                else:
                    c = 0 if s['bbox'][0] < 290 else 1
                    cols[c].append((y, s['bbox'][0], s['size'], s['font'], s['text']))

    def agrupar(spans, c_idx):
        spans.sort(key=lambda r: (round(r[0] / 3.0), r[1]))
        grupos = []
        for y, x, sz, fn, txt in spans:
            if grupos and abs(y - grupos[-1]['y']) < 3.5:
                grupos[-1]['spans'].append((x, sz, fn, txt))
            else:
                grupos.append({'y': y, 'spans': [(x, sz, fn, txt)]})
        res = []
        for g in grupos:
            g['spans'].sort(key=lambda r: r[0])
            x0, sz0, _, _ = g['spans'][0]
            txt = ''
            fin = None
            for sx, _, _, st in g['spans']:
                st_s = st.strip()
                if not st_s:
                    continue
                if fin is not None and sx - fin > 1.2 and not txt.endswith(' '):
                    txt += ' '
                txt += st_s
                fin = sx + len(st_s) * 3.5
            txt = re.sub(r'\s+', ' ', txt).strip()
            if not txt or re.search(r'ELECCIONS AL PARLAMENT DE CATA[LW]NYA 2003', txt):
                continue
            if txt.startswith('PROGRAMA ELECTORAL') or re.match(r'^\d+\s*[\|IlJj¡]\s*ELECCIONS', txt):
                continue
            res.append({
                'col': c_idx,
                'x': x0,
                'y': g['y'],
                'sz': round(sz0, 1),
                'bold': any('Bold' in sp[3] for sp in g['spans']),
                'texto': txt,
            })
        return res

    return agrupar(cabeceras, -1) + agrupar(cols[0], 0) + agrupar(cols[1], 1)


def parse(doc):
    bloques, secciones, medidas = [], [], []
    blk_id = 0
    sec_num = 0
    sec_id = None
    repte_tit = ''
    modo = None  # 'mesures', None
    actual = None
    sub_actual = None
    pendiente_cab = None  # 'ch', 'repte', 'ambit'
    cab_piezas = []

    def cerrar_medida():
        nonlocal actual, sub_actual
        if actual:
            if sub_actual:
                actual['subs'].append(unir_lineas(sub_actual))
                sub_actual = None
            texto = unir_lineas(actual['piezas'])
            if actual['subs']:
                texto = texto + '\n\n' + '\n\n'.join('– ' + s for s in actual['subs'])
            medidas.append({
                'bloque': actual['bloque'],
                'seccion': actual['seccion'],
                'pagina': actual['pagina'],
                'completo': texto,
            })
            actual = None

    def abrir_seccion(titulo, pagina):
        nonlocal sec_num, sec_id
        sec_num += 1
        sec_id = f'{blk_id}.{sec_num}'
        cat_blk = clasificar_titulo(bloques[-1]['titulo'])
        secciones.append({
            'id': sec_id,
            'bloque': blk_id,
            'titulo': titulo,
            'pagina': pagina,
            'categoria': clasificar_titulo(titulo, cat_blk),
            'subapartados': [],
        })

    def cerrar_cabecera(pagina):
        nonlocal pendiente_cab, blk_id, sec_num, sec_id, repte_tit, modo
        if not pendiente_cab or not cab_piezas:
            pendiente_cab = None
            cab_piezas.clear()
            return
        tit = unir_lineas(cab_piezas)
        if pendiente_cab == 'ch':
            tit = re.sub(r'^\d+\.\s*·?\s*', '', tit).strip()
            blk_id += 1
            sec_num = 0
            sec_id = None
            repte_tit = ''
            modo = None
            bloques.append({'id': blk_id, 'titulo': tit, 'pagina': pagina, 'intro': ''})
        elif pendiente_cab == 'repte':
            repte_tit = re.sub(r'^Repte\s+\d+\.\s*', '', tit).strip()
            sec_id = None
            modo = None
        elif pendiente_cab == 'ambit':
            amb = re.sub(r'^[ÀA]MBIT\s+\d+:\s*', '', tit, flags=re.I).strip()
            amb = amb[:1].upper() + amb[1:].lower() if amb.isupper() else amb
            abrir_seccion(amb, pagina)
            modo = None
        pendiente_cab = None
        cab_piezas.clear()

    for pno in range(4, 209):
        if pno in PAGINAS_INDICE:
            continue
        for f in filas_columnas(doc[pno - 1]):
            t = f['texto']
            # Capítulo (15.5-19 pt)
            if f['sz'] >= 15.5 and (pendiente_cab == 'ch' or re.match(r'^\d+\.\s*(?:·\s*)?[A-ZÀ-Ú]', t)):
                if pendiente_cab != 'ch':
                    cerrar_medida()
                    cerrar_cabecera(pno)
                    pendiente_cab = 'ch'
                    cab_piezas = [t]
                else:
                    cab_piezas.append(t)
                continue

            if pendiente_cab == 'ch':
                cerrar_cabecera(pno)

            # Repte (11.0-14.5 pt)
            if 11.0 <= f['sz'] <= 14.5 and (pendiente_cab == 'repte' or re.match(r'^Repte\s+\d+\.', t)):
                if pendiente_cab != 'repte':
                    cerrar_medida()
                    cerrar_cabecera(pno)
                    pendiente_cab = 'repte'
                    cab_piezas = [t]
                else:
                    cab_piezas.append(t)
                continue

            if pendiente_cab == 'repte':
                cerrar_cabecera(pno)

            # Àmbit
            if (pendiente_cab == 'ambit' and f['sz'] >= 8.5 and t.isupper() and not re.match(r'^\d+\.\.?Objectius', t, re.I)) or re.match(r'^[ÀA]MBIT\s+\d+:', t, re.I):
                if pendiente_cab != 'ambit':
                    cerrar_medida()
                    cerrar_cabecera(pno)
                    pendiente_cab = 'ambit'
                    cab_piezas = [t]
                else:
                    cab_piezas.append(t)
                continue

            if pendiente_cab == 'ambit':
                cerrar_cabecera(pno)

            if re.match(r'^(?:1\.+\s*Diagnosi|[12]\.+\s*Objectius)\b', t, re.I) and len(t) < 40:
                cerrar_medida()
                modo = None
                continue

            if re.match(r'^[23]\.\s*Mesures\b', t, re.I) and len(t) < 40:
                cerrar_medida()
                if not sec_id and blk_id:
                    abrir_seccion(repte_tit or bloques[-1]['titulo'], pno)
                modo = 'mesures'
                continue

            if modo != 'mesures' or not sec_id:
                continue

            m_num = re.match(r'^(\d{1,2})\)\s+(.+)$', t)
            if m_num:
                cerrar_medida()
                actual = {
                    'bloque': blk_id,
                    'seccion': sec_id,
                    'pagina': pno,
                    'piezas': [m_num.group(2).strip()],
                    'subs': [],
                }
                continue

            m_sub = re.match(r'^([a-z])\)\s+(.+)$', t)
            if m_sub and actual is not None:
                if sub_actual:
                    actual['subs'].append(unir_lineas(sub_actual))
                sub_actual = [m_sub.group(2).strip()]
                continue

            if actual is not None:
                if sub_actual is not None:
                    sub_actual.append(t)
                else:
                    actual['piezas'].append(t)

        cerrar_cabecera(pno)

    cerrar_medida()
    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Programa electoral 2003',
    'subtitulo': 'Programa electoral d’ERC para las elecciones al Parlament de Catalunya del 16 de noviembre de 2003',
    'elecciones': 'Elecciones al Parlament de Catalunya · 16 de noviembre de 2003',
    'pdf': '/2003/autonomicas/cataluna/programas/erc-catalunya-2003.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513180806id_/http://www.esquerra.cat/partit/programes/c2003_programaLR.pdf',
    'paginas': 210,
    'fecha': '2003-11-16',
    'unidad': 'medida',
    'unidades': 'medidas',
    'presentacion_titulo': 'Programa electoral 2003',
    'presentacion': (
        'Programa electoral d’Esquerra Republicana de Catalunya per a les eleccions al Parlament de Catalunya del 16 de '
        'novembre de 2003, estructurat en quatre quaderns sectorials: economia i territori, ensenyament i cultura, '
        'qualitat de vida i serveis públics, i projecció exterior, drets i identitat.'
    ),
    'observaciones': [
        'Digitalización de la Biblioteca Fundació Josep Irla archivada en PADICAT (210 páginas en 4 cuadernos; la p. 210 es una página suelta repetida del cuaderno 1 y se excluye).',
        'El programa está en catalán y se reproduce en su idioma original; el OCR original del PDF puede contener erratas menores de reconocimiento.',
        'Solo se extraen las medidas numeradas («1)», «2)»...) dentro de los apartados «Mesures»; las secciones de «Diagnosi» y «Objectius» quedan fuera.',
    ],
    'cifras': [
        {
            'valor': '80 %',
            'unidad': 'del SMI',
            'texto': 'Equiparación de la Renda Mínima d’Inserció al 80 % del salario mínimo',
            'contexto': "Renda Mínima d'Inserció al 80% del Salari Mínim Interprofessional",
        },
        {
            'valor': '4 %',
            'unidad': 'anual',
            'texto': 'Reducción anual de la temporalidad, rotación y precariedad laboral (2003-2007)',
            'contexto': "redueixi anualment en un 4% la temporalitat",
        },
        {
            'valor': '6.000',
            'unidad': 'plazas anuales (5 años)',
            'texto': 'Creación anual de plazas públicas de escuela infantil (escola bressol)',
            'contexto': "6.000 places públiques anuals d'escola bressol en un període de 5 anys",
        },
        {
            'valor': '3×',
            'unidad': 'partidas de internacionalización',
            'texto': 'Triplicar las partidas para internacionalización de la empresa catalana',
            'contexto': 'Multiplicar per tres les partides del departament',
        },
    ],
    'plazos': [
        {
            'plazo': '2004-2007',
            'texto': 'Pla Nacional de Formació Professional Integral',
            'prueba': 'Pla Nacional de Formació Professional Integral (2004-2007)',
        },
        {
            'plazo': '2008-2009',
            'texto': 'Adelantar la migración digital de la TDT antes del horizonte de 2012',
            'prueba': 'escurçar aquest termini fins a un horitzó 2008-09',
        },
    ],
    'orden_plazos': ['2004-2007', '2008-2009'],
    'deroga': {
        'Impulsar la derogació de la LOU': 'Ley Orgánica de Universidades (LOU)',
    },
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
