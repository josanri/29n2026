"""Extrae el programa de Recortes Cero-Grupo Verde para las generales del 20 de diciembre de 2015 (44 páginas).

Estructura del documento (Word convertido a PDF):
- Páginas 1 y 2: portada e «INTRODUCCIÓN» (pasa a `presentacion`).
- Páginas 2 a 9: resumen ejecutivo «Cuatro ejes principales». Se excluye para no duplicar las medidas desarrolladas
  a partir de la página 9.
- Páginas 9 a 28: desarrollo completo de los ejes:
  * «REDISTRIBUIR LA RIQUEZA» (p. 9–23): diez capítulos ordinales («PRIMERO.-» a «DÉCIMO.-»).
  * «DFENSA DE LA SOBERANÍA NACIONAL» (p. 23–25), «AMPLIAR LA DEMOCRACIA» (p. 25–27) y
    «DEFENDER LA LIBRE UNIDAD / UNIDAD EN UN FRENTE AMPLIO» (p. 27–28).
  * «FORO DE INTELECTUALES, ARTISTAS Y PROFESIONALES» (p. 28–30): manifiesto sin medidas, fuera.
- Páginas 30 a 44: «Y + MAS — Anexos al programa de Recortes Cero-Grupo Verde»:
  * Decálogo Verde (p. 30–31, 10 puntos «1º.-» a «10º.-»).
  * Cultura (p. 31–35), Sanidad (p. 35–38, sin el índice previo de 9 líneas de p. 36–37), Educación (p. 38–41,
    ignorando los números pares vacíos de la lista de Word), Ciencia e I+D+i (p. 41–42) y Plan de Ordenación del
    Empleo (p. 43–44).

Uso: python scripts/programas/extract_recortes_cero_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 130

ORDINAL_TITULOS = {
    'PRIMERO': 'Redistribución salarial',
    'SEGUNDO': 'Blindar las pensiones en la Constitución',
    'TERCERO': 'Reforma fiscal progresiva',
    'CUARTO': 'Plan de choque contra el paro',
    'QUINTO': 'Una Gran Banca Pública',
    'SEXTO': 'Revertir los recortes en Sanidad, Educación, Cultura y Ciencia',
    'SÉPTIMO': 'Auditoría y renegociación de la deuda pública',
    'OCTAVO': 'Plan de Urgencia y Solidaridad Social',
    'NOVENO': 'Reducción del gasto superfluo y lucha contra la corrupción',
    'DÉCIMO': 'Política ecológica para el desarrollo sostenible',
}

# Párrafos que cierran una lista de propuestas (vuelven a diagnóstico o cuentas).
CORTES = (
    'La degradación de estos sectores',
    'Sólo suspendiendo el pago de los intereses',
    'El coste total de este Plan de Urgencia',
    'Una reforma fiscal de este tipo',
    'Esto exigiría una inversión mínima',
    'Motivación:',
    '¿Cómo se financia este plan solidario?',
    'Y trabajar por un Frente Amplio de Unidad',
    'La administración central debe garantizar',
    'Avanzar en una sanidad al servicio del pueblo',
    'Asegurar la cobertura del conjunto',
    'Desarrollar todas las capacidades',
    'Desarrollar la democracia sanitaria',
    'Por eso Recortes Cero – Grupo Verde defendemos:',
    'Trabajar permanentemente por fortalecer',
    'PROCEDIMIENTO',
)

# Viñetas descriptivas que no son propuestas (p. 10 resumen de 5 campos, p. 15 lista de sectores, p. 21-22 financiación).
SALTAR_VINETAS = (
    'Sí se puede subir los salarios',
    'Sí se puede garantizar una pensión',
    'Se pueden crear 2 millones de puestos',
    'Se pueden revertir los recortes',
    'Y sí se puede no sólo proteger',
    'La industria agroalimentaria',
    'Las empresas de base tecnológica',
    'En nuevas energías y desarrollo sostenible',
    'Reduciendo un 20% los gastos superfluos',
    'Y completarlo con parte (1.576 millones)',
)

SECCIONES_SANIDAD_INDICE = {
    'Aumentar el personal sanitario',
    'Poner la Asistencia Primaria en el centro',
    'Reducir drásticamente las listas de espera',
    'Crear un tejido farmacéutico español',
    'Por la base desarrollar la I+d+i',
    'Crear una Central de Compras que abarate el gasto farmacéutico',
    'La gestión en manos de los profesionales y el tejido civil',
    'Una Ley contra el delito a la salud que endurezca el castigo',
    'Una Agencia de Evaluación independiente sobre eficacia y seguridad',
}


def lineas_doc(doc):
    filas = []
    for num, pagina in enumerate(doc, 1):
        en_pag = []
        for b in pagina.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in spans).strip()
                if not txt:
                    continue
                s0 = spans[0]
                en_pag.append({
                    'pagina': num, 'x': l['bbox'][0], 'y': l['bbox'][1],
                    'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                    'color': s0['color'], 'texto': txt,
                })
        en_pag.sort(key=lambda f: (f['y'], f['x']))
        filas.extend(en_pag)
    return filas


def presentacion(doc):
    piezas, dentro = [], False
    for f in lineas_doc(doc):
        if f['texto'] == 'INTRODUCCIÓN':
            dentro = True
            continue
        if f['texto'] == 'Cuatro ejes principales':
            break
        if dentro:
            piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_cuerpo = False
    modo = None  # 'general', 'segundo', 'noveno', 'foro', 'decalogo', 'anexo', 'educacion', 'ciencia', 'poe'
    ignorar_hasta_verde = False

    def abrir_apartado(titulo, pagina, nuevo_modo):
        nonlocal modo, actual, ignorar_hasta_verde
        apartados.append({'titulo': titulo, 'pagina': pagina})
        modo, actual, ignorar_hasta_verde = nuevo_modo, None, False

    def abrir_punto(pagina, texto):
        nonlocal actual
        actual = {'apartado': len(apartados), 'pagina': pagina, 'piezas': [texto]}
        puntos.append(actual)

    for f in lineas_doc(doc):
        t = f['texto']
        pag = f['pagina']

        # El cuerpo completo comienza en el segundo «REDISTRIBUIR LA RIQUEZA» (página 9).
        if not en_cuerpo:
            if pag == 9 and f['color'] == 0x8000 and t == 'REDISTRIBUIR LA RIQUEZA':
                en_cuerpo = True
                modo = 'general'
            continue

        # Detectar cambios de apartado principal.
        m_ord = re.match(r'^(PRIMERO|SEGUNDO|TERCERO|CUARTO|QUINTO|SEXTO|SÉPTIMO|OCTAVO|NOVENO|DÉCIMO)\.-', t)
        if m_ord and 'Bold' in f['fuente']:
            clave = m_ord.group(1)
            m_nuevo = 'segundo' if clave == 'SEGUNDO' else ('noveno' if clave == 'NOVENO' else 'general')
            abrir_apartado(ORDINAL_TITULOS[clave], pag, m_nuevo)
            continue

        if f['color'] == 0x8000 and t == 'DFENSA DE LA SOBERANÍA NACIONAL':
            abrir_apartado('Defensa de la soberanía nacional', pag, 'general')
            continue
        if f['color'] == 0x8000 and t == 'AMPLIAR LA DEMOCRACIA':
            abrir_apartado('Ampliar la democracia', pag, 'general')
            continue
        if f['color'] == 0x8000 and t == 'DEFENDER LA LIBRE UNIDAD':
            abrir_apartado('Defender la libre unidad y Frente Amplio', pag, 'general')
            continue
        if f['color'] == 0x8000 and t == 'FORO DE INTELECTUALES, ARTISTAS Y PROFESIONALES':
            modo, actual = 'foro', None
            continue
        if f['color'] == 0x8000 and t == 'Decálogo Verde':
            abrir_apartado('Decálogo verde', pag, 'decalogo')
            continue
        if f['tamano'] == 13.5 and 'Bold' in f['fuente']:
            if t.startswith('Por una Cultura'):
                abrir_apartado(t, pag, 'anexo')
            elif t.startswith('Una Sanidad'):
                abrir_apartado(t, pag, 'sanidad')
            elif t.startswith('Por una Educación'):
                abrir_apartado(t, pag, 'educacion')
            elif t.startswith('Un plan para mejorar la ciencia'):
                abrir_apartado('Plan para mejorar la ciencia española y la inversión en I+D+i', pag, 'ciencia')
            elif t.startswith('Ejes para un Plan de Ordenación'):
                abrir_apartado(t, pag, 'poe')
            continue

        if modo == 'foro' or not apartados:
            continue

        # Modos especiales para apartados sin viñetas (SEGUNDO y NOVENO).
        if modo == 'segundo':
            if t.startswith('Para aplicar esta medida') or t.startswith('La pensión media'):
                if t.startswith('La pensión media'):
                    actual = None
                continue
            if t.startswith('Ninguna pensión') or t.startswith('Recuperar el poder'):
                continue
            if t.startswith('Apoyar todas las iniciativas'):
                abrir_punto(pag, t)
            elif actual is not None:
                actual['piezas'].append(t)
            elif t.startswith('Para recuperar el poder adquisitivo') or 'subirlas progresivamente para que ningún pensionista' in t:
                abrir_punto(pag, 'Subir progresivamente las pensiones para que ningún pensionista cobre menos de 1.000 euros al mes al final de la legislatura y recuperar el poder adquisitivo perdido desde el inicio de la crisis, destinando 12.700 millones de euros anuales procedentes de la Reforma Fiscal Progresiva.')
                actual = None
            continue

        if modo == 'noveno':
            if t.startswith('Exigimos una auditoria independiente'):
                abrir_punto(pag, t)
            elif t.startswith('Pero, con los datos que disponemos'):
                abrir_punto(pag, t)
            elif t.startswith('Sólo con este ahorro'):
                actual = None
            elif actual is not None:
                actual['piezas'].append(t)
            continue

        if modo == 'decalogo':
            if re.match(r'^\d+º\.-?', t) and 'Bold' in f['fuente']:
                abrir_punto(pag, re.sub(r'^\d+º\.-\s*|\d+º\.\s*', '', t))
            elif actual is not None:
                actual['piezas'].append(t)
            continue

        if modo == 'ciencia':
            if t.startswith('Motivación:'):
                actual = None
                modo = 'foro'
                continue
            if re.match(r'^\d+\.\s+\S', t) and f['x'] > 95:
                abrir_punto(pag, re.sub(r'^\d+\.\s+', '', t))
            elif actual is not None and f['x'] > 110:
                actual['piezas'].append(t)
            continue

        if modo == 'poe':
            if re.match(r'^\d+\.?-\s*\S', t):
                abrir_punto(pag, re.sub(r'^\d+\.?-\s*', '', t))
            elif t.startswith(('Fase de ingreso.', 'Fase de análisis', 'Fase de asesoramiento.', 'Seguimiento.')):
                abrir_punto(pag, t)
            elif t == 'PROCEDIMIENTO':
                actual = None
            elif actual is not None:
                actual['piezas'].append(t)
            continue

        # Cortes comunes a general, anexo, sanidad y educacion.
        if any(t.startswith(c) for c in CORTES):
            actual = None
            if modo == 'sanidad' and t.startswith('Avanzar en una sanidad'):
                ignorar_hasta_verde = True
            continue

        # Subtítulos internos en verde o todo mayúsculas en negrita (Cultura / Educación / Sanidad).
        if f['color'] == 0x8000:
            actual = None
            ignorar_hasta_verde = False
            continue
        if modo == 'anexo' and 'Bold' in f['fuente'] and t.isupper() and len(t) > 15:
            actual = None
            continue
        if modo == 'sanidad' and ignorar_hasta_verde:
            continue

        # Educación mezcla viñetas «–» / «-» y lista numerada (con números pares vacíos de Word).
        if modo == 'educacion':
            if re.match(r'^\d{1,2}\.$', t) and f['x'] < 110:
                continue
            if re.match(r'^\d+\.\s*[–-]?\s*\S', t) and f['x'] > 95:
                abrir_punto(pag, re.sub(r'^\d+\.\s*[–-]?\s*', '', t))
                continue
            if re.match(r'^[–-]\s*\S', t):
                abrir_punto(pag, re.sub(r'^[–-]\s*', '', t))
                continue
            if actual is not None:
                actual['piezas'].append(t)
            continue

        # General, Cultura y Sanidad: propuestas encabezadas por «–» o «-».
        if re.match(r'^[–-]\s*\S', t):
            limpio = re.sub(r'^[–-]\s*', '', t)
            if any(limpio.startswith(s) for s in SALTAR_VINETAS):
                actual = None
                continue
            if modo == 'sanidad' and limpio in SECCIONES_SANIDAD_INDICE:
                actual = None
                continue
            abrir_punto(pag, limpio)
        elif actual is not None:
            # Limpiar punto suelto en línea propia (p. 32).
            if t == '.':
                actual['piezas'][-1] = actual['piezas'][-1].rstrip() + '.'
            else:
                actual['piezas'].append(t)

    # Limpiar algún error tipográfico de espacio pegado («de1.000») y guion final de inciso («Educación-»).
    for p in puntos:
        p['piezas'] = [z.replace('de1.000', 'de 1.000').replace('Educación-', 'Educación –') for z in p['piezas']]

    return apartados, puntos


CFG = {
    'id': 'recortes-cero', 'partido': 'Recortes Cero-Grupo Verde', 'siglas': 'Recortes Cero-GV',
    'resultados': ['x-recortes-ce'],
    'color': '#00843d', 'claro': '#bfe0ce',
    'programa': 'Programa Generales 2015',
    'subtitulo': 'La candidatura de la #RedistribucionDeLaRiqueza',
    'elecciones': 'Elecciones generales · 20 de diciembre de 2015',
    'pdf': '/programas/recortes-cero-programa-20d-2015.pdf', 'paginas': 44, 'fecha': '2015-12-10',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/cortes_generales/2015/recortescero_generales2015.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'El PDF abre con un resumen de los «Cuatro ejes principales» (páginas 2 a 9) y desarrolla el mismo programa '
        'completo a partir de la página 9; se extrae la versión desarrollada y los anexos («Y + MAS», páginas 30 a 44) '
        'para no duplicar medidas.',
        'No se incluyen el resumen inicial, el manifiesto del Foro de Intelectuales, Artistas y Profesionales '
        '(páginas 28 a 30), el índice previo de nueve líneas del anexo de Sanidad ni los párrafos de diagnóstico.',
        'En los apartados sin viñetas (pensiones y gasto superfluo) se recogen sus párrafos de propuesta; en el anexo '
        'de Educación se omiten los números pares en blanco de la lista del documento original.',
    ],
    'categorias': {
        1: 'empleo', 2: 'social', 3: 'fiscalidad', 4: 'empleo', 5: 'innovacion',
        6: 'sanidad', 7: 'fiscalidad', 8: 'social', 9: 'administracion', 10: 'energia',
        11: 'exterior', 12: 'democracia', 13: 'territorio', 14: 'energia', 15: 'identidad',
        16: 'sanidad', 17: 'educacion', 18: 'innovacion', 19: 'empleo',
    },
    'excepciones': {
        'administracion': [2, 3, 56],
        'educacion': [24, 25],
        'innovacion': [26],
        'identidad': [27, 60],
        'energia': [31, 32],
        'vivienda': [33, 34],
        'defensa': [44, 45],
        'democracia': [46, 61],
        'justicia': [50, 53],
        'seguridad': [51, 52],
        'rural': [64, 68],
        'infraestructuras': [65, 69],
        'fiscalidad': [75, 76, 78],
        'inmigracion': [93],
    },
    'cifras': [
        {'valor': '1.000 €', 'unidad': 'netos al mes', 'texto': 'salario mínimo y pensión mínima al final de la legislatura',
         'contexto': 'salario Mínimo Interprofesional de 1.000 euros'},
        {'valor': '10.000 €', 'unidad': 'al mes', 'texto': 'tope salarial máximo general (5.000 € para altos cargos públicos)',
         'contexto': 'tope salarial máximo de 10.000 euros'},
        {'valor': '50 %', 'unidad': 'en Sociedades', 'texto': 'para bancos, monopolios y multinacionales',
         'contexto': 'multinacionales al 50% sobre beneficios'},
        {'valor': '75 %', 'unidad': 'tipo máximo IRPF', 'texto': 'para rentas anuales superiores a 500.000 euros',
         'contexto': 'llegar al 75% a las grandes fortunas'},
        {'valor': '100.000 M€', 'unidad': 'para 2 M empleos', 'texto': 'Fondo Especial de Fomento del Empleo financiado por Bankia Pública y la banca',
         'contexto': 'Fomento del Empleo de 100.000 millones de euros'},
        {'valor': '2,9 %', 'unidad': 'del PIB en 5 años', 'texto': 'inversión pública en I+D+i desde el 1,24 % actual',
         'contexto': 'hasta un 2,9% en 5 años'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Regreso de tropas en el exterior y condiciones del referéndum de la OTAN',
         'prueba': 'Regreso inmediato de las tropas españolas'},
        {'plazo': 'Inmediato', 'texto': 'Rebaja del IVA cultural del 21 % al 8 %',
         'prueba': 'Reducción inmediata del IVA cultural del 21 al 8%'},
        {'plazo': 'En 5 años', 'texto': 'Duplicar las becas educativas',
         'prueba': 'duplicarlas en el plazo de cinco años.'},
        {'plazo': 'En 5 años', 'texto': 'Elevar la inversión pública en I+D+i al 2,9 % del PIB',
         'prueba': 'hasta un 2,9% en 5 años'},
        {'plazo': 'Para 2020', 'texto': 'Reducir un 30 % los gases de efecto invernadero',
         'prueba': 'gases de efecto invernadero para el 2020'},
        {'plazo': 'Al final de la legislatura', 'texto': 'Pensión mínima de 1.000 euros',
         'prueba': 'menos de 1.000 euros al mes al final de la legislatura'},
    ],
    'orden_plazos': ['Inmediato', 'Para 2020', 'Al final de la legislatura', 'En 5 años'],
    'deroga': {
        'Derogación de las leyes e instrumentos fiscales': 'Leyes fiscales que favorecen a multinacionales',
        'Derogar las reformas laborales de Zapatero y Rajoy': 'Reformas laborales de Zapatero y Rajoy',
        'derogar las leyes que limitan o recortan el desarrollo': 'Reforma Energética de Rajoy y el «impuesto al sol»',
        'Derogación del acuerdo que permite a EEUU': 'Acuerdo del escudo antimisiles en Rota',
        'Derogacion de la Ley de Seguridad Ciudadana': 'Ley de Seguridad Ciudadana (Ley Mordaza)',
        'Derogación de la Ley de Propiedad Intelectual': 'Ley de Propiedad Intelectual',
        'Derogación de la actual Ley de Comunicación Audiovisual': 'Ley de Comunicación Audiovisual',
        'Derogacion de la reforma Wert': 'Reforma educativa Wert (LOMCE)',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
