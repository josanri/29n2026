"""Extrae el programa electoral de EAJ-PNV para las elecciones generales del 12 de marzo de 2000 (175 páginas).

El PDF es la copia de la Unitat de Documentació General de la Generalitat Valenciana (web de EAJ-PNV, 2000; la
copia del archivo es de 2002). Tiene portada en la página 1, índice en las páginas 2 a 7, introducción y
«Programa electoral a la vasca» en las páginas 8 a 15, tres títulos (I a III) en las páginas 16 a 167, el anexo con
la oferta conjunta de la Declaración de Barcelona en las páginas 168 a 173 y dos páginas finales que no son del
programa (impresión de la web del partido y publicidad de la Biblioteca). Tipografía:
- Texto: Times New Roman de 10,8 pt. La primera línea de un párrafo entra a x ≈ 113 y las demás van a x ≈ 71; los
  párrafos se separan por un hueco de unos 25 pt (dentro del párrafo, 12,5 pt). Las viñetas son Symbol o Wingdings
  en una pieza aparte, a la misma altura que su texto; se escriben «– ».
- Título (I, II, III): Arial negrita de 17,4 o 22,2 pt.
- Capítulo («1.1.-», «2.3.-»…): Times negrita de 13,2 a 16,2 pt, a veces en varias líneas.
- Apartado («1.1.1.-», «3.3.1.»): Times negrita de 12 pt a x ≈ 71. Los subapartados del programa («2.4.1.1.-») y
  los apartados con letra («a)  Agua») van también en negrita de 12 pt, a x ≈ 99.
- Las letras en negrita cursiva de 10,8 pt (x ≈ 85) son encabezados de párrafo y quedan dentro del texto.
- Cabecera («Programa Electoral», «Elecciones Generales 2000», y < 60) y número de página (y > 785): se descartan.

Estructura: bloque 1 = «Programa electoral a la vasca» (páginas 9 a 15), bloques 2 a 4 = Títulos I a III, bloque 5 =
anexo. Las secciones son los capítulos del PDF («1.1.-» a «3.7.-»; las del bloque 1 y las del anexo son los apartados
en negrita). Medidas: cada apartado sin hijos es una medida; en uno con apartados con letra o subapartados, cada hijo
es una medida y el texto propio del padre (si pasa de 300 caracteres) es otra, con el título del padre. El
programa no numera propuestas (unidad «apartado»). Los apartados de historia o diagnóstico (SIN_MEDIDA) no se
cuentan. La página 174 es una impresión de la web con el apartado «Internet» y no lleva cabecera: se añade como
sección 4.8. La introducción (página 8) es la presentación. Las tablas de categoría usan el código del PDF.

Uso: python scripts/programas/extract_pnv_2000.py <pdf> <salida.json> [--depurar <volcado.txt>] [--hojas]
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

from prog_lib import (  # noqa: E402
    COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con, limpiar, unir,
)

PAGINAS = 175
PRIMERA, ULTIMA = 8, 173      # páginas del programa (introducción hasta el final del anexo)
HUECO_PARRAFO = 18
MAX_TITULO = 125

RE_CAP = re.compile(r'^(\d)\.(\d)\.-?\s*(.*)$')
RE_APARTADO = re.compile(r'^(\d)\.(\d)\.(\d)\.?-?\s*(.*)$')
RE_SUBAP = re.compile(r'^(\d)\.(\d)\.(\d)\.(\d)\.?-?\s*(.*)$')
RE_LETRA = re.compile(r'^([a-k])\)\s+(.*)$')
BULLET_FONTS = ('Symbol', 'Wingdings')


def filas_visuales(pagina):
    """Filas de una página: piezas a la misma altura ordenadas por x, sin cabecera ni número de página."""
    piezas = []
    for b in pagina.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                y = l['bbox'][1]
                if y < 60 or y > 785:
                    continue
                piezas.append({'x': s['bbox'][0], 'y': y, 'texto': s['text'], 'fuente': s['font'], 'tam': s['size']})
    piezas.sort(key=lambda p: (round(p['y']), p['x']))
    filas = []
    for p in piezas:
        # Una viñeta queda 1 pt más baja que su texto: se junta con cualquier pieza a menos de 4 pt.
        if filas and abs(p['y'] - filas[-1]['y']) < 4:
            filas[-1]['piezas'].append(p)
        else:
            filas.append({'y': p['y'], 'piezas': [p]})
    resultado = []
    for f in filas:
        f['piezas'].sort(key=lambda p: p['x'])
        primera = f['piezas'][0]
        vineta = primera['fuente'].startswith(BULLET_FONTS) and len(f['piezas']) > 1
        resto = f['piezas'][1:] if vineta else f['piezas']
        texto = ''
        for p in resto:
            t = p['texto']
            if not texto:
                texto = t
            elif texto[-1].isspace() or t[:1].isspace() or t[:1] in ',.;:?!)]»”' or texto[-1] in '([«“-–—':
                texto += t
            else:
                texto += ' ' + t
        texto = limpiar(texto)
        if not texto:
            continue
        if texto.startswith('•'):
            vineta, texto = True, texto.lstrip('• ').strip()
        negrita = all('Bold' in p['fuente'] and 'Italic' not in p['fuente'] for p in resto)
        resultado.append({
            'x': resto[0]['x'], 'y': f['y'], 'texto': texto, 'vineta': vineta, 'negrita': negrita,
            'tam': max(p['tam'] for p in resto), 'fuente': resto[0]['fuente'],
        })
    return resultado


def tokens(doc):
    """Flujo de elementos: ('titulo'|'cap'|'apartado'|'subap'|'letra'|'especial', datos) y ('p', pagina, texto)."""
    salida = []
    for numero in range(PRIMERA, ULTIMA + 1):
        filas = filas_visuales(doc[numero - 1])
        i = 0
        anterior = None
        while i < len(filas):
            f = filas[i]
            t = f['texto']
            if f['negrita'] and f['fuente'].startswith('Arial') and f['tam'] > 17:
                partes = [t]
                while i + 1 < len(filas) and filas[i + 1]['negrita'] and filas[i + 1]['fuente'].startswith('Arial'):
                    i += 1
                    partes.append(filas[i]['texto'])
                salida.append(('titulo', numero, ' '.join(partes)))
                anterior = None
                i += 1
                continue
            if f['negrita'] and f['tam'] >= 13 and RE_CAP.match(t) and not RE_APARTADO.match(t):
                partes = [t]
                while i + 1 < len(filas) and filas[i + 1]['negrita'] and filas[i + 1]['tam'] >= 10.8 \
                        and filas[i + 1]['y'] - filas[i]['y'] < 30 and not RE_APARTADO.match(filas[i + 1]['texto']):
                    i += 1
                    partes.append(filas[i]['texto'])
                salida.append(('cap', numero, ' '.join(partes)))
                anterior = None
                i += 1
                continue
            if f['negrita'] and 11.5 <= f['tam'] <= 12.5:
                m4, m3, ml = RE_SUBAP.match(t), RE_APARTADO.match(t), RE_LETRA.match(t)
                tipo = 'subap' if m4 else 'apartado' if m3 and f['x'] < 90 else 'letra' if ml else \
                    'subap' if m3 else 'especial' if f['x'] > 95 or t.isupper() else None
                if tipo:
                    partes = [t]
                    while i + 1 < len(filas) and filas[i + 1]['negrita'] and 11.5 <= filas[i + 1]['tam'] <= 12.5 \
                            and filas[i + 1]['x'] > f['x'] + 20 and filas[i + 1]['y'] - filas[i]['y'] < 18 \
                            and not (RE_APARTADO.match(filas[i + 1]['texto']) or RE_LETRA.match(filas[i + 1]['texto'])):
                        i += 1
                        partes.append(filas[i]['texto'])
                    salida.append((tipo, numero, ' '.join(partes)))
                    anterior = None
                    i += 1
                    continue
            nueva = (anterior is None or f['vineta'] or f['y'] - anterior['y'] >= HUECO_PARRAFO or anterior.get('cierra'))
            if nueva:
                salida.append(('p', numero, [t], f['vineta']))
            else:
                salida[-1][2].append(t)
            anterior = f
            i += 1
    resultado = []
    for tk in salida:
        if tk[0] == 'p':
            texto = unir(tk[2]).replace('EAJ- PNV', 'EAJ-PNV').replace('dePasaia', 'de Pasaia')
            if tk[3]:
                texto = '– ' + texto
            resultado.append(('p', tk[1], texto))
        else:
            resultado.append((tk[0], tk[1], limpiar(tk[2])))
    return resultado


def hojas(tk):
    """Agrupa los elementos en unidades: [{'codigo', 'titulo', 'pagina', 'textos', 'nivel', 'cap', 'titulo_cap'...}]."""
    unidades = []
    titulo = cap = None
    for tipo, pagina, dato in tk:
        if tipo == 'titulo':
            titulo = dato
            unidades.append({'tipo': 'titulo', 'titulo': dato, 'pagina': pagina, 'textos': []})
        elif tipo == 'cap':
            unidades.append({'tipo': 'cap', 'titulo': dato, 'pagina': pagina, 'textos': []})
        elif tipo in ('apartado', 'subap', 'letra', 'especial'):
            unidades.append({'tipo': tipo, 'titulo': dato, 'pagina': pagina, 'textos': []})
        else:
            if not unidades:
                unidades.append({'tipo': 'previo', 'titulo': '', 'pagina': pagina, 'textos': []})
            unidades[-1]['textos'].append(dato)
    return unidades


# ---------------------------------------------------------------------------------------------------------
# Estructura y clasificación
# ---------------------------------------------------------------------------------------------------------

BLOQUES = [
    (1, 'Programa electoral a la vasca', 9),
    (2, 'Título I. Programa de objetivos', 16),
    (3, 'Título II. Competitividad e innovación en las políticas sectoriales', 44),
    (4, 'Título III. Calidad de vida: solidaridad e igualdad de oportunidades', 106),
    (5, 'Anexo. Oferta programática conjunta de BNG, PNV, CDC y UDC', 168),
]

# Capítulo del PDF -> (bloque, sección, título)
CAPITULOS = {
    '1.1': (2, '2.1', 'Objetivo fundamental: la paz. Por la pacificación y normalización de Euzkadi'),
    '1.2': (2, '2.2', 'Objetivo político: el autogobierno de los vascos'),
    '1.3': (2, '2.3', 'Relaciones financieras y tributarias del País Vasco y Navarra con el Estado'),
    '1.4': (2, '2.4', 'Euzkadi, entidad política miembro de la Unión Europea'),
    '2.1': (3, '3.1', 'La política económica a medio plazo'),
    '2.2': (3, '3.2', 'Política tributaria'),
    '2.3': (3, '3.3', 'Política industrial y promoción económica'),
    '2.4': (3, '3.4', 'Agricultura y pesca'),
    '2.5': (3, '3.5', 'Sistema de transportes y sus infraestructuras'),
    '2.6': (3, '3.6', 'Una política integral de medio ambiente como base del bienestar y desarrollo de los ciudadanos'),
    '3.1': (4, '4.1', 'Seguridad Social y empleo. El modelo gestor en políticas sociales'),
    '3.2': (4, '4.2', 'Bienestar social'),
    '3.3': (4, '4.3', 'Salud y sistema sanitario: una sanidad de calidad al servicio del ciudadano'),
    '3.4': (4, '4.4', 'Administración, justicia y derechos humanos'),
    '3.5': (4, '4.5', 'Educación. Calidad y concepción humanista: educar en valores en una sociedad multimedia'),
    '3.6': (4, '4.6', 'Cultura'),
    '3.7': (4, '4.7', 'Nuevo modelo de las radiotelevisiones públicas'),
}
# Secciones del preámbulo, del anexo y de la página suelta de Internet: (bloque, título).
SECCIONES_ESPECIALES = {
    '1.1': (1, 'Programa electoral a la vasca'),
    '1.2': (1, 'Vascos en sintonía con otros ciudadanos y pueblos'),
    '4.8': (4, 'Internet'),
    '5.1': (5, 'Compromisos comunes en el ámbito de la plurinacionalidad'),
    '5.2': (5, 'Compromisos comunes en los ámbitos de la pluriculturalidad y el plurilingüismo'),
}
# Capítulos con texto propio que es una medida y no solo una introducción (además de 2.2, que no tiene apartados).
CAP_MEDIDA = {
    '2.4': 'Agricultura y pesca: planteamiento general',
    '2.5': 'Transportes e infraestructuras: planteamiento general',
    '3.7': 'Radiotelevisiones públicas: planteamiento general',
}

# Apartados que son historia o diagnóstico, sin propuesta: no se cuentan (código del PDF).
SIN_MEDIDA = {'1.1.1', '1.1.2', '1.1.3', '1.1.4', '1.1.4.a', '1.1.4.b', '1.2.2', '2.1.1', '2.1.2'}

CATEGORIA_CAPITULO = {
    '1.1': 'territorio', '1.2': 'territorio', '1.3': 'fiscalidad', '1.4': 'exterior', '2.1': 'administracion',
    '2.2': 'fiscalidad', '2.3': 'innovacion', '2.4': 'rural', '2.5': 'infraestructuras', '2.6': 'energia',
    '3.1': 'social', '3.2': 'social', '3.3': 'sanidad', '3.4': 'administracion', '3.5': 'educacion',
    '3.6': 'identidad', '3.7': 'democracia',
}
CATEGORIA_CODIGO = {
    '1.3.5': 'territorio', '1.3.6': 'infraestructuras', '1.3.7': 'exterior',
    '2.3.1.d': 'exterior', '2.3.2': 'empleo', '2.3.3': 'administracion', '2.3.4': 'energia', '2.3.4.a': 'energia',
    '2.3.4.b': 'energia', '2.3.4.c': 'energia', '2.3.4.d': 'energia', '2.3.5': 'empleo', '2.3.6': 'social',
    '2.3.7': 'empleo',
    '2.6.3': 'exterior', '2.6.4.a': 'infraestructuras', '2.6.4.g': 'rural', '2.6.4.h': 'infraestructuras',
    '2.6.4.j': 'infraestructuras', '2.6.4.k': 'administracion',
    '3.1.3': 'empleo', '3.2.2.d': 'sanidad', '3.2.2.f': 'familia', '3.2.2.h': 'exterior', '3.2.2.j': 'inmigracion',
    '3.4.1': 'administracion', '3.4.2': 'justicia', '3.4.3': 'democracia', '3.5.3.c': 'innovacion',
    '3.5.3.d': 'innovacion', '3.6.3': 'social', '3.6.4': 'social', '3.7.3': 'identidad',
}
CATEGORIA_ESPECIAL = {
    'Estabilidad política base del crecimiento económico': 'territorio',
    'Votar: un compromiso ineludible para los nacionalistas vascos': 'democracia',
    'Participación institucional en sintonía con los comportamientos sociales de los vascos': 'territorio',
    'Vascos en sintonía con otros ciudadanos y pueblos': 'territorio',
    'Estado plurinacional, pluricultural y plurilingüe': 'territorio',
    'Nueva cultura política, nuevo Estado': 'territorio',
    'Acción parlamentaria articulada': 'democracia',
}

# Nombres propios que se pierden al pasar un título de mayúsculas a frase.
PROPIOS = [
    ('euzkadi', 'Euzkadi'), ('gernika', 'Gernika'), ('eaj-pnv', 'EAJ-PNV'), ('estado', 'Estado'),
    ('navarra', 'Navarra'), ('uned', 'UNED'), ('rtve', 'RTVE'), ('unión europea', 'Unión Europea'),
    ('estatuto', 'Estatuto'), ('país vasco', 'País Vasco'), ('pymes', 'PYMES'), ('constitución', 'Constitución'),
    ('eusko tren', 'Eusko Tren'), ('i+d', 'I+D'), ('españa', 'España'),
]


def titulo_frase(texto):
    texto = limpiar(texto).strip().rstrip('.:').strip()
    if texto.isupper():
        texto = texto.lower()
        for mal, bien in PROPIOS:
            texto = re.sub(r'\b%s\b' % re.escape(mal), bien, texto)
    return texto[:1].upper() + texto[1:]


def quitar_codigo(titulo):
    """Quita el código del PDF («1.1.1.-», «a)») del título de un apartado."""
    for patron in (RE_SUBAP, RE_APARTADO, RE_LETRA):
        m = patron.match(titulo)
        if m:
            return m.group(m.lastindex).strip()
    return titulo


def codigo_de(titulo, padre):
    m = RE_SUBAP.match(titulo)
    if m:
        return '.'.join(m.group(i) for i in range(1, 5))
    m = RE_APARTADO.match(titulo)
    if m:
        return '.'.join(m.group(i) for i in range(1, 4))
    m = RE_LETRA.match(titulo)
    if m:
        return f'{padre}.{m.group(1)}'
    return None


def pagina_internet(doc):
    """Página 174: impresión de la web con el apartado «Internet» (sin cabecera ni negritas)."""
    parrafos = []
    for fila in filas_visuales(doc[173]):
        t = re.sub(r'\s+', ' ', fila['texto']).strip()
        if t.startswith(('Página ', 'http')) or t in ('INTERNET', '5/04/02'):
            continue
        if t.startswith('-'):
            parrafos.append('– ' + t.lstrip('-').strip())
        elif not parrafos or parrafos[-1].endswith(('.', ':')):
            parrafos.append(t)
        else:
            parrafos[-1] += ' ' + t
    return [p.replace('por ello el EAJ-PNV', 'Por ello el EAJ-PNV') for p in parrafos]


def extraer(doc):
    """Devuelve (presentación, intros de bloque, secciones, medidas crudas, apartados saltados)."""
    unidades = hojas(tokens(doc))
    presentacion = ''
    secciones = {}
    medidas = []
    intros_bloque = {}
    saltados = []
    cap = None
    padre = None

    def seccion(sid, bloque, titulo, pagina):
        return secciones.setdefault(sid, {'id': sid, 'bloque': bloque, 'titulo': titulo, 'intro': [], 'pagina': pagina})

    for k, u in enumerate(unidades):
        tipo, titulo, pagina = u['tipo'], u['titulo'], u['pagina']
        texto = '\n\n'.join(u['textos']).strip()
        sig = unidades[k + 1] if k + 1 < len(unidades) else None
        if tipo == 'titulo':
            if pagina == 8:
                presentacion = texto
            elif pagina == 168:
                intros_bloque[5] = texto
            cap = padre = None
            continue
        if tipo == 'especial':
            if not texto:
                continue
            if pagina < 16:
                sid = '1.1' if pagina <= 11 else '1.2'
                sec = seccion(sid, 1, SECCIONES_ESPECIALES[sid][1], pagina)
                if titulo.isupper():
                    # «PROGRAMA ELECTORAL A LA VASCA» y «VASCOS EN SINTONÍA…»: su texto introduce la sección.
                    sec['intro'].append(texto)
                    continue
                if titulo == 'vascos':
                    titulo = 'Participación institucional en sintonía con los comportamientos sociales de los vascos'
                titulo = titulo_frase(titulo)
                medidas.append({'seccion': sid, 'bloque': 1, 'pagina': pagina, 'titulo': titulo, 'texto': texto,
                                'categoria': CATEGORIA_ESPECIAL[titulo], 'codigo': None})
            else:
                sid = '5.1' if pagina == 171 else '5.2'
                seccion(sid, 5, SECCIONES_ESPECIALES[sid][1], pagina)
                medidas.append({'seccion': sid, 'bloque': 5, 'pagina': pagina, 'titulo': SECCIONES_ESPECIALES[sid][1],
                                'texto': texto, 'categoria': 'territorio' if sid == '5.1' else 'identidad',
                                'codigo': None})
            continue
        if tipo == 'cap':
            m = RE_CAP.match(titulo)
            cap = f'{m.group(1)}.{m.group(2)}'
            padre = None
            bloque, sid, tit = CAPITULOS[cap]
            sec = seccion(sid, bloque, tit, pagina)
            hijos = bool(sig) and sig['tipo'] in ('apartado', 'letra', 'subap')
            if texto:
                if not hijos:
                    medidas.append({'seccion': sid, 'bloque': bloque, 'pagina': pagina, 'titulo': tit, 'texto': texto,
                                    'categoria': CATEGORIA_CAPITULO[cap], 'codigo': cap})
                elif cap in CAP_MEDIDA:
                    medidas.append({'seccion': sid, 'bloque': bloque, 'pagina': pagina, 'titulo': CAP_MEDIDA[cap],
                                    'texto': texto, 'categoria': CATEGORIA_CAPITULO[cap], 'codigo': cap})
                else:
                    sec['intro'].append(texto)
            continue
        if cap is None:
            continue
        bloque, sid, _ = CAPITULOS[cap]
        if tipo == 'apartado':
            codigo = padre = codigo_de(titulo, None)
        elif tipo == 'subap':
            codigo = codigo_de(titulo, None)
        else:
            codigo = codigo_de(titulo, padre)
        tiene_hijos = tipo == 'apartado' and bool(sig) and sig['tipo'] in ('letra', 'subap')
        if codigo in SIN_MEDIDA or not texto or (tiene_hijos and len(texto) < 300):
            saltados.append((codigo, len(texto)))
            continue
        categoria = CATEGORIA_CODIGO.get(codigo)
        if not categoria and tipo == 'letra':
            categoria = CATEGORIA_CODIGO.get(padre)
        medidas.append({'seccion': sid, 'bloque': bloque, 'pagina': pagina,
                        'titulo': titulo_frase(quitar_codigo(titulo)), 'texto': texto,
                        'categoria': categoria or CATEGORIA_CAPITULO[cap], 'codigo': codigo})
    seccion('4.8', 4, 'Internet', 174)
    medidas.append({'seccion': '4.8', 'bloque': 4, 'pagina': 174, 'titulo': 'Internet',
                    'texto': '\n\n'.join(pagina_internet(doc)), 'categoria': 'innovacion', 'codigo': '4.8'})
    return presentacion, intros_bloque, secciones, medidas, saltados


# Títulos de apartados que el PDF escribe sin tilde o con mayúsculas de más.
TITULOS = {
    'La europa de los pueblos': 'La Europa de los pueblos',
    'Política económica. el entorno y objetivos': 'Política económica: el entorno y objetivos',
    'Politica forestal': 'Política forestal',
    'Politicas culturales para un Estado pluricultural y plurilingue':
        'Políticas culturales para un Estado pluricultural y plurilingüe',
    'Revalorizacion de la formacion profesional': 'Revalorización de la formación profesional',
    'Política lingüística. pluralidad lingüística en una sociedad articulada':
        'Política lingüística: pluralidad lingüística en una sociedad articulada',
    'Seguros Agrarios': 'Seguros agrarios',
    'Política de Recursos Hídricos': 'Política de recursos hídricos',
    'Actuaciones Sectoriales': 'Actuaciones sectoriales en la agricultura',
    'Propuestas de Actuación': 'Propuestas de actuación en energía',
    'Medio Natural': 'Medio natural', 'Medio Urbano': 'Medio urbano', 'Medio Marino': 'Medio marino',
    'Planteamiento': 'Bienestar social: planteamiento',
    'Planteamiento general': 'Medio ambiente: planteamiento general',
    'Actuaciones sectoriales': 'Medio ambiente: actuaciones sectoriales',
    'Energía': 'Medio ambiente: energía',
    'Agua': 'Medio ambiente: agua',
    'Residuos': 'Medio ambiente: residuos',
    'Contaminación atmosférica': 'Medio ambiente: contaminación atmosférica',
    'Áreas de litoral en zona marítimo terrestre': 'Medio ambiente: áreas de litoral en zona marítimo terrestre',
    'Medio natural': 'Medio ambiente: medio natural', 'Medio urbano': 'Medio ambiente: medio urbano',
    'Medio marino': 'Medio ambiente: medio marino',
    'Infraestructuras y obras públicas': 'Medio ambiente: infraestructuras y obras públicas',
    'Organización administrativa': 'Medio ambiente: organización administrativa',
    'Transporte de mercancías peligrosas': 'Medio ambiente: transporte de mercancías peligrosas',
    'Innovación': 'Innovación en la empresa',
    'Calidad': 'Calidad en la empresa',
    'Conocimiento': 'Conocimiento en la empresa',
    'Internacionalización': 'Internacionalización de la empresa',
    'Dependencia': 'Bienestar social: dependencia',
    'Exclusión social': 'Bienestar social: exclusión social',
    'Minusvalías': 'Bienestar social: minusvalías',
    'Drogodependencias': 'Bienestar social: drogodependencias',
    'Personas mayores': 'Bienestar social: personas mayores',
    'Infancia': 'Bienestar social: infancia',
    'Desigualdad social de las mujeres': 'Bienestar social: desigualdad social de las mujeres',
    'Cooperación al desarrollo': 'Bienestar social: cooperación al desarrollo',
    'Voluntariado': 'Bienestar social: voluntariado',
    'Extranjería': 'Bienestar social: extranjería',
    'Proyectos legislativos: Fundaciones, Mecenazgo y Propiedad Intelectual':
        'Proyectos legislativos: fundaciones, mecenazgo y propiedad intelectual',
    'Dimensión industrial de la cultura. Política del libro': 'Dimensión industrial de la cultura y política del libro',
    'Difusión de la cultura': 'Acciones culturales: difusión de la cultura',
    'Patrimonio cultural': 'Acciones culturales: patrimonio cultural',
    'Gestión cultural': 'Acciones culturales: gestión cultural',
    'Red Ferroviaria en velocidad alta, “Nueva Red Ferroviaria Vasca”':
        'Red ferroviaria de alta velocidad: la «Nueva Red Ferroviaria Vasca»',
    'Criterios políticos generales': 'Ferrocarril: criterios políticos generales',
    'Red ferroviaria explotada por Eusko Tren/Ferrocarriles Vascos': 'Ferrocarril: red de Eusko Tren/Ferrocarriles Vascos',
    'Ferrocarriles metropolitanos': 'Ferrocarril: ferrocarriles metropolitanos',
    'Ferrocarriles convencionales de titularidad estatal': 'Ferrocarril: ferrocarriles convencionales de titularidad estatal',
    'Reforma de la Ley Universitaria': 'Universidad: reforma de la Ley Universitaria',
    'UNED': 'Universidad: la UNED',
    'Investigación y Desarrollo (I+D)': 'Universidad: investigación y desarrollo (I+D)',
    'Ciencia y Tecnología, un sector estratégico': 'Universidad: ciencia y tecnología, un sector estratégico',
    'De la cooficialidad nominal a la cooficialidad real': 'Política lingüística: de la cooficialidad nominal a la real',
    'Objetivos para el desarrollo de la realidad plurilingüe del Estado':
        'Política lingüística: objetivos para el desarrollo de la realidad plurilingüe del Estado',
    'Propuestas legislativas': 'Política lingüística: propuestas legislativas',
    'Participación en el consejo': 'Participación en el Consejo de la Unión Europea',
    'El horizonte temporal': 'Europa: el horizonte temporal',
    'Las medidas que deben de acordarse con el Estado': 'Europa: las medidas que deben acordarse con el Estado',
    'Las fases del proceso': 'Paz: las fases del proceso',
}

CFG = {
    'id': 'pnv', 'partido': 'Partido Nacionalista Vasco', 'siglas': 'EAJ-PNV', 'comunidad': 'País Vasco',
    'resultados': ['pnv'], 'color': '#2e8b57', 'colorClaro': '#cbe2d5',
    'programa': 'Programa electoral 2000',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones generales del 12 de marzo de 2000',
    'elecciones': 'Elecciones generales · 12 de marzo de 2000',
    'pdf': '/programas/pnv-programa-12m-2000.pdf',
    'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/pnv2000.pdf',
    'paginas': PAGINAS, 'unidadMedida': 'apartado', 'unidadMedidas': 'apartados',
    'presentacion_titulo': 'Es la hora de la política y de los políticos',
    'observaciones': [
        'El PDF es la copia de la Unitat de Documentació General de la Generalitat Valenciana: una impresión de la web '
        'del partido (eaj-pnv.com, apartado de las elecciones generales de 2000) hecha en abril de 2002. El archivo no '
        'lleva la fecha del programa, que se presentó en la campaña de marzo de 2000.',
        'El programa no numera propuestas. Se recoge como medida cada apartado del índice sin subdivisiones, cada '
        'apartado con letra o subapartado de los que sí las tienen y el texto propio de los capítulos 2.4, 2.5 y 3.7 '
        'cuando precede a sus apartados. Los apartados de historia o diagnóstico (1.1.1 a 1.1.4, 1.2.2, 2.1.1 y '
        '2.1.2 del PDF) no se cuentan como medidas. Los bloques son el preámbulo («Programa electoral a la vasca»), '
        'los Títulos I a III y el anexo, y las secciones son los capítulos del PDF.',
        'La página 174 del PDF es una impresión aparte del apartado «Internet» de la web del partido, sin cabecera ni '
        'numeración: se recoge como la sección 4.8. El anexo (páginas 168 a 173) es la oferta programática conjunta '
        'de BNG, PNV, CDC y UDC como partidos de la Declaración de Barcelona.',
    ],
    'cifras': [
        {'valor': '25 años', 'unidad': 'de horizonte del Concierto', 'texto': 'El nuevo Concierto Económico debe abarcar los próximos 25 años',
         'contexto': 'debe abarcar los próximos 25 años'},
        {'valor': '0,7 %', 'unidad': 'en cooperación al desarrollo', 'texto': 'Subir las aportaciones públicas al Tercer Mundo hasta el 0,7 %',
         'contexto': 'hasta alcanzar el 0’7%'},
        {'valor': '12 %', 'unidad': 'de la energía primaria', 'texto': 'Renovables en al menos el 12 % del consumo de energía primaria en 2010',
         'contexto': 'participación de las energías renovables en un 12% en el consumo de energía primaria al año 2010'},
        {'valor': '8 %', 'unidad': 'del arqueo, cada año', 'texto': 'Plan especial para renovar al menos el 8 % del arqueo de la flota pesquera cada año',
         'contexto': 'renovación anual de al menos el 8% del arqueo actual'},
        {'valor': '10 años', 'unidad': 'de edad media máxima', 'texto': 'Buques pesqueros con una edad media inferior a 10 años en 2006',
         'contexto': 'por debajo de los 10 años en el año 2006'},
    ],
    'cifras_medida': [
        'participación de las energías renovables en un 12% en el consumo de energía primaria para el año 2010',
    ],
    'plazos': [
        {'prueba': 'asumir de manera inmediata y global el conjunto de contenidos competenciales', 'plazo': 'Inmediato',
         'texto': 'Las Comunidades Vasca y Navarra deben asumir de manera inmediata y global el conjunto de contenidos competenciales que les corresponden conforme al Estatuto y Amejoramiento'},
        {'prueba': 'la inmediata puesta en funcionamiento de las superficies obtenidas', 'plazo': 'Inmediato',
         'texto': 'Culminar las obras de ampliación de los puertos de Bilbao y Pasaia y poner de inmediato en funcionamiento las superficies obtenidas'},
        {'prueba': 'requieren de modificación o supresión inmediata', 'plazo': 'Inmediato',
         'texto': 'Modificar o suprimir de inmediato los aspectos del Código Penal que EAJ-PNV considera inaceptables'},
        {'prueba': 'a corto plazo, se tomen medidas necesarias tendentes a la simplificación', 'plazo': 'Corto plazo',
         'texto': 'Que la Administración tome a corto plazo medidas para simplificar y agilizar los trámites de nuevas actividades industriales'},
        {'prueba': 'en esta legislatura trabajaremos para lograr dicho objetivo', 'plazo': 'Esta legislatura',
         'texto': 'Lograr en esta legislatura la transferencia de los seguros agrarios al País Vasco'},
        {'prueba': 'desde comienzos de esta legislatura, se adopten las medidas necesarias', 'plazo': 'Esta legislatura',
         'texto': 'Que desde comienzos de esta legislatura se adopten las medidas para el pleno respeto del autogobierno de Euzkadi en la Unión Europea'},
        {'prueba': 'doce compromisos que esta organización propone para esta legislatura', 'plazo': 'Esta legislatura',
         'texto': 'Hacer suyos los doce compromisos de derechos humanos que se proponen para esta legislatura'},
        {'prueba': 'conllevará, a medio plazo, la desaparición de los centros regionales', 'plazo': 'Medio plazo',
         'texto': 'La nueva organización territorial de RTVE conllevará, a medio plazo, la desaparición de los centros regionales'},
        {'prueba': 'antes del año 2006, ante un hipotético escenario', 'plazo': 'Antes de 2006',
         'texto': 'Consolidar la reordenación del sector lácteo antes del año 2006'},
        {'prueba': 'por debajo de los 10 años en el año 2006', 'plazo': 'En 2006',
         'texto': 'Bajar de 10 años la edad media de los buques pesqueros en el año 2006'},
    ],
    'ordenPlazos': ['Inmediato', 'Corto plazo', 'Esta legislatura', 'Medio plazo', 'Antes de 2006', 'En 2006'],
    'deroga': {},
}


def orden_seccion(sid):
    return tuple(int(x) for x in sid.split('.'))


def crear_programa(doc):
    presentacion, intros, secciones, crudas, saltados = extraer(doc)
    for m in crudas:
        m['titulo'] = TITULOS.get(m['titulo'], m['titulo'])
    crudas.sort(key=lambda m: (m['bloque'], orden_seccion(m['seccion'])))   # estable: conserva el orden del PDF
    bloques = [{'id': b, 'titulo': t, 'lema': '', 'cita': '', 'intro': intros.get(b, ''), 'pagina': p}
               for b, t, p in BLOQUES]
    lista = []
    for sid in sorted(secciones, key=orden_seccion):
        sec = secciones[sid]
        pagina = next(m['pagina'] for m in crudas if m['seccion'] == sid)
        lista.append({'id': sid, 'bloque': sec['bloque'], 'titulo': sec['titulo'], 'tituloFrase': sec['titulo'],
                      'intro': '\n\n'.join(sec['intro']), 'pagina': pagina, 'subapartados': []})
    medidas = []
    for n, m in enumerate(crudas, 1):
        completo = f"{m['titulo']}. {m['texto']}".strip()
        medidas.append({
            'n': n, 'bloque': m['bloque'], 'seccion': m['seccion'], 'subapartado': None,
            'pagina': m['pagina'], 'titulo': m['titulo'], 'tituloFrase': m['titulo'], 'texto': m['texto'],
            'oculta': False, 'categoria': m['categoria'],
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CFG['cifras']:
        m = buscar(cifra['contexto'])
        c = frase_con(m['_completo'], cifra['contexto'])
        if c not in m['cifras']:
            m['cifras'].append(c)
        cifras.append({**cifra, 'medida': m['n']})
    for prueba in CFG['cifras_medida']:
        m = buscar(prueba)
        c = frase_con(m['_completo'], prueba)
        if c not in m['cifras']:
            m['cifras'].append(c)
    for plazo in CFG['plazos']:
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La medida {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in CFG['deroga'].items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"La medida {m['n']} no dice «derog»"
        m['deroga'] = ley
    for m in medidas:
        del m['_completo']

    vacios = [s['id'] for s in lista if not any(m['seccion'] == s['id'] for m in medidas)]
    assert not vacios, f'Secciones sin medidas: {vacios}'
    assert all(any(m['bloque'] == b['id'] for m in medidas) for b in bloques)
    programa = {
        'id': CFG['id'], 'partido': CFG['partido'], 'siglas': CFG['siglas'], 'comunidad': CFG['comunidad'],
        'resultados': CFG['resultados'], 'color': CFG['color'], 'colorClaro': CFG['colorClaro'], 'vacio': False,
        'programa': CFG['programa'], 'subtitulo': CFG['subtitulo'], 'elecciones': CFG['elecciones'],
        'pdf': CFG['pdf'], 'fuentePdf': CFG['fuentePdf'], 'paginas': CFG['paginas'],
        'unidadMedida': CFG['unidadMedida'], 'unidadMedidas': CFG['unidadMedidas'],
        'observaciones': CFG['observaciones'],
        'presentacion': {'titulo': CFG['presentacion_titulo'], 'texto': presentacion},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in CFG['ordenPlazos'] if any(x['plazo'] == p for x in plazos)],
        'verbos': [], 'bloques': bloques, 'secciones': lista, 'medidas': medidas,
    }
    return programa, saltados


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    doc = fitz.open(args[0])
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    programa, saltados = crear_programa(doc)
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8', newline='\n') as volcado:
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            volcado.write(f"\nNO CONTADOS: {saltados}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                if b['intro']:
                    volcado.write(f"[INTRO]\n{b['intro']}\n")
                for sec in (x for x in programa['secciones'] if x['bloque'] == b['id']):
                    volcado.write(f"\n==== SECCIÓN {sec['id']} {sec['titulo']}\n")
                    if sec['intro']:
                        volcado.write(f"[INTRO]\n{sec['intro']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == sec['id']):
                        volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques, {len(programa['secciones'])} secciones")


if __name__ == '__main__':
    main()
