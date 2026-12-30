"""Extrae el programa de EAJ-PNV para las elecciones al Parlamento Europeo del 26 de mayo de 2019 (18 páginas).

Concurrió en Coalición por una Europa Solidaria (CEUS). El PDF (Adobe InDesign CC 14.0, 2019-05-09) tiene dos columnas:
- Portada (pág. 1), pág. 2 en blanco, índice (pág. 3), presentación (págs. 4-7) y epílogo (pág. 18).
- 4 bloques (BrandonGrotesque-Bold 11,1 pt, #284370) y 11 secciones (AvenirNext-DemiBoldItali 9,0 pt, #284370).
- Cada propuesta está señalada por una viñeta «›» (BrandonGrotesque-Medium 21,0 pt, #284370) en el margen de su
  columna (x ≈ 36-38 izquierda, x ≈ 311-312 derecha), seguida de un párrafo sangrado (x ≈ 50-51 o x ≈ 326-327,
  AvenirNext-Regular 9,0 pt). Las continuaciones de columna/página conservan el sangrado sin nueva «›».

Uso: python scripts/programas/extract_pnv_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from extract_junts import limpiar, titulo_y_texto  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402
from prog_lib import unir  # noqa: E402

BLOQUES_META = [
    (1, 'Democrática, solidaria, verde y humanista', 7),
    (2, 'Basada en un desarrollo económico con desarrollo social', 10),
    (3, 'Federal, diversa y próxima a los ciudadanos', 14),
    (4, 'Antídoto contra el populismo, la demagogia y la discriminación', 16),
]

SECCIONES_META = [
    ('1.1', 1, 'Garante de derechos y libertades y de la calidad de nuestra democracia', 7),
    ('1.2', 1, 'Tierra de asilo', 8),
    ('1.3', 1, 'Agente de cooperación para generar el desarrollo y la estabilidad que acaben con el exilio forzoso de millones de personas', 9),
    ('1.4', 1, 'Comprometida contra el cambio climático', 9),
    ('2.1', 2, 'Que apueste por la economía productiva basada en el talento, el conocimiento y la innovación', 11),
    ('2.2', 2, 'Empleo con derechos. Garantizando sanidad, pensiones, educación', 12),
    ('2.3', 2, 'Formación para aprovechar la revolución digital', 13),
    ('3.1', 3, 'Con una gobernanza multinivel, basada en la transparencia y la participación', 14),
    ('3.2', 3, 'Hacia un nuevo modelo federal que sea suma voluntaria de toda la diversidad nacional, institucional y cultural europea', 15),
    ('4.1', 4, 'Útil para los ciudadanos. Vacuna contra el populismo que vende soluciones simples, conocidas y fracasadas para solventar problemas complejos', 16),
    ('4.2', 4, 'El territorio de la igualdad entre hombres y mujeres y de la no discriminación', 17),
]

CAT_POR_SECCION = {
    '1.1': 'democracia',
    '1.2': 'inmigracion',
    '1.3': 'exterior',
    '1.4': 'energia',
    '2.1': 'innovacion',
    '2.2': 'empleo',
    '2.3': 'educacion',
    '3.1': 'territorio',
    '3.2': 'identidad',
    '4.1': 'seguridad',
    '4.2': 'social',
}

EXCEPCIONES = {
    'fiscalidad': [6, 7, 8, 9, 10, 46, 87, 88],
    'justicia': [12, 102, 107, 112],
    'exterior': [14, 53],
    'rural': [19, 57, 58, 59, 60, 61, 62, 63, 64, 66],
    'infraestructuras': [35, 36, 37, 38, 39],
    'empleo': [43, 44],
    'seguridad': [50, 111, 115],
    'energia': [51, 52, 67],
    'identidad': [55, 79, 101, 103],
    'territorio': [65, 97, 98],
    'social': [68, 71, 77],
    'familia': [75, 116],
    'democracia': [100],
    'inmigracion': [106],
    'defensa': [108],
}

CIFRAS = [
    {
        'valor': '2 %',
        'unidad': 'del PIB europeo para el presupuesto de la Comisión',
        'texto': 'Presupuesto de la Comisión Europea',
        'contexto': 'el 2% del PIB europeo',
        'medida': 6,
    },
    {
        'valor': '500.000 M€',
        'unidad': 'mecanismo europeo de estabilidad bajo la Comisión',
        'texto': 'Mecanismo europeo de estabilidad',
        'contexto': 'dotado con 500.000 millones de euros',
        'medida': 10,
    },
    {
        'valor': '3 %',
        'unidad': 'del PIB de la UE a I+D+i',
        'texto': 'Inversión europea en investigación e innovación',
        'contexto': 'el 3% de su PIB a investigación',
        'medida': 47,
    },
    {
        'valor': '120.000 M€',
        'unidad': 'recursos para el programa Horizonte',
        'texto': 'Programa Horizonte de investigación',
        'contexto': 'hasta 120.000 millones los recursos disponibles en el programa Horizonte',
        'medida': 47,
    },
    {
        'valor': '×2',
        'unidad': 'dotación del programa de Garantía Juvenil',
        'texto': 'Garantía Juvenil',
        'contexto': 'Duplicar la dotación del programa de Garantía Juvenil',
        'medida': 72,
    },
    {
        'valor': '×2',
        'unidad': 'fondos del programa Erasmus Plus',
        'texto': 'Erasmus Plus',
        'contexto': 'duplicando los fondos para el programa Erasmus Plus',
        'medida': 76,
    },
]

CIFRAS_MEDIDA = {
    6: ['el 2% del PIB europeo'],
    10: ['dotado con 500.000 millones de euros'],
    47: ['el 3% de su PIB a investigación', 'hasta 120.000 millones los recursos disponibles en el programa Horizonte'],
    72: ['Duplicar la dotación del programa de Garantía Juvenil'],
    76: ['duplicando los fondos para el programa Erasmus Plus'],
}

PLAZOS = [
    {
        'plazo': '2020',
        'texto': 'Alcanzar los mínimos de interconexión energética establecidos por la UE para 2020',
        'medida': 52,
    },
    {
        'plazo': '2030',
        'texto': 'Comprometer los modelos de cooperación territorial con la Agenda 2030 y los ODS',
        'medida': 27,
    },
]

ORDEN_PLAZOS = ['2020', '2030']
DEROGA = {}


def extract_columns(page):
    """Devuelve (items_col_izq, items_col_der) ordenados por y, donde cada item es (tipo, y, texto)."""
    bullets = {0: [], 1: []}
    raw_lines = {0: [], 1: []}

    for b in page.get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text'].strip()]
            if not spans:
                continue
            x0 = min(s['bbox'][0] for s in spans)
            y0 = min(s['bbox'][1] for s in spans)
            size = max(s['size'] for s in spans)
            font = spans[0]['font']
            color = spans[0]['color']
            txt = ''.join(s['text'] for s in spans).strip()

            # Cabeceras y pies de página
            if y0 < 120 or y0 > 808:
                continue
            if txt == '›' and size >= 18:
                col = 0 if x0 < 290 else 1
                bullets[col].append(y0)
                continue

            col = 0 if x0 < 290 else 1
            if 'BrandonGrotesque-Bold' in font and size >= 10.5:
                kind = 'bloque'
            elif 'DemiBoldItali' in font and color == 0x284370:
                kind = 'seccion'
            else:
                indented = (col == 0 and x0 >= 46) or (col == 1 and x0 >= 320)
                kind = 'bullet_line' if indented else 'prose_line'
            raw_lines[col].append((y0, x0, kind, txt))

    out = []
    for col in (0, 1):
        lines = sorted(raw_lines[col], key=lambda r: (round(r[0], 1), r[1]))
        b_ys = sorted(bullets[col])
        used_b = set()
        for y0, x0, kind, txt in lines:
            is_new_bullet = False
            if kind == 'bullet_line':
                for idx, by in enumerate(b_ys):
                    if idx not in used_b and -4 <= (y0 - by) <= 12:
                        is_new_bullet = True
                        used_b.add(idx)
                        break
            out.append((col, y0, kind, is_new_bullet, txt))
    return out


def parse(doc):
    # Presentación: páginas 4 a 7 (hasta el bloque 1)
    pres_lines = []
    for pno in range(4, 8):
        for col, y0, kind, is_new, txt in extract_columns(doc[pno - 1]):
            if pno == 7 and kind == 'bloque':
                break
            if kind in ('prose_line', 'bullet_line'):
                pres_lines.append(txt)
    presentacion = unir(pres_lines[:60])  # primeros párrafos de presentación

    puntos = []
    sec_actual = None
    actual = None
    started = False

    for pno in range(7, 18):
        for col, y0, kind, is_new, txt in extract_columns(doc[pno - 1]):
            if kind == 'bloque':
                started = True
                if actual:
                    puntos.append(actual)
                    actual = None
                continue
            if not started:
                continue
            if kind == 'seccion':
                if actual:
                    puntos.append(actual)
                    actual = None
                m = re.match(r'^(\d+\.\d+)\.\-', txt)
                if m:
                    sec_actual = m.group(1)
                continue
            if kind == 'prose_line':
                # Introducción de bloque o sección
                if actual:
                    puntos.append(actual)
                    actual = None
                continue
            if kind == 'bullet_line':
                if is_new:
                    if actual:
                        puntos.append(actual)
                    actual = {'seccion': sec_actual, 'pagina': pno, 'piezas': [txt]}
                elif actual is not None:
                    actual['piezas'].append(txt)

    if actual:
        puntos.append(actual)

    return presentacion, puntos


def main():
    if len(sys.argv) < 3:
        sys.exit('Uso: extract_pnv_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]')
    pdf_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    depurar = Path(sys.argv[4]) if len(sys.argv) >= 5 and sys.argv[3] == '--depurar' else None

    doc = fitz.open(pdf_path)
    presentacion, puntos = parse(doc)

    bloques = [
        {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag}
        for bid, tit, pag in BLOQUES_META
    ]
    secciones = [
        {'id': sid, 'bloque': bid, 'titulo': tit, 'tituloFrase': tit, 'intro': '', 'pagina': pag, 'subapartados': []}
        for sid, bid, tit, pag in SECCIONES_META
    ]
    sec_to_bloque = {sid: bid for sid, bid, _, _ in SECCIONES_META}
    excepciones = {n: c for c, lista in EXCEPCIONES.items() for n in lista}

    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = unir(p['piezas'])
        # Arreglar errata del PDF «cumplimientode»
        completo = completo.replace('cumplimientode', 'cumplimiento de')
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = sigue
        sid = p['seccion']
        bid = sec_to_bloque[sid]
        medidas.append({
            'n': n,
            'bloque': bid,
            'seccion': sid,
            'subapartado': None,
            'pagina': p['pagina'],
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': excepciones.get(n) or CAT_POR_SECCION[sid],
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
            '_completo': completo,
        })

    por_n = {m['n']: m for m in medidas}
    for n, frases in CIFRAS_MEDIDA.items():
        m = por_n[n]
        m['cifras'] = [frase_con(m['_completo'], f) for f in frases]
    for c in CIFRAS:
        assert c['contexto'] in por_n[c['medida']]['_completo'], f"Falta contexto cifra en {c['medida']}"
    for pl in PLAZOS:
        por_n[pl['medida']]['plazo'] = pl['plazo']
    for n, ley in DEROGA.items():
        por_n[n]['deroga'] = ley

    if depurar:
        lines = [
            f"{m['n']:3d} | s={m['seccion']} p.{m['pagina']:2d} | {m['categoria']:15s} | {m['titulo']}\n    {m['_completo']}"
            for m in medidas
        ]
        depurar.write_text('\n'.join(lines) + '\n', encoding='utf-8')

    for m in medidas:
        m.pop('_completo', None)

    # Comprobar que ningún bloque ni sección queda con 0 medidas
    for b in bloques:
        assert any(m['bloque'] == b['id'] for m in medidas), f"Bloque {b['id']} sin medidas"
    for s in secciones:
        assert any(m['seccion'] == s['id'] for m in medidas), f"Sección {s['id']} sin medidas"

    datos = {
        'id': 'pnv',
        'partido': 'EAJ-PNV',
        'siglas': 'EAJ-PNV',
        'resultados': ['CEUS'],
        'color': '#00833e',
        'colorClaro': '#a6dfc0',
        'vacio': False,
        'programa': 'Euskadi nos mueve',
        'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones al Parlamento Europeo del 26 de mayo de 2019 (Coalición por una Europa Solidaria)',
        'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
        'pdf': '/programas/pnv-euskadi-nos-mueve-2019.pdf',
        'fuentePdf': 'https://www.eaj-pnv.eus/es/adjuntos-documentos/19173/pdf/programa-elecciones-europeas-2019',
        'paginas': len(doc),
        'fechaPdf': '2019-05-09',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'Concurrió en Coalición por una Europa Solidaria (CEUS). Recoge las propuestas señaladas con viñeta «›» en los 4 ejes y 11 apartados del programa europeo del 26M de 2019.',
        ],
        'presentacion': {
            'titulo': 'Programa Elecciones Europeas',
            'texto': presentacion,
        },
        'cifras': CIFRAS,
        'plazos': PLAZOS,
        'ordenPlazos': ORDEN_PLAZOS,
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'PNV 2019 europeas: {len(medidas)} propuestas, {len(bloques)} bloques, {len(secciones)} secciones')


if __name__ == '__main__':
    main()
