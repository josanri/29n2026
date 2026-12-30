"""Extrae el programa completo de Izquierda Unida para las elecciones europeas (25M 2014, 80 páginas).

Maquetación del PDF (InDesign, tipografías Stag y TradeGothicNextLTPro):
- Páginas 1 a 4: portada, créditos e índice.
- Páginas 5 a 80: 7 bloques temáticos (`Stag-Medium` 24-35 pt blanco `0xffffff`) con análisis y
  secciones (`TradeGothicNextLTPro-BdCn` 15 pt) que agrupan propuestas en viñeta `−` (`x ≈ 68`, texto
  en `x ≈ 82.2`) y sublistas puntuales `·` (`x ≈ 85`, texto en `x ≈ 99.2`).
  Los párrafos narrativos al margen (`x < 75`) y los subtítulos cierran la viñeta anterior.

Uso: python scripts/programas/extract_iu_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

LIGADURAS = str.maketrans({
    '\ufb00': 'ff',
    '\ufb01': 'fi',
    '\ufb02': 'fl',
    '\ufb03': 'ffi',
    '\ufb04': 'ffl',
})

SECCION_CATEGORIA = {
    '1. EMPLEO': 'empleo',
    '2. FISCALIDAD': 'fiscalidad',
    '3. EL SISTEMA FINANCIERO': 'administracion',
    '4. NUEVO MODELO PRODUCTIVO': 'innovacion',
    '2. UNA DEMOCRACIA REAL': 'democracia',
    '1. POR UNA EUROPA LAICA': 'democracia',
    '2. POR UNA EUROPA LIBRE DE FASCISMOS': 'identidad',
    '3. MIGRACIONES': 'inmigracion',
    '1. UNA EDUCACIÓN PÚBLICA': 'educacion',
    '2. UNIVERSIDAD': 'educacion',
    '3. I+D+I': 'innovacion',
    '4. SALUD': 'sanidad',
    '5. CONTRA LA POBREZA': 'social',
    '6. VIVIENDA Y CIUDAD SOSTENIBLE': 'vivienda',
    '7. JUSTICIA': 'justicia',
    '1. ORDENACIÓN DEL TERRITORIO': 'territorio',
    '2. TRANSPORTE E INFRAESTRUCTURAS': 'infraestructuras',
    '3. ENERGÍA': 'energia',
    '4. AGUA': 'infraestructuras',
    '5. PRESERVAR LA BIODIVERSIDAD': 'energia',
    '6. PESCA': 'rural',
    '7. RESIDUOS': 'energia',
    '8. DERECHOS DE LOS ANIMALES': 'rural',
    '1. OTRA POLÍTICA AGRARIA': 'rural',
    '2. ATENDER A LOS SECTORES EN CRISIS': 'rural',
    '1. DEMANDAS FEMINISTAS': 'social',
    '2. DERECHOS POLÍTICOS': 'democracia',
    '3. DERECHOS SOCIALES Y ECONÓMICOS': 'social',
    '4. ERRADICACIÓN DE LA VIOLENCIA': 'seguridad',
    '5. DERECHOS SEXUALES': 'sanidad',
    '6. PROPUESTAS PARA LA IGUALDAD': 'social',
    'IGUALDAD LGTBI': 'social',
    'CULTURA': 'identidad',
    'COMUNICACIÓN': 'identidad',
    '1. LA PAZ, LA COOPERACIÓN': 'exterior',
    '2. SOLIDARIDAD Y COOPERACIÓN': 'exterior',
    '3. POLÍTICA EXTERIOR': 'exterior',
    '4. PAZ Y DESARME': 'defensa',
}


def limpiar_lig(texto):
    return texto.translate(LIGADURAS)


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = limpiar_lig(''.join(x['text'] for x in s)).strip()
            if not txt or l['bbox'][1] < 35 or l['bbox'][1] > 775:
                continue
            raw.append((
                l['bbox'][1],
                l['bbox'][0],
                round(s[0]['size'], 1),
                s[0]['color'],
                s[0]['font'],
                txt,
            ))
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
        es_bullet = g[0][5] == '−' and g[0][1] < 75
        es_sub = g[0][5] == '·' and 75 <= g[0][1] <= 92
        piezas = [r[5] for r in g]
        if es_bullet:
            piezas = [p for p in piezas[1:]] if piezas[0] == '−' else piezas
            x_texto = g[1][1] if len(g) > 1 else g[0][1]
        elif es_sub:
            piezas = [p for p in piezas[1:]] if piezas[0] == '·' else piezas
            x_texto = g[1][1] if len(g) > 1 else g[0][1]
        else:
            x_texto = g[0][1]
        texto = ' '.join(piezas).strip()
        if not texto:
            continue
        filas.append({
            'y': g[0][0],
            'x': x_texto,
            'tamano': g[0][2],
            'color': g[0][3],
            'fuente': g[0][4],
            'es_bullet': es_bullet,
            'es_sub': es_sub,
            'texto': texto,
        })
    return filas


def cat_de_seccion(sec_titulo):
    up = sec_titulo.upper()
    for prefijo, cat in SECCION_CATEGORIA.items():
        if up.startswith(prefijo):
            return cat
    return None


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_bloque = False
    sec_titulo = ''
    excepciones = {}

    for numero in range(5, len(doc) + 1):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            # Portadilla de bloque (Stag-Medium blanco >= 24 pt)
            if f['tamano'] >= 24.0 and f['color'] == 0xffffff and 'Stag' in f['fuente']:
                if not en_bloque:
                    apartados.append({'titulo': t, 'pagina': numero})
                    en_bloque = True
                else:
                    apartados[-1]['titulo'] += ' ' + t
                actual = None
                sec_titulo = ''
                continue
            en_bloque = False

            # Cabecera de página repetida (Stag-Light rojo 19 pt)
            if f['tamano'] == 19.0 and f['color'] == 0xcf102d:
                continue

            # Sección de grupo (Stag-Light negro 19 pt) o sección numerada (15 pt)
            if f['tamano'] == 19.0 and f['color'] == 0x231f20:
                if t in ('IGUALDAD LGTBI', 'CULTURA', 'COMUNICACIÓN'):
                    sec_titulo = t
                actual = None
                continue
            if f['tamano'] == 15.0 and f['color'] == 0x231f20:
                sec_titulo = t
                actual = None
                continue

            # Subtítulos en negrita o 12 pt rompen la viñeta en curso
            if f['tamano'] >= 11.0 or ('Bd' in f['fuente'] and f['x'] < 75):
                actual = None
                continue

            if not apartados:
                continue

            if f['es_bullet']:
                if t == 'Ferrocarril':
                    actual = None
                    continue
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
                cat = cat_de_seccion(sec_titulo)
                if cat:
                    excepciones.setdefault(cat, []).append(len(puntos))
            elif f['es_sub'] and actual is not None:
                actual['piezas'].append('— ' + t)
            elif actual is not None and f['tamano'] == 9.5:
                # Las líneas al margen izquierdo (< 75) son prosa narrativa, no continuación de viñeta.
                if f['x'] < 75:
                    actual = None
                else:
                    actual['piezas'].append(t)

    CFG['excepciones'] = excepciones
    return apartados, puntos


CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'resultados': ['LA IZQUIERDA PLURAL'],
    'color': '#d81e28', 'claro': '#f4b7ba',
    'programa': 'Programa para las Elecciones Europeas 2014',
    'subtitulo': 'Programa electoral de Izquierda Unida para las elecciones al Parlamento Europeo del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/iu-europeas-2014.pdf', 'paginas': 80, 'fecha': '2014-05-01',
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2020/11/PROGRAMA-ELECTORAL-IU-EUROPEAS-2014.pdf',
    'unidad': 'medida', 'presentacion': lambda _d: '',
    'presentacion_titulo': 'Programa para las Elecciones Europeas 2014',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 7 bloques del programa electoral de Izquierda Unida para las elecciones europeas del 25M de 2014.',
    ],
    'categorias': {
        1: 'empleo',
        2: 'democracia',
        3: 'educacion',
        4: 'energia',
        5: 'social',
        6: 'identidad',
        7: 'exterior',
    },
    'excepciones': {},
    'cifras': [
        {
            'valor': '60 %',
            'unidad': 'del salario medio como salario mínimo europeo',
            'texto': 'Directiva sobre salario mínimo europeo con revalorización progresiva',
            'contexto': '60% del salario medio',
        },
        {
            'valor': '3 %',
            'unidad': 'del PIB en crecimiento sostenible y creación de empleo',
            'texto': 'Inversión pública europea y Fondo Social Europeo',
            'contexto': '3% del PIB en crecimiento sostenible',
        },
        {
            'valor': '35 horas',
            'unidad': 'semanales de jornada normal de trabajo',
            'texto': 'Limitación por directiva europea sin reducción salarial',
            'contexto': '35 horas en cómputo semanal',
        },
        {
            'valor': '5 %',
            'unidad': 'participación mínima por socio en las SICAV',
            'texto': 'Regulación europea para impedir el uso elusivo de las SICAV',
            'contexto': 'inferior al 5% del capital',
        },
        {
            'valor': '13 años',
            'unidad': 'de escolarización obligatoria en toda la UE',
            'texto': 'Período obligatorio de escolarización para la enseñanza básica',
            'contexto': 'duración de al menos trece años',
        },
        {
            'valor': '0,7 %',
            'unidad': 'de los presupuestos de educación para cooperación',
            'texto': 'Proyectos educativos en países empobrecidos',
            'contexto': '0,7% de los presupuestos de educación',
        },
        {
            'valor': '30 %',
            'unidad': 'de las mercancías terrestres transportadas por tren en 2020',
            'texto': 'Cumplimiento del Libro Blanco del Transporte de 2001',
            'contexto': 'al menos el 30% de todas las mercancías',
        },
        {
            'valor': '30 %',
            'unidad': 'menos de emisiones globales para 2020 (80 % para 2050)',
            'texto': 'Reducción vinculante de emisiones contaminantes',
            'contexto': 'un 30% para el 2020',
        },
        {
            'valor': '25 %',
            'unidad': 'de energías renovables para 2020',
            'texto': 'Aumento del uso de energías renovables en la UE',
            'contexto': 'al menos un 25% para el 2020',
        },
        {
            'valor': '25 %',
            'unidad': 'menos de consumo de energía primaria para 2020',
            'texto': 'Ahorro y mejora de la eficiencia energética en un 2 % anual',
            'contexto': 'energía primaria un 25% para el 2020',
        },
        {
            'valor': '20 %',
            'unidad': 'de ecosistemas marinos protegidos frente a la pesca',
            'texto': 'Creación de santuarios marinos para regenerar los caladeros',
            'contexto': 'protección del 20% de los ecosistemas marinos',
        },
        {
            'valor': '4 %',
            'unidad': 'de IVA cultural armonizado en la UE',
            'texto': 'Reducción del IVA cultural y homogeneización europea',
            'contexto': 'IVA cultural al 4%',
        },
        {
            'valor': '0,7 %',
            'unidad': 'en Ayuda Oficial al Desarrollo en la legislatura',
            'texto': 'Desarrollo presupuestario de la cooperación internacional',
            'contexto': 'hasta lograr el 0,7% en esta legislatura',
        },
    ],
    'plazos': [
        {
            'plazo': '2020',
            'texto': 'Aumentar el uso de energías renovables al menos un 25 % para 2020',
            'prueba': 'al menos un 25% para el 2020',
        },
        {
            'plazo': '2050',
            'texto': 'Reducir las emisiones globales un 30 % para 2020 y al menos un 80 % para 2050',
            'prueba': 'al menos un 80% para el 2050',
        },
    ],
    'orden_plazos': ['2020', '2050'],
    'deroga': {
        'derogación de la Directiva 2011/24/UE': 'Directiva 2011/24/UE sobre asistencia sanitaria transfronteriza',
        'Derogación de la Ley de flexibilización del mercado del alquiler': 'Ley de flexibilización del mercado del alquiler',
        'Derogar las reformas legislativas regresivas': 'Reformas legislativas regresivas de la UE sobre derechos fundamentales',
        'Derogar las “listas de terroristas”': 'Listas de terroristas de la UE elaboradas sin criterios judiciales',
        'derogando, por tanto, la Directiva 440/1991': 'Directiva 91/440/CEE de liberalización ferroviaria',
        'Derogación de la legislación sobre animales potencialmente peligrosos': 'Legislación sobre animales potencialmente peligrosos',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
