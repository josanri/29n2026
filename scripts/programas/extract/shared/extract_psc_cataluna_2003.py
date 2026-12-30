"""Extrae el programa electoral del PSC-Ciutadans pel Canvi para las elecciones al Parlament de Catalunya del 16 de noviembre de 2003 (317 páginas, catalán).

Uso: python scripts/programas/extract_psc_cataluna_2003.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_pagina(pagina):
    """Extrae líneas visuales de una página señalando viñetas Wingdings (\x83)."""
    out = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp:
                continue
            y = l['bbox'][1]
            if y < 65 or y > 760:
                continue
            x0 = l['bbox'][0]
            sz = round(sp[0]['size'], 1)
            fn = sp[0]['font']
            bold = any('Bold' in s['font'] for s in sp)
            vineta = any('Wingdings' in s['font'] and any(ch in s['text'] for ch in ('\x83', '\u0192', '\uf083')) for s in sp)
            texto = ''.join(
                '' if 'Wingdings' in s['font'] else s['text']
                for s in sp
            )
            texto = re.sub(r'\s+', ' ', texto).strip()
            if not texto and not vineta:
                continue
            if not vineta and texto.isdigit() and y < 85:
                continue
            out.append({
                'x': x0,
                'y': y,
                'sz': sz,
                'fn': fn,
                'bold': bold,
                'vineta': vineta,
                'texto': texto,
            })
    return sorted(out, key=lambda r: r['y'])


def presentacion(doc):
    parrafos, cur = [], []
    for pno in range(4, 8):
        for f in filas_pagina(doc[pno - 1]):
            if f['sz'] >= 13.5 and f['bold']:
                continue
            if f['bold']:
                if cur:
                    parrafos.append(unir_lineas(cur, desguionar=False))
                    cur = []
                parrafos.append(f['texto'])
            else:
                cur.append(f['texto'])
        if cur:
            parrafos.append(unir_lineas(cur, desguionar=False))
            cur = []
    return '\n\n'.join(p for p in parrafos if p)


def parse(doc):
    bloques, secciones, medidas = [], [], []
    blk_id = 0
    sec_num = 0
    sec_id = None
    modo = None  # 'mesures', 'cultura_num', 'solidaria_num', None
    actual = None
    prev_y = None
    pendiente_blk = False
    blk_piezas = []

    def cerrar_medida():
        nonlocal actual
        if actual:
            medidas.append(actual)
            actual = None

    def abrir_bloque(titulo, pagina):
        nonlocal blk_id, sec_num, sec_id, modo
        tit = re.sub(r'^[2-6]\.\s*', '', titulo).strip()
        tit = re.sub(r'\s+ÒMIC I OCUPACIÓ.*$', '', tit)
        tit = re.sub(r'1$', '', tit).strip()
        blk_id += 1
        sec_num = 0
        sec_id = None
        modo = None
        bloques.append({'id': blk_id, 'titulo': tit, 'pagina': pagina, 'intro': ''})

    def abrir_seccion(titulo, pagina):
        nonlocal sec_num, sec_id, modo
        tit = re.sub(r'^[2-6](?:\.\d+)+\.?\s*', '', titulo).replace('_', ' ').strip()
        sec_num += 1
        sec_id = f'{blk_id}.{sec_num}'
        modo = None
        cat_blk = clasificar_titulo(bloques[-1]['titulo'])
        secciones.append({
            'id': sec_id,
            'bloque': blk_id,
            'titulo': tit,
            'pagina': pagina,
            'categoria': clasificar_titulo(tit, cat_blk),
            'subapartados': [],
        })

    for pno in range(8, len(doc) + 1):
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']
            # Títulos de bloque (2..6)
            if f['bold'] and (
                (pendiente_blk and f['sz'] >= 11.5 and not re.match(r'^[2-6]\.\d', t))
                or re.match(r'^[2-6]\.\s+(?:L’AUTOGOVERN|MILLOR QUALITAT|EDUCACIÓ,|EL PAÍS QUE|LA DEFENSA)', t)
            ):
                cerrar_medida()
                if not pendiente_blk:
                    pendiente_blk = True
                    blk_piezas = [t]
                else:
                    blk_piezas.append(t)
                continue
            if pendiente_blk:
                abrir_bloque(unir_lineas(blk_piezas, desguionar=False), pno)
                pendiente_blk = False
                blk_piezas = []

            # Títulos de sección 2.1..6.4 (12 pt Bold)
            if f['bold'] and re.match(r'^[2-6]\.\d+(?:\.\d+)?\.?\s+[A-ZÀ-Ú]', t):
                cerrar_medida()
                abrir_seccion(t, pno)
                continue
            if f['bold'] and re.match(r'^[2-6]\.\d+\.$', t):
                continue

            # Algunas páginas llevan "6. LA DEFENSA..." y "6.1. L'aigua..." pegados
            m_combo = re.match(r'^([2-6]\.\s+[A-ZÀ-Ú][^\d]+?)\s+([2-6]\.\d+\.\s+.+)$', t)
            if f['bold'] and m_combo:
                cerrar_medida()
                abrir_bloque(m_combo.group(1), pno)
                abrir_seccion(m_combo.group(2), pno)
                continue

            if not sec_id:
                continue

            tu = t.upper().strip()
            if tu in ('OBJECTIUS', 'OBJECTIUS:') or (tu.startswith('OBJECTIUS') and 'MESURES' not in tu and 'COMPROMISOS' not in tu):
                cerrar_medida()
                modo = None
                continue

            if tu in ('MESURES', 'MESURES:', 'MESURES COMPLEMENTÀRIES', 'MESURES COMPLEMENTÀRIES:'):
                cerrar_medida()
                modo = 'mesures'
                prev_y = f['y']
                continue

            if tu in ('MESURES PRINCIPALS', 'OBJECTIUS I MESURES EN ELS DIFERENTS “SECTORS CULTURALS”'):
                cerrar_medida()
                modo = 'cultura_num'
                prev_y = f['y']
                continue

            if tu == 'OBJECTIUS I COMPROMISOS':
                cerrar_medida()
                modo = 'solidaria_num'
                prev_y = f['y']
                continue

            if modo == 'mesures':
                if f['vineta']:
                    cerrar_medida()
                    actual = {'bloque': blk_id, 'seccion': sec_id, 'pagina': pno, 'piezas': [t] if t else []}
                    prev_y = f['y']
                elif actual is not None:
                    if f['bold'] and len(t) < 110:
                        cerrar_medida()
                    elif prev_y is not None and f['y'] - prev_y > 32 and f['x'] < 90:
                        cerrar_medida()
                    else:
                        actual['piezas'].append(t)
                        prev_y = f['y']
            elif modo == 'cultura_num':
                m = re.match(r'^(\d{1,2})\.\s+(.+)$', t)
                if m and f['bold']:
                    cerrar_medida()
                    actual = {'bloque': blk_id, 'seccion': sec_id, 'pagina': pno, 'piezas': [m.group(2).strip() + '.']}
                elif actual is not None:
                    actual['piezas'].append(t)
            elif modo == 'solidaria_num':
                m = re.match(r'^(\d{1,2})\s*\.-?\s*(.+)$', t)
                if m:
                    cerrar_medida()
                    actual = {'bloque': blk_id, 'seccion': sec_id, 'pagina': pno, 'piezas': [m.group(2).strip()]}
                elif actual is not None:
                    if prev_y is not None and f['y'] - prev_y > 36 and f['x'] < 90:
                        cerrar_medida()
                    else:
                        actual['piezas'].append(t)
                        prev_y = f['y']

    if pendiente_blk:
        abrir_bloque(unir_lineas(blk_piezas, desguionar=False), len(doc))
    cerrar_medida()
    return bloques, secciones, medidas


CFG = {
    'id': 'psc',
    'partido': 'Partit dels Socialistes de Catalunya',
    'siglas': 'PSC',
    'resultados': ['PSC-CpC', 'PSC'],
    'coalicion': True,
    'comunidad': 'Cataluña',
    'color': '#e30613',
    'claro': '#f7b4b8',
    'programa': 'El canvi per Catalunya',
    'subtitulo': 'Programa electoral del PSC-Ciutadans pel Canvi para las elecciones al Parlament de Catalunya del 16 de noviembre de 2003',
    'elecciones': 'Elecciones al Parlament de Catalunya · 16 de noviembre de 2003',
    'pdf': '/2003/autonomicas/cataluna/programas/psc-catalunya-2003.pdf',
    'fuente': 'https://arxiupmaragall.catalunyaeuropa.net/files/original/23/2674/2003_programaPSC_autonomiques.pdf',
    'paginas': 317,
    'fecha': '2003-10-28',
    'unidad': 'medida',
    'unidades': 'medidas',
    'desguionar': False,
    'presentacion_titulo': 'El canvi per Catalunya. Ara és l’hora de Catalunya, ara és l’hora del canvi',
    'presentacion': presentacion,
    'observaciones': [
        'Copia archivada por el Arxiu Pasqual Maragall / Fundació Catalunya Europa (317 páginas).',
        'El programa está en catalán y se reproduce en su idioma original.',
        'La candidatura se presentó en coalición con Ciutadans pel Canvi (PSC-CpC). Se extraen todas las viñetas bajo «MESURES» (más las medidas numeradas de Cultura y Solidaridad), dejando fuera las listas de «OBJECTIUS».',
    ],
    'cifras': [
        {
            'valor': '40-30-30 %',
            'unidad': 'distribución del gasto público',
            'texto': 'Reparto del gasto público entre Estado (40 %), Generalitat (30 %) y mundo local (30 %)',
            'contexto': '40% estatal - 30% autonòmic - 30% local',
        },
        {
            'valor': '2×',
            'unidad': 'presupuesto de Cultura',
            'texto': 'Duplicar el presupuesto del Departamento de Cultura de la Generalitat',
            'contexto': 'Doblar el pressupost de Cultura',
        },
        {
            'valor': '600 €',
            'unidad': 'anuales por hijo (<18 años)',
            'texto': 'Prestación universal de 50 € al mes por cada hijo menor de 18 años a cargo',
            'contexto': '600 € anuals (50 € al mes per fill/a)',
        },
        {
            'valor': '600 M€',
            'unidad': 'dotación del fondo de barrios',
            'texto': 'Fondo de fomento para barrios y áreas urbanas que requieren atención especial',
            'contexto': 'una dotació de 600 milions d’euros, en part procedents dels fons europeus',
        },
        {
            'valor': '6 M€',
            'unidad': 'en 5 años',
            'texto': 'Ayudas mínimas para la contratación estable de personas mayores de 45 años',
            'contexto': '6 milions d’euros durant els propers 5 anys',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato / 2004',
            'texto': 'Constituir la ponencia parlamentaria del nuevo Estatut para aprobarlo en 2004',
            'prueba': 'aprovar el projecte d’Estatut durant l’any 2004',
        },
        {
            'plazo': '2007',
            'texto': 'Completar el despliegue de los Mossos d’Esquadra en la primera legislatura',
            'prueba': 'durant la primera legislatura socialista, l’any 2007',
        },
        {
            'plazo': '2008',
            'texto': 'Hacer plenamente accesible el servicio de metro',
            'prueba': 'accessible el servei de metro l’any 2008',
        },
    ],
    'orden_plazos': ['Inmediato / 2004', '2007', '2008'],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
