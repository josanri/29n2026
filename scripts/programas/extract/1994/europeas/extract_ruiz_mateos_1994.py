"""Extrae el programa de la Agrupación Ruiz-Mateos para las europeas del 12 de junio de 1994 al esquema compartido.

El documento es un folleto de 29 páginas escaneado por la Biblioteca del Senado (signatura C-80-1), sin capa de
texto. El texto sale de la transcripción revisada a mano contra el escaneo,
`scripts/data/1994/europeas/ruiz-mateos-transcripcion.txt` (una línea por línea impresa, «## n» abre la página n
del PDF y una línea en blanco separa dos párrafos). El PDF publicado tiene esa transcripción como capa de texto
invisible (`scripts/ocr_text_layer.py`).

Estructura del folleto (páginas del PDF):
  1-3    Portada, contraportada interior y «Guion».
  4-5    Presentación.
  6-18   «Medidas»: once medidas numeradas «1.ª» … «11.ª». La 11.ª tiene doce letras a) … l).
  18-19  «Plan de choque»: quince puntos «1.º» … «15.º».
  20-22  Reflexión final. 23 Contacto. 24-25 Declaración de París. 26-27 Candidatura. 28 Recapitulación.

Propuestas: cada medida de la 1.ª a la 10.ª, cada letra de la 11.ª y cada punto del plan de choque (37).
El título de una medida sin título propio es una frase corta con sus palabras.

Uso:
  python scripts/extract_ruiz_mateos_1994.py [pdf] [out] [--depurar <archivo>]
"""
from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
DEFAULT_PDF = ROOT / 'public/1994/europeas/programas/ruiz-mateos-programa-12j-1994.pdf'
DEFAULT_OUT = ROOT / 'src/data/1994/europeas/programas/ruiz-mateos.json'
TRANSCRIPCION = ROOT / 'scripts/data/1994/europeas/ruiz-mateos-transcripcion.txt'
CATALOGO = 'https://www.senado.es/proc/opac'
PAGINAS = 29
TOTAL_MEDIDAS = 37

BLOQUES = [
    {'id': 1, 'titulo': 'Medidas', 'lema': 'España para los españoles. Trabajo para todos', 'cita': '', 'pagina': 6},
    {'id': 2, 'titulo': 'Plan de choque', 'lema': '', 'cita': '', 'pagina': 18},
]
SECCIONES = [
    {'id': '1.1', 'bloque': 1, 'titulo': 'Europa, economía y Estado', 'tituloFrase': 'Europa, economía y Estado',
     'pagina': 6, 'medidas': [str(n) for n in range(1, 11)]},
    {'id': '1.2', 'bloque': 1, 'titulo': 'La regeneración de la vida social y democrática',
     'tituloFrase': 'Regeneración de la vida social y democrática', 'pagina': 16,
     'medidas': [f'11{letra}' for letra in 'abcdefghijkl']},
    {'id': '2.1', 'bloque': 2, 'titulo': 'Plan de choque', 'tituloFrase': 'Plan de choque', 'pagina': 18,
     'medidas': [f'p{n}' for n in range(1, 16)]},
]

# Código de la medida en el folleto → (título, categoría). «1»…«10»: medidas 1.ª…10.ª; «11a»…: letras de la 11.ª;
# «p1»…: puntos del plan de choque. La taxonomía no tiene una categoría de economía general: la política
# monetaria y comercial va a «exterior» cuando trata de la Unión Europea o del cambio, y a «innovacion» si no.
MEDIDAS = {
    '1': ('Rechazo por referéndum del Tratado de Maastricht', 'exterior'),
    '2': ('La retirada del Mercado Común', 'exterior'),
    '3': ('Renegociar desde fuera una reincorporación que proteja a las empresas', 'exterior'),
    '4': ('Plena soberanía para el Parlamento español y capacidad legislativa para el de Estrasburgo', 'exterior'),
    '5': ('Una Europa de las Naciones: la Declaración de París', 'exterior'),
    '6': ('Una legislación europea y española para el desarrollo y el pleno empleo', 'empleo'),
    '7': ('Vincular las cuotas de la Seguridad Social a la jubilación con fondos de inversión', 'social'),
    '8': ('Un proteccionismo consciente, moderado y gradual para las empresas', 'innovacion'),
    '9': ('Una ley para la conversión de la Deuda Pública', 'administracion'),
    '10': ('Incentivos fiscales para sacar al mercado los pisos desocupados', 'vivienda'),
    '11a': ('Lucha contra la droga y desintoxicación no penal de los jóvenes', 'seguridad'),
    '11b': ('Más seguridad ciudadana y rechazo del tratado de Schengen', 'seguridad'),
    '11c': ('Listas abiertas, fin de la financiación estatal de los partidos y dos reelecciones como máximo', 'democracia'),
    '11d': ('Independencia de jueces y fiscales y procesos judiciales más rápidos', 'justicia'),
    '11e': ('Triplicar el presupuesto de la Iglesia Católica', 'identidad'),
    '11f': ('Cuidar los transportes públicos y las empresas españolas de servicios', 'infraestructuras'),
    '11g': ('Evitar los monopolios de los medios informativos', 'democracia'),
    '11h': ('Llevar a los políticos corruptos a la cárcel', 'justicia'),
    '11i': ('Más gasto en investigación médica, educación y cultura, y carreras de cinco cursos', 'educacion'),
    '11j': ('Ayudar a las familias y a las mujeres solteras para evitar los abortos', 'familia'),
    '11k': ('Poner coto a las músicas agresivas', 'identidad'),
    '11l': ('Combatir la xenofobia y el racismo con el Derecho Natural', 'social'),
    'p1': ('Reducción de las cuotas de la Seguridad Social, del IRPF y del IVA', 'fiscalidad'),
    'p2': ('Reducción de los intereses bancarios en torno al 6 %', 'innovacion'),
    'p3': ('Aranceles proteccionistas y campaña «Compre español»', 'exterior'),
    'p4': ('Reducción del precio de la gasolina con menos impuestos', 'fiscalidad'),
    'p5': ('Colocación del dólar a 180 pesetas', 'exterior'),
    'p6': ('Moderación salarial y seguridad en el empleo', 'empleo'),
    'p7': ('Derogación del Decreto-Ley Boyer sobre alquileres y horarios comerciales', 'vivienda'),
    'p8': ('Privatización de empresas públicas sin monopolios ni venta al extranjero', 'administracion'),
    'p9': ('Conversión de la Deuda Pública en deuda a muy largo plazo', 'administracion'),
    'p10': ('Triplicar la ayuda presupuestaria a la Iglesia Católica', 'identidad'),
    'p11': ('Pisos desocupados al mercado, suelo municipal y préstamos para construir', 'vivienda'),
    'p12': ('Tres líneas de alta velocidad, plan hidrográfico, reforestación y puente sobre el Estrecho', 'infraestructuras'),
    'p13': ('Referéndum sobre Maastricht y sobre el GATT', 'exterior'),
    'p14': ('Seguir en el Parlamento de Estrasburgo, libres de Bruselas y con la peseta', 'exterior'),
    'p15': ('Reivindicación de Gibraltar y máxima vinculación de Andorra a España', 'exterior'),
}

# Solo los compromisos cuantificados: (código, valor, unidad, texto, cita literal de la medida).
CIFRAS = [
    ('p2', '6', '%', 'Interés bancario en torno al que se quiere bajar', 'en torno al 6%'),
    ('p5', '180', 'pesetas', 'Cambio del dólar que se fija como objetivo', 'Colocación del dolar a 180 pesetas'),
    ('1', '180', 'pesetas', 'Cambio del dólar que la medida 1.ª considera necesario', 'el dólar tendrá que llegar a 180 ptas.'),
    ('p10', '×3', 'ayuda', 'Ayuda presupuestaria a la Iglesia Católica', 'Aumentar hasta triplicar la ayuda presupuestaria'),
    ('11e', '×3', 'presupuesto', 'Presupuesto de la Iglesia Católica', 'triplicando su presupuesto'),
    ('p12', '3', 'líneas', 'Vías férreas de alta velocidad', 'Construcción de tres vías férreas de alta velocidad'),
    ('11c', '2', 'reelecciones', 'Límite de reelecciones de los presidentes del Gobierno y autonómicos',
     'el límite máximo de dos reelecciones'),
    ('11i', '5', 'cursos', 'Duración de las carreras universitarias', 'volverán a constar de cinco cursos anuales'),
]
PLAZOS = [
    ('8', 'Inmediata', 'Retirar de inmediato el Decreto-Ley Boyer sobre alquileres'),
]
ORDEN_PLAZOS = ['Inmediata']
DEROGA = {
    '8': 'Decreto-Ley Boyer (alquileres)',
    'p7': 'Decreto-Ley Boyer (alquileres y horarios comerciales)',
}
TERRITORIOS = dict(EXTRA_TERRITORIOS)
TERRITORIOS.update({
    'Gibraltar': r'\bGibraltar\b',
    'Andorra': r'\bAndorra\b',
    'Europa del Este': r'\bpa[ií]ses del Este\b|\bEste de Europa\b',
    'Tercer Mundo': r'\bTercer Mundo\b',
})


def leer_transcripcion(path: Path) -> list[tuple[int, str]]:
    """Las líneas con su página; '' marca un cambio de párrafo."""
    lineas: list[tuple[int, str]] = []
    pagina = 0
    for bruta in path.read_text(encoding='utf-8').splitlines():
        marca = re.fullmatch(r'## (\d+)', bruta.strip())
        if marca:
            pagina = int(marca.group(1))
            continue
        if bruta.startswith('#'):
            continue
        lineas.append((pagina, bruta.strip()))
    return lineas


def unir(lineas: list[str]) -> str:
    """Une las líneas impresas en párrafos: guion de fin de línea, viñetas «• » como «– »."""
    parrafos: list[str] = []
    actual = ''
    for linea in lineas + ['']:
        if not linea:
            if actual:
                parrafos.append(actual.strip())
            actual = ''
            continue
        if linea.startswith('• '):
            linea = '– ' + linea[2:]
        if actual.endswith('-') and re.search(r'[a-záéíóúñ]-$', actual):
            actual = actual[:-1] + linea
        elif actual.endswith(' –'):  # «médica –» + «contra el cáncer»: el inciso empieza pegado
            actual = actual + linea
        else:
            actual = f'{actual} {linea}' if actual else linea
    texto = '\n\n'.join(parrafos)
    texto = re.sub(r',(?=[A-Za-záéíóúÁÉÍÓÚ])', ', ', texto)  # «vida,una» «empleados,amas» «Andalucía,sería»
    texto = re.sub(r'(?<=[a-z])\.(?=[A-Z][a-z])', '. ', texto)  # «lamentarnos.Este», pero no «I.R.P.F.»
    return re.sub(r' {2,}', ' ', texto)


def trocear(lineas: list[tuple[int, str]]) -> tuple[str, dict[str, tuple[int, str]], str]:
    """Presentación, las medidas por código (página, texto) y la introducción del plan de choque."""
    def tramo(desde: tuple[int, str], hasta: tuple[int, str]) -> list[tuple[int, str]]:
        i = next(k for k, (p, t) in enumerate(lineas) if p == desde[0] and t == desde[1])
        j = next(k for k, (p, t) in enumerate(lineas) if k > i and p == hasta[0] and t == hasta[1])
        return lineas[i:j]

    presentacion = tramo((4, 'Al volvernos a presentar a las Elecciones Europeas del 12 de'), (6, 'MEDIDAS'))
    medidas_cuerpo = tramo((6, '1.ª'), (18, 'En conclusión, decimos: España está en “estado de'))
    plan_intro = tramo((18, 'Conforme a estos principios y al objeto de poner en'), (18, 'PLAN DE CHOQUE'))
    plan = tramo((18, '1.º Reducción de las cuotas de la Seguridad Social, de las'), (20, 'REFLEXION FINAL'))

    medidas: dict[str, tuple[int, list[str]]] = {}
    actual = None
    for pagina, texto in medidas_cuerpo:
        ordinal = re.fullmatch(r'(\d+)\.ª', texto)
        letra = re.match(r'([a-l])\) ', texto) if actual and actual.startswith('11') else None
        if ordinal:
            actual = ordinal.group(1)
            if actual == '11':
                medidas['11'] = (pagina, [])
            else:
                medidas[actual] = (pagina, [])
            continue
        if letra:
            actual = '11' + letra.group(1)
            medidas[actual] = (pagina, [texto[3:]])
            continue
        medidas[actual][1].append(texto)
    cabecera_11 = medidas.pop('11')
    if unir(cabecera_11[1]) != 'La regeneración de la vida social y democrática con las siguientes medidas:':
        raise SystemExit(f'La cabecera de la 11.ª no es la esperada: {unir(cabecera_11[1])!r}')

    actual = None
    for pagina, texto in plan:
        punto = re.match(r'(\d+)\.º (.*)', texto)
        if punto:
            actual = 'p' + punto.group(1)
            medidas[actual] = (pagina, [punto.group(2)])
        elif actual:
            medidas[actual][1].append(texto)

    return (unir([t for _, t in presentacion]),
            {codigo: (pagina, unir(lineas_m)) for codigo, (pagina, lineas_m) in medidas.items()},
            unir([t for _, t in plan_intro]))


# Expresiones que las palabras clave leen mal: «Comunidades Autónomas» no son autónomos, «menores precios» no son
# niños, «jueces y fiscales» no son impuestos ni «patrimonio artístico» es el impuesto de patrimonio.
FALSOS = [r'Comunidades Aut[oó]nomas', r'menores precios', r'jueces y fiscales', r'patrimonio art[ií]stico']


def coincidencias(texto: str, patrones: dict[str, str]) -> list[str]:
    for falso in FALSOS:
        texto = re.sub(falso, ' ', texto, flags=re.IGNORECASE)
    return [nombre for nombre, patron in patrones.items() if re.search(patron, texto, re.IGNORECASE)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pdf', nargs='?', type=Path, default=DEFAULT_PDF)
    parser.add_argument('out', nargs='?', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--depurar', type=Path)
    args = parser.parse_args()

    documento = fitz.open(args.pdf)
    if len(documento) != PAGINAS:
        raise SystemExit(f'El PDF tiene {len(documento)} páginas y se esperaban {PAGINAS}')

    presentacion, textos, plan_intro = trocear(leer_transcripcion(TRANSCRIPCION))
    orden = [codigo for seccion in SECCIONES for codigo in seccion['medidas']]
    if sorted(textos) != sorted(orden) or sorted(MEDIDAS) != sorted(orden):
        raise SystemExit(f'Las medidas no cuadran: {sorted(set(textos) ^ set(orden))}')
    if len(orden) != TOTAL_MEDIDAS:
        raise SystemExit(f'Hay {len(orden)} medidas y se esperaban {TOTAL_MEDIDAS}')

    numero = {codigo: n for n, codigo in enumerate(orden, start=1)}
    seccion_de = {codigo: s for s in SECCIONES for codigo in s['medidas']}
    medidas = []
    for codigo in orden:
        pagina, texto = textos[codigo]
        titulo, categoria = MEDIDAS[codigo]
        seccion = seccion_de[codigo]
        frases_cifra = [c[4] for c in CIFRAS if c[0] == codigo]
        plazo = next((p[1] for p in PLAZOS if p[0] == codigo), None)
        for cita in frases_cifra + [p[2] for p in PLAZOS if p[0] == codigo]:
            if cita not in texto:
                raise SystemExit(f'La cita {cita!r} no está en la medida {codigo}')
        if codigo in DEROGA and 'Derog' not in texto and 'derog' not in texto:
            raise SystemExit(f'La medida {codigo} no dice «derog»')
        completo = f'{titulo} {texto}'
        medidas.append({
            'n': numero[codigo],
            'bloque': seccion['bloque'],
            'seccion': seccion['id'],
            'pagina': pagina,
            'subapartado': None,
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': categoria,
            'colectivos': coincidencias(completo, EXTRA_COLECTIVOS),
            'palancas': coincidencias(completo, EXTRA_PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': frases_cifra,
            'plazo': plazo,
            'deroga': DEROGA.get(codigo),
        })

    cifras = [{'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': cita, 'medida': numero[codigo]}
              for codigo, valor, unidad, texto, cita in CIFRAS]
    plazos = [{'plazo': plazo, 'texto': cita, 'medida': numero[codigo]} for codigo, plazo, cita in PLAZOS]
    bloques = [dict(b, intro=plan_intro if b['id'] == 2 else '') for b in BLOQUES]
    secciones = [{'id': s['id'], 'bloque': s['bloque'], 'titulo': s['titulo'], 'tituloFrase': s['tituloFrase'],
                  'intro': '', 'pagina': s['pagina'], 'subapartados': []} for s in SECCIONES]
    for bloque in bloques:
        if not any(m['bloque'] == bloque['id'] for m in medidas):
            raise SystemExit(f'El bloque {bloque["id"]} no tiene medidas')
    for seccion in secciones:
        if not any(m['seccion'] == seccion['id'] for m in medidas):
            raise SystemExit(f'La sección {seccion["id"]} no tiene medidas')

    programa = {
        'notaMetodo': (
            'El folleto procede de la Biblioteca del Senado (signatura C-80-1), que lo reprodujo para este sitio '
            '(«Cortesía de la Biblioteca del Senado»). Es un escaneo sin capa de texto ({pdf}): el texto es una '
            'transcripción revisada línea a línea contra el escaneo, a partir del OCR de Windows, que conserva las '
            'erratas del impreso, y el PDF de este sitio la lleva como capa de texto invisible para poder buscar en '
            'él. El folleto numera once medidas, la última con doce letras, y un plan de choque de quince puntos: '
            'aquí cada medida de la 1.ª a la 10.ª, cada letra de la 11.ª y cada punto del plan de choque es una '
            'propuesta, numeradas del 1 al {n} en el orden del documento. La presentación, la reflexión final, la '
            'Declaración de París, la candidatura y la recapitulación no se cuentan como propuestas. Las medidas '
            'no tienen título propio: el título es una frase corta con sus palabras. La categoría principal de '
            'cada propuesta es una asignación editorial. Los colectivos, las palancas y los territorios se '
            'detectan con palabras clave, por eso son una aproximación. El número de página enlaza con el PDF.'
        ),
        'id': 'ruiz-mateos',
        'partido': 'Agrupación de Electores José María Ruiz-Mateos',
        'siglas': 'Ruiz-Mateos',
        'color': '#28365d',
        'colorClaro': '#c5cadb',
        'resultados': ['ruiz-mateos'],
        'vacio': False,
        'programa': 'España para los españoles. Trabajo para todos',
        'subtitulo': 'Programa electoral de la Agrupación Ruiz-Mateos ante las elecciones al Parlamento Europeo',
        'elecciones': 'Elecciones al Parlamento Europeo · 12 de junio de 1994',
        'pdf': '/programas/ruiz-mateos-programa-12j-1994.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/ruiz-mateos-programa-12j-1994-c-80-1-original.pdf',
        'agradecimiento': (
            'Este programa está en Electosfera gracias a la Biblioteca del Senado, que reprodujo el folleto '
            '(signatura C-80-1) y nos permitió publicarlo. Les agradecemos sinceramente su atención y su ayuda, que '
            'hacen posible que cualquier persona pueda leer hoy este documento.'
        ),
        'paginas': len(documento),
        'fechaPdf': '1994-06-12',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto (Madrid, 1994) no viene de la web de la agrupación, que ya no existe: es la reproducción '
            'digital de la Biblioteca del Senado. El botón «Descargar programa completo» da una copia más ligera con '
            'texto que se puede buscar; «Escaneo original» da la reproducción sin cambios.',
            'La fecha es la de la elección: el folleto no escribe la de su edición y el escaneo no la tiene en sus '
            'metadatos. La Declaración de París que adjunta lleva fecha del 22 de abril de 1994.',
            'El escaneo tiene 29 páginas con las cubiertas; la «Guion» del folleto numera solo las interiores (la '
            'Presentación es su página 2 y la página 4 del PDF). Aquí las páginas son las del PDF.',
            'La transcripción conserva las erratas del impreso («advetencia», «econompía», «derumba», '
            '«pincipios», «reconciliazión») y la letra «d)» repetida en la lista de la medida 6.ª. La candidatura '
            'salta del puesto 59 al 61.',
            'La taxonomía no tiene una categoría de economía general: la salida del Mercado Común, el cambio del '
            'dólar y los aranceles van a «Exterior y Unión Europea», el tipo de interés a «Productividad e '
            'innovación» y la Deuda Pública a «Administración y gasto».',
        ],
        'presentacion': {'titulo': 'Presentación', 'texto': presentacion},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ORDEN_PLAZOS,
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'Ruiz-Mateos 1994: {len(medidas)} propuestas, {len(bloques)} bloques, {len(secciones)} secciones -> {args.out}')

    if args.depurar:
        with open(args.depurar, 'w', encoding='utf-8') as f:
            for m in medidas:
                codigo = orden[m['n'] - 1]
                f.write(f"#{m['n']} [{codigo}] p.{m['pagina']} {m['categoria']} | {m['titulo']}\n"
                        f"  colectivos={m['colectivos']} palancas={m['palancas']} territorios={m['territorios']}\n"
                        f"  cifras={m['cifras']} plazo={m['plazo']} deroga={m['deroga']}\n{m['texto']}\n\n")


if __name__ == '__main__':
    main()
