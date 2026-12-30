"""Extrae el programa electoral del Partido Andalucista para las elecciones al Parlamento de Andalucía del 14 de marzo de 2004 (104 páginas).

Estructura del PDF (Word / Acrobat PDFWriter 5.0, copia de la Unitat de Documentació General de la GVA):
- Páginas 1-3: portada de archivo, portada del PA e índice.
- Páginas 4-6: «1. Prólogo» (presentación y líneas generales con «⇒»).
- Páginas 7-103: capítulos 2 a 20 (títulos en ArialBlack 10.2 pt).
- Página 104: contraportada del archivo de la GVA (se omite).

Uso: python scripts/programas/extract_pa_andalucia_2004.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir  # noqa: E402

CAPITULOS_CAT = {
    2: 'territorio',
    3: 'territorio',
    4: 'administracion',
    5: 'empleo',
    6: 'social',
    7: 'infraestructuras',
    8: 'justicia',
    9: 'sanidad',
    10: 'educacion',
    11: 'social',
    12: 'energia',
    13: 'innovacion',
    14: 'social',
    15: 'identidad',
    16: 'rural',
    17: 'rural',
    18: 'innovacion',
    19: 'fiscalidad',
    20: 'exterior',
}

SUBCAT = {
    'Comercio': 'innovacion',
    'Empresas familiares': 'innovacion',
    'Investigación, desarrollo e innovación': 'innovacion',
    'Impulso a la familia': 'familia',
    'Vivienda': 'vivienda',
    'Los mayores': 'social',
    'Discapacitados': 'social',
    'Consumidores': 'social',
    'Menores': 'familia',
    'Inmigrantes': 'inmigracion',
    'Policía Autonómica': 'seguridad',
    'Deportes': 'identidad',
    'Vivienda Joven': 'vivienda',
    'EMPLEO JOVEN': 'empleo',
    'Ganadería': 'rural',
    'Políticas para la mejora de la productividad': 'innovacion',
    'Políticas para la corrección del desequilibrio en el mercado': 'empleo',
    'Políticas para la corrección de los desequilibrios internos': 'territorio',
    'Política de reforma del sector público': 'administracion',
    'Financiación Autonómica': 'territorio',
    'La solidaridad andaluza con el mundo': 'exterior',
}


def _row_lines(page):
    """Agrupa spans por fila visual (y) y ordena de izquierda a derecha dentro de cada fila."""
    raw = []
    for b in page.get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text'].strip()]
            if not spans:
                continue
            y0 = min(s['bbox'][1] for s in spans)
            x0 = min(s['bbox'][0] for s in spans)
            if y0 < 45 or y0 > 570:
                continue
            sz = max(round(s['size'], 1) for s in spans)
            fn = spans[0]['font']
            txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
            if txt:
                raw.append((y0, x0, sz, fn, txt))
    raw.sort(key=lambda t: (t[0], t[1]))
    rows = []
    for item in raw:
        if rows and abs(item[0] - rows[-1][0][0]) < 3.5:
            rows[-1].append(item)
        else:
            rows.append([item])
    result = []
    for row in rows:
        row.sort(key=lambda t: t[1])
        first_y, first_x, first_sz, first_fn, first_txt = row[0]
        if len(row) >= 2 and first_txt in ('•', '-', 'o', '§', '⇒', '▪'):
            rest = ' '.join(t[4] for t in row[1:]).strip()
            result.append((first_y, first_x, row[1][2], row[1][3], first_txt, rest))
        else:
            joined = ' '.join(t[4] for t in row).strip()
            m = re.match(r'^([•o§⇒▪]|-(?=\s))\s*(.+)$', joined)
            if m:
                result.append((first_y, first_x, first_sz, first_fn, m.group(1), m.group(2).strip()))
            else:
                result.append((first_y, first_x, first_sz, first_fn, None, joined))
    return result


def presentacion(doc):
    piezas = []
    for pno in (4, 5, 6):
        for _, _, sz, fn, mark, txt in _row_lines(doc[pno - 1]):
            if 'ArialBlack' in fn and re.match(r'^1\.\s*Prólogo', txt):
                continue
            if mark == '⇒':
                piezas.append(f'• {txt}')
            else:
                piezas.append(txt)
    # Compactar en párrafos breves para la presentación
    texto = unir(piezas)
    return texto[:1600].rsplit(' ', 1)[0] + '…' if len(texto) > 1600 else texto


def parse(doc):
    apartados = []
    puntos = []
    cap_actual = 0
    sub_cat = None
    en_propuestas = False
    actual = None

    def cerrar():
        nonlocal actual
        if actual and cap_actual > 0:
            completo = unir(actual['piezas'])
            if len(completo) >= 12:
                puntos.append({
                    'apartado': actual['apartado'],
                    'pagina': actual['pagina'],
                    'piezas': actual['piezas'],
                    '_cat': actual['cat'],
                })
        actual = None

    for pno in range(7, 104):
        for y0, x0, sz, fn, mark, txt in _row_lines(doc[pno - 1]):
            # Nuevo capítulo (2..20)
            if 'ArialBlack' in fn and sz >= 9.8:
                m_cap = re.match(r'^(\d{1,2})\.\s+(.+)$', txt)
                if m_cap and 2 <= int(m_cap.group(1)) <= 20:
                    cerrar()
                    cap_actual = len(apartados) + 1
                    apartados.append({'titulo': m_cap.group(2).strip(), 'pagina': pno})
                    sub_cat = None
                    # Capítulos sin cabecera explícita de PROPUESTAS desde el principio
                    en_propuestas = int(m_cap.group(1)) in (10, 14, 18)
                    continue

            if cap_actual == 0:
                continue

            # Detectar cambio de subapartado para afinar categoría
            for clave, cat_s in SUBCAT.items():
                if txt.startswith(clave) and ('Black' in fn or 'Bold' in fn or sz >= 8.5):
                    sub_cat = cat_s
                    if cap_actual in (4, 5, 6, 7, 12, 14, 16, 17, 19):
                        # En estos capítulos cada subapartado tiene su propio «PROPUESTAS»
                        if clave in ('Comercio', 'Empresas familiares', 'Investigación, desarrollo e innovación',
                                     'Impulso a la familia', 'Vivienda', 'Los mayores', 'Discapacitados',
                                     'Consumidores', 'Menores', 'Inmigrantes', 'Policía Autonómica',
                                     'Deportes', 'Acuicultura', 'La solidaridad andaluza con el mundo',
                                     'Políticas para la corrección de los desequilibrios internos',
                                     'Política de reforma del sector público', 'Financiación Autonómica'):
                            cerrar()
                            en_propuestas = False
                    break

            # Marcadores de inicio de propuestas
            upper = txt.upper()
            if (upper.startswith('PROPUESTAS ANDALUCISTAS')
                    or upper in ('PROPUESTAS:', 'PROPUESTAS.', 'PROPUESTAS')
                    or 'PROPUESTAS ANDALUCISTAS PARA UN NUEVO ESTATUTO' in upper
                    or 'PROPUESTAS DE CARÁCTER GENERAL' in upper
                    or 'PROPUESTAS CONCRETAS EN FUNCIÓN' in upper
                    or 'CINCO PROPUESTAS:' in upper
                    or 'LAS TRES PROPUESTAS SIGUIENTES' in upper
                    or 'SIGUIENTES MEDIDAS:' in upper
                    or 'PROPONEMOS LAS SIGUIENTES' in upper
                    or 'EXIGIREMOS QUE EL ESTADO ACOMETA LAS SIGUIENTES OBRAS' in upper
                    or 'SE ACOMETERÁN LAS SIGUIENTES AUTOVÍAS' in upper
                    or 'ACTUACIONES QUE PROPONEMOS EN NUESTRA RED' in upper
                    or 'PROPONEMOS LA CONSTRUCCIÓN DE LAS SIGUIENTES INFRAESTRUCTURAS' in upper
                    or 'LAS SIGUIENTES NUEVAS CONSTRUCCIONES' in upper
                    or 'LAS SIGUIENTES INVERSIONES:' in upper
                    or 'SANEAMIENTO DE LOS SIGUIENTES CAUCES' in upper):
                cerrar()
                en_propuestas = True
                continue

            # En Infraestructuras (cap. 7), cerrar propuestas al entrar en subapartados meramente descriptivos
            if cap_actual == 6 and re.match(r'^2\.[ABC]\)', txt):
                cerrar()
                en_propuestas = False
                continue

            # En Economía (cap. 19), cerrar en diagnósticos intermedios
            if cap_actual == 18 and re.match(r'^(1\)|La síntesis|El hecho fundamental|tres datos)', txt):
                cerrar()
                en_propuestas = False
                continue

            if not en_propuestas:
                continue

            # Capítulo 19 apartado 6 (Financiación): 3 propuestas numeradas 1., 2., 3. con sub-viñetas
            if cap_actual == 18 and sub_cat == 'territorio' and re.match(r'^[123]\.\s+Sobre\s+', txt):
                cerrar()
                actual = {
                    'apartado': cap_actual,
                    'pagina': pno,
                    'piezas': [re.sub(r'^[123]\.\s+', '', txt)],
                    'cat': sub_cat,
                }
                continue

            # Propuestas numeradas en 19.4 (Fondo de Reequilibrio...)
            if cap_actual == 18 and re.match(r'^[1-4]\.\s+[A-ZÁÉÍÓÚÑ]', txt):
                cerrar()
                actual = {
                    'apartado': cap_actual,
                    'pagina': pno,
                    'piezas': [re.sub(r'^[1-4]\.\s+', '', txt)],
                    'cat': sub_cat,
                }
                continue

            # Sub-viñetas «o» / «§»: se integran dentro de la propuesta abierta
            if mark in ('o', '§'):
                if actual is not None:
                    actual['piezas'].append(f'– {txt}')
                elif cap_actual == 18 and 'Arial,Italic' not in fn:
                    actual = {'apartado': cap_actual, 'pagina': pno, 'piezas': [txt], 'cat': sub_cat}
                continue

            # Viñeta principal «•» o «-» (si empieza por minúscula o «(» es continuación partida en el PDF)
            if mark in ('•', '-'):
                if actual is not None and (txt[:1].islower() or txt[:1] == '('):
                    actual['piezas'].append(txt)
                else:
                    cerrar()
                    actual = {'apartado': cap_actual, 'pagina': pno, 'piezas': [txt], 'cat': sub_cat}
                continue

            # Subtítulos cortos en mayúsculas o negrita dentro de propuestas cortan la viñeta anterior
            if actual is not None:
                if (txt.isupper() and len(txt) < 70) or ('Black' in fn):
                    cerrar()
                elif x0 >= 230 or mark is None:
                    # Continuación de línea de la propuesta abierta
                    if re.match(r'^(En |De |La |El |Los |Las |Nuestras |Para )', txt) and x0 < 225 and len(actual['piezas']) > 0:
                        cerrar()
                    else:
                        actual['piezas'].append(txt)

    cerrar()
    assert len(apartados) == 19, f'Esperados 19 capítulos (2..20), hay {len(apartados)}'
    exc = {}
    for idx, p in enumerate(puntos, 1):
        cat = p.pop('_cat')
        if cat and cat != CAPITULOS_CAT[p['apartado'] + 1]:
            exc.setdefault(cat, []).append(idx)
    CFG['excepciones'] = exc
    return apartados, puntos


CFG = {
    'id': 'pa',
    'partido': 'Partido Andalucista',
    'siglas': 'PA',
    'comunidad': 'Andalucía',
    'color': '#008c45',
    'claro': '#b2dfc6',
    'programa': 'Programa de Gobierno Andalucista 2004',
    'subtitulo': 'Andalucía, lo nuestro · Programa electoral del Partido Andalucista para las elecciones al Parlamento de Andalucía del 14 de marzo de 2004',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 14 de marzo de 2004',
    'pdf': '/programas/pa-andaluzas-2004.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/pa2004.pdf',
    'paginas': 104,
    'fecha': '2004-02-16',
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Prólogo',
    'observaciones': [
        'Copia digitalizada del archivo de programas electorales de la Generalitat Valenciana (Unitat de Documentació General), fechada en metadatos el 16 de febrero de 2004.',
        'Recoge las propuestas encabezadas por viñeta o numeración en los capítulos 2 a 20 del programa; el capítulo 1 («Prólogo») se recoge en la presentación.',
    ],
    'categorias': {i: CAPITULOS_CAT[i + 1] for i in range(1, 20)},
    'excepciones': {},
    'cifras': [
        {'valor': '3 %', 'unidad': 'del PIB a familia',
         'texto': 'Aumentar hasta el 3 % del PIB las ayudas económicas a la familia',
         'contexto': 'Aumentar hasta el 3% el porcentaje del PIB'},
        {'valor': '300 €', 'unidad': 'por hijo en IRPF',
         'texto': 'Deducción autonómica en el IRPF de 300 € por hijo sin límite de renta',
         'contexto': 'tramo autonómico de 300€ por hijo'},
        {'valor': '50.000', 'unidad': 'viviendas sociales',
         'texto': 'Promover 50.000 viviendas sociales en alquiler y venta en cuatro años',
         'contexto': '50.000 viviendas sociales, en régimen de alquiler y venta'},
        {'valor': '20.000', 'unidad': 'viviendas en alquiler',
         'texto': 'Elevar a 20.000 las viviendas para el mercado de alquiler mediante rehabilitación',
         'contexto': 'Elevar a 20.000 viviendas nuevas y de segunda'},
        {'valor': '15.000', 'unidad': 'agentes policiales',
         'texto': 'Desplegar la policía autónoma integral con 15.000 agentes en su primera fase',
         'contexto': 'Contará en su primera fase con 15.000 agentes'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Creación inmediata de la Junta de Seguridad prevista en el Estatuto',
         'prueba': 'creación inmediata de la Junta de Seguridad'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
