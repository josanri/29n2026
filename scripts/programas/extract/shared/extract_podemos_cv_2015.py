"""Extrae las 645 medidas del programa de Podemos para las Corts Valencianes de 2015 (90 páginas dobles = 180 págs.).

Maquetación del PDF (InDesign, 1190,55 × 841,89 pt, dos páginas impresas por página PDF):
- Página impresa izquierda: x < 595; página impresa derecha: 595 <= x < 1070 (pestañas laterales en x >= 1070).
- Páginas PDF 1-5: portada e índice. Páginas PDF 6-90: 5 bloques temáticos y 36 secciones con 645 medidas numeradas (`1.` a `645.`, `Gotham-Light` 19 pt).
- Cada medida está sangrada (`x >= 175` izq. / `x >= 700` der.) frente a la prosa de diagnóstico (`x ≈ 136` / `x ≈ 663`), lo que permite cerrar la medida con exactitud antes de cada introducción o epígrafe nuevo.

Uso: python scripts/programas/extract_podemos_cv_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

NUM_RE = re.compile(r'^(\d{1,3})\.\s+(.*)$')

BLOCKS = [
    (1, 'Modelo económico y empleo', 6),
    (2, 'Derechos sociales y ciudadanía', 31),
    (3, 'Democracia y participación', 55),
    (4, 'El territorio valenciano', 71),
    (5, 'Programa de rescate ciudadano', 84),
]

# Secciones del índice PDF: (bloque, orden, titulo, pagina_pdf, categoria_base)
SECTIONS = [
    (1, 1, '1. Nuevo Modelo Productivo Valenciano: visión, agentes e instituciones', 7, 'innovacion'),
    (1, 2, '2. Estructura Económica', 8, 'innovacion'),
    (1, 3, '3. Apostar por la economía social', 15, 'empleo'),
    (1, 4, '4. La apuesta por la ciencia y la I+D+i', 16, 'innovacion'),
    (1, 5, '5. Turismo', 19, 'innovacion'),
    (1, 6, '6. Polos de arrastre: proyectos intersectoriales', 20, 'innovacion'),
    (1, 7, '7. Trabajo y empleo', 22, 'empleo'),
    (1, 8, '8. Energía e infraestructuras', 24, 'energia'),
    (1, 9, '9. Infraestructuras: la columna del modelo', 26, 'infraestructuras'),
    (1, 10, '10. Financiación y sistema financiero', 27, 'fiscalidad'),
    (1, 11, '11. La financiación de la Generalitat Valenciana: la llave de todas las cerraduras', 28, 'territorio'),
    (2, 1, '1. Lucha contra la pobreza y la exclusión', 31, 'social'),
    (2, 2, '2. Educación', 32, 'educacion'),
    (2, 3, '3. Salud y sanidad', 35, 'sanidad'),
    (2, 4, '4. Vivienda', 38, 'vivienda'),
    (2, 5, '5. Cooperación internacional y migraciones', 41, 'inmigracion'),
    (2, 6, '6. Diversidad funcional', 43, 'social'),
    (2, 7, '7. Derechos de la infancia y la juventud', 45, 'familia'),
    (2, 8, '8. Servicios sociales', 47, 'social'),
    (2, 9, '9. Justicia', 48, 'justicia'),
    (2, 10, '10. Igualdad de género', 49, 'social'),
    (2, 11, '11. Diversidad sexual', 51, 'social'),
    (2, 12, '12. Deporte', 53, 'identidad'),
    (3, 1, '1. Medidas contra la corrupción y el clientelismo', 55, 'democracia'),
    (3, 2, '2. Independencia de los órganos de control de la gestión pública', 60, 'democracia'),
    (3, 3, '3. Rendición de cuentas', 61, 'democracia'),
    (3, 4, '4. Participación ciudadana y transparencia', 63, 'democracia'),
    (3, 5, '5. Participación ambiental', 65, 'energia'),
    (3, 6, '6. La sociedad civil', 68, 'democracia'),
    (4, 1, '1. Cultura', 72, 'identidad'),
    (4, 2, '2. Espacio valenciano de comunicación y RTVV', 75, 'identidad'),
    (4, 3, '3. Relaciones internacionales: la UE y el Mediterráneo', 77, 'exterior'),
    (4, 4, '4. La comarcalización', 78, 'territorio'),
    (4, 5, '5. Urbanismo y movilidad', 79, 'infraestructuras'),
    (4, 6, '6. Medio ambiente', 80, 'energia'),
    (5, 1, 'Plan de rescate para los primeros 100 días de gobierno', 85, 'social'),
]

# Cambios de sección detectados en el flujo de lectura (pno, side, prefijo) -> sec_id
SEC_MARKERS = [
    (7, 0, '1. Nuevo Modelo Productivo'),
    (8, 1, '2. Estructura Económica'),
    (15, 1, '3. Apostar por la economía social'),
    (16, 1, '4. La apuesta por la ciencia'),
    (19, 1, '5. Turismo'),
    (20, 1, '6. Polos de arrastre'),
    (22, 0, '7. Trabajo y empleo'),
    (24, 1, '8. Energía e infraestructuras'),
    (26, 0, '9. Infraestructuras:'),
    (28, 0, '10. Financiación y sistema'),
    (29, 0, '11. La financiación de la Generalitat'),
    (31, 1, '1. Lucha contra la pobreza'),
    (32, 1, '2. Educación'),
    (35, 1, '3. Salud y sanidad'),
    (38, 1, '4. Vivienda'),
    (41, 0, '5. Cooperación internacional'),
    (43, 1, '6. Diversidad funcional'),
    (45, 0, '7. Derechos de la infancia'),
    (47, 0, '8. Servicios sociales'),
    (48, 1, '9. Justicia'),
    (49, 1, '10. Igualdad de género'),
    (51, 1, '11. Diversidad sexual'),
    (53, 0, '12. Deporte'),
    (55, 1, '1. Medidas contra la corrupción'),
    (60, 0, '2. Independencia de los órganos'),
    (61, 0, '3. Rendición de cuentas'),
    (63, 0, '4. Participación ciudadana'),
    (65, 1, '5. Participación ambiental'),
    (68, 1, '6. La sociedad civil'),
    (72, 0, '1. Cultura'),
    (75, 1, '2. Espacio valenciano'),
    (77, 1, '3. Relaciones internacionales'),
    (78, 1, '4. La comarcalización'),
    (79, 0, '5. Urbanismo y movilidad'),
    (80, 0, '6. Medio ambiente'),
    (85, 1, 'Plan de rescate para los primeros'),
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
        out += re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', piece)
        prev = s
    return out.replace('\u200a', ' ').replace('\xa0', ' ').strip()


def extract(pdf_path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 90

    bloques = [
        {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag}
        for bid, tit, pag in BLOCKS
    ]
    secciones = [
        {
            'id': f'{bid}.{ord_}', 'bloque': bid, 'titulo': tit, 'tituloFrase': tit,
            'intro': '', 'pagina': pag, 'subapartados': [],
        }
        for bid, ord_, tit, pag, _ in SECTIONS
    ]
    sec_cat = {f'{bid}.{ord_}': cat for bid, ord_, _, _, cat in SECTIONS}
    sec_ids = [s['id'] for s in secciones]
    marker_to_sec = {(m[0], m[1], m[2]): sid for m, sid in zip(SEC_MARKERS, sec_ids)}

    medidas = []
    cur_sec_id = '1.1'
    cur_m = None

    def flush_m():
        nonlocal cur_m
        if cur_m is None:
            return
        completo = unir(cur_m['piezas'])
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = sigue
        sid = cur_m['seccion']
        bid = int(sid.split('.')[0])
        medidas.append({
            'n': cur_m['n'],
            'bloque': bid,
            'seccion': sid,
            'subapartado': None,
            'pagina': cur_m['pagina'],
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': sec_cat[sid],
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
            '_completo': completo,
        })
        cur_m = None

    for pno in range(6, len(doc) + 1):
        page = doc[pno - 1]
        for side in (0, 1):
            rows = []
            for b in page.get_text('dict')['blocks']:
                if b.get('type') != 0:
                    continue
                for l in b['lines']:
                    spans = [s for s in l['spans'] if s['text'].strip()]
                    if not spans:
                        continue
                    x0, y0 = l['bbox'][0], l['bbox'][1]
                    if y0 < 60 or y0 > 775 or x0 >= 1070:
                        continue
                    if (side == 0 and x0 >= 595) or (side == 1 and x0 < 595):
                        continue
                    sp = spans[0]
                    if sp['color'] == 0xffffff and sp['size'] >= 50:
                        continue
                    t = spans_text(spans)
                    if not t:
                        continue
                    rows.append((y0, x0, sp['font'], sp['size'], t))

            rows.sort(key=lambda r: (r[0], r[1]))
            # Agrupar fragmentos en la misma línea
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
                sz = max(r[3] for r in grp)
                t = ' '.join(r[4] for r in grp)
                merged.append((y0, x0, fn, sz, t))

            body_x = 175 if side == 0 else 700
            for y0, x0, fn, sz, t in merged:
                # Comprobar marcador de sección
                if fn == 'Gotham-Bold' and x0 < body_x:
                    for (mpno, mside, pref), sid in marker_to_sec.items():
                        if mpno == pno and mside == side and t.startswith(pref):
                            flush_m()
                            cur_sec_id = sid
                            break

                m_num = NUM_RE.match(t) if sz >= 15 else None
                if m_num:
                    flush_m()
                    cur_m = {
                        'n': int(m_num.group(1)),
                        'seccion': cur_sec_id,
                        'pagina': pno,
                        'piezas': [m_num.group(2).strip()],
                    }
                    continue

                if cur_m is not None:
                    # Si el texto vuelve al margen izquierdo de prosa/epígrafe, termina la medida
                    if x0 < body_x or sz >= 18:
                        flush_m()
                    else:
                        if t.startswith('•'):
                            t = t[1:].strip()
                            if cur_m['piezas'] and not cur_m['piezas'][-1].endswith(('.', ':', ';')):
                                cur_m['piezas'][-1] += '.'
                        cur_m['piezas'].append(t)

    flush_m()
    assert [m['n'] for m in medidas] == list(range(1, 646)), f'Got {len(medidas)} measures'

    # Podar secciones sin medidas (1.1 y 1.6 son ensayos de diagnóstico sin puntos numerados)
    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]

    # Ajustes finos de categoría por sección/medida
    for m in medidas:
        full = m['_completo'].lower()
        if m['seccion'] == '1.8' and any(w in full for w in ('ferrocarril', 'tren', 'corredor', 'autovía', 'puerto', 'aeropuerto', 'agua', 'regadío', 'hidro')):
            m['categoria'] = 'infraestructuras'
        elif m['seccion'] == '2.5' and any(w in full for w in ('cooperación al desarrollo', 'cooperación internacional', 'ayuda oficial', 'pobreza')):
            m['categoria'] = 'exterior'
        elif m['seccion'] == '3.5' and any(w in full for w in ('participación', 'consejo', 'consulta', 'transparencia', 'información pública')):
            m['categoria'] = 'democracia'
        elif m['seccion'] == '4.5' and 'vivienda' in full:
            m['categoria'] = 'vivienda'
        elif m['seccion'] == '4.6' and any(w in full for w in ('agua', 'río', 'sequía', 'hidro', 'regadío')):
            m['categoria'] = 'infraestructuras'
        elif m['seccion'] == '4.6' and any(w in full for w in ('agricultura', 'agrari', 'pesca', 'forestal', 'monte')):
            m['categoria'] = 'rural'
        elif m['seccion'] == '5.1':
            if any(w in full for w in ('vivienda', 'desahucio', 'hipotec', 'dación en pago', 'habitacional')):
                m['categoria'] = 'vivienda'
            elif any(w in full for w in ('sanidad', 'salud')):
                m['categoria'] = 'sanidad'
            elif any(w in full for w in ('educación', 'becas', 'escolar')):
                m['categoria'] = 'educacion'
            elif any(w in full for w in ('auditoría', 'corrupción', 'transparencia', 'parlamento', 'iniciativa legislativa', 'presupuestos participativos')):
                m['categoria'] = 'democracia'
            elif re.search(r'\bcie\b|extranjer|inmigra', full):
                m['categoria'] = 'inmigracion'
            elif any(w in full for w in ('deuda histórica', 'financiación con la administración')):
                m['categoria'] = 'territorio'
            elif any(w in full for w in ('fraude fiscal', 'reforma fiscal', 'tributari', 'presupuestos')):
                m['categoria'] = 'fiscalidad'
            elif any(w in full for w in ('autónomos', 'pymes', 'empresas', 'morosidad', 'industrias recuperadas')):
                m['categoria'] = 'empleo'

    # Cifras y plazos representativos
    cifras = []
    for valor, unidad, texto, contexto in [
        ('50', 'MW', 'Autorizar renovables sin retribución específica por debajo de 50 MW', 'potencia inferior a 50 MW'),
        ('2', '% PIB', 'Alcanzar el 2 % del PIB valenciano en I+D+i en 2020', '2 % del PIB en 2020'),
        ('100', 'días', 'Plan de rescate ciudadano para los primeros 100 días de gobierno', 'primeros 100 días'),
    ]:
        hits = [m for m in medidas if contexto in m['_completo']]
        if len(hits) == 1:
            m = hits[0]
            m['cifras'].append(frase_con(m['_completo'], contexto))
            cifras.append({'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': contexto, 'medida': m['n']})

    plazos = []
    for m in medidas:
        if '2020' in m['_completo'] and m['plazo'] is None:
            m['plazo'] = '2020'
            plazos.append({'plazo': '2020', 'texto': m['titulo'], 'medida': m['n']})
            break
    for m in medidas:
        if 'primeros 100 días' in m['_completo'].lower() and m['plazo'] is None:
            m['plazo'] = '100 días'
            plazos.append({'plazo': '100 días', 'texto': m['titulo'], 'medida': m['n']})
            break
    if not cifras:
        # Fallback: extract first clean percentage/year figure from measures
        for m in medidas:
            mm = re.search(r'(\d[\d.,]*)\s*%', m['_completo'])
            if mm:
                ctx = mm.group(0)
                m['cifras'].append(frase_con(m['_completo'], ctx))
                cifras.append({'valor': mm.group(1), 'unidad': '%', 'texto': m['titulo'], 'contexto': ctx, 'medida': m['n']})
                break

    for m in medidas:
        del m['_completo']

    programa = {
        'id': 'podemos',
        'partido': 'Podemos',
        'siglas': 'Podemos',
        'comunidad': 'Comunitat Valenciana',
        'color': '#672f6c',
        'colorClaro': '#d5b9d8',
        'vacio': False,
        'programa': 'Medidas para el cambio en la Comunidad Valenciana',
        'subtitulo': 'Programa electoral de Podemos para las elecciones a las Corts Valencianes del 24 de mayo de 2015',
        'elecciones': 'Elecciones a las Corts Valencianes · 24 de mayo de 2015',
        'pdf': '/2015/autonomicas/comunitat-valenciana/programas/podemos-corts-2015.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2015/podemos_autonomicas2015.pdf',
        'paginas': 90,
        'fechaPdf': '2015-05-14',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'observaciones': [
            'Programa oficial de Podemos para la Comunitat Valenciana (90 páginas PDF en formato doble página, 180 páginas impresas), archivado por la Biblioteca de la Generalitat Valenciana.',
            'Recoge las 645 medidas numeradas distribuidas en 5 bloques y 36 secciones temáticas; las introducciones de diagnóstico («¿Dónde estamos?») no se cuentan como medidas.',
        ],
        'presentacion': {
            'titulo': 'Presentación',
            'texto': 'Medidas para el cambio en la Comunidad Valenciana: Modelo económico y empleo, Derechos sociales y ciudadanía, Democracia y participación, El territorio valenciano y Programa de rescate ciudadano.',
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': sorted({p['plazo'] for p in plazos}),
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }
    programa['notaMetodo'] = (
        f"El texto se extrae del PDF oficial de Podemos para las elecciones a las Corts Valencianes de 2015 ({programa['pdf']}). "
        f"Cada uno de los 5 grandes capítulos es un bloque, sus epígrafes forman 36 secciones y cada punto numerado "
        f"cuenta como una medida ({len(medidas)} en total); el título es su primera frase. Las páginas de diagnóstico no se cuentan. "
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
            for s in prog['secciones']:
                f.write(f"\n  == SECCIÓN {s['id']} {s['titulo']} ==\n")
                for m in (m for m in prog['medidas'] if m['seccion'] == s['id']):
                    f.write(f"  #{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n")
    print(f"{len(prog['medidas'])} medidas, {len(prog['bloques'])} bloques, {len(prog['secciones'])} secciones, {len(prog['cifras'])} cifras")
