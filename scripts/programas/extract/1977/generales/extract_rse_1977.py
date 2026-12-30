"""Extrae el programa de Reforma Social Española (RSE) para las elecciones generales del 15 de junio de 1977.

Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la Democracia,
signatura AD_308_059).

Uso:
  python scripts/programas/extract_rse_1977.py [pdf] [out] [--depurar <archivo>]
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
ELECCION = '1977/generales'
DEFAULT_PDF = ROOT / f'public/{ELECCION}/programas/rse-programa-15j-1977.pdf'
DEFAULT_OUT = ROOT / f'src/data/{ELECCION}/programas/rse.json'
TRANSCRIPCION = ROOT / f'scripts/data/{ELECCION}/rse-transcripcion.txt'
CATALOGO = 'https://a3w-ua.odilo.es/portalArchivo/seleccionopac?action=inicio&OP=OP999&usr=consulta&PT=PT000006'
SIGNATURA = 'AD_308_059'
PAGINAS = 4

BLOQUES_DEF = [
    ('ini', 'Objetivos iniciales', 1),
    ('const', 'Nueva Constitución', 1),
    ('pol', 'Política nacional durante el proceso constituyente', 3),
    ('glob', 'Objetivos globales', 4),
]

MEDIDAS_META = {
    '1': ('Superar la oposición franquismo-antifranquismo', 'democracia'),
    '2': ('Cancelar históricamente el enfrentamiento fratricida', 'identidad'),
    '3': ('Compromiso nacional para consolidar la democracia', 'democracia'),
    '4': ('Denunciar el ordenamiento constitucional vigente', 'democracia'),
    '5a': ('Separación de poderes con estabilidad del Ejecutivo', 'democracia'),
    '5b': ('Separación de la Iglesia y el Estado', 'democracia'),
    '5c': ('Parlamento unicameral de dos secciones por sufragio universal', 'democracia'),
    '5d': ('Autonomías generalizadas para regiones y países de España', 'territorio'),
    '5e': ('Sindicalismo obrero autónomo, independiente y de participación', 'empleo'),
    '5f': ('Igualdad, libertad, fraternidad y fin de toda explotación', 'social'),
    '5g': ('Orden mundial basado en el derecho y la representación democrática', 'exterior'),
    '5h': ('Integración de España en Europa y en Occidente', 'exterior'),
    '5i': ('Principios de moral y salud públicas en el ordenamiento penal', 'justicia'),
    '5j': ('Establecer un Tribunal de Garantías Constitucionales', 'justicia'),
    '5k': ('Voto a los dieciocho años', 'democracia'),
    '5l': ('Procedimiento ágil de enmienda constitucional sin referéndum', 'democracia'),
    '6a': ('Mejora inmediata de la clase trabajadora con plan de austeridad', 'social'),
    '6b': ('Reforma fiscal de emergencia sobre consumo suntuario e impuesto directo progresivo', 'fiscalidad'),
    '6c': ('Medidas extraordinarias contra el paro con oferta inmediata de trabajo', 'empleo'),
    '6d': ('Reducir las diferencias salariales y redistribuir la riqueza', 'social'),
    '6e': ('Escolarización gratuita obligatoria, autogestión y mejora del profesorado', 'educacion'),
    '6f': ('Resolver las dificultades del campo y de las pymes', 'rural'),
    '6g': ('Combatir la especulación financiera, inmobiliaria y alimentaria', 'vivienda'),
    '6h': ('Atención a los barrios periféricos y a los municipios disminuidos', 'vivienda'),
    '6i': ('Igualación jurídica de la mujer en todos los órdenes', 'justicia'),
    '6j': ('Divorcio civil, rechazo del aborto no terapéutico y anticonceptivos', 'familia'),
    '6k': ('Protección de la familia como célula básica de la sociedad', 'familia'),
    '6l': ('Promoción de una cultura popular integral en artes, ciencia y deporte', 'identidad'),
    '6m': ('Seguridad Social integrada con control democrático parlamentario', 'social'),
    'g1': ('Entendimiento entre españoles con respeto a mayorías y minorías', 'democracia'),
    'g2': ('Fin absoluto de privilegios y abusos de poder', 'democracia'),
    'g3': ('Lucha contra la corrupción en la Administración pública', 'justicia'),
    'g4': ('Racionalización y socialización de la economía y la sociedad', 'administracion'),
}

CIFRAS = [
    ('5k', '18', 'años', 'Edad de voto para la juventud', 'Voto a los dieciocho años'),
]
PLAZOS = [
    ('6a', 'Inmediata', 'Mejora inmediata de las condiciones de vida'),
    ('6c', 'Inmediata', 'oferta inmediata de trabajo'),
    ('6e', 'Inmediata', 'la solución inmediata del problema del profesorado'),
]
ORDEN_PLAZOS = ['Inmediata']


def leer_transcripcion(path: Path) -> list[tuple[int, str]]:
    bloques: list[tuple[int, str]] = []
    pagina = 0
    actual: list[str] = []
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        m = re.fullmatch(r'## (\d+)', line)
        if m:
            if actual and pagina:
                bloques.append((pagina, ' '.join(actual)))
                actual = []
            pagina = int(m.group(1))
            continue
        if not line or line.startswith('#'):
            if actual and pagina:
                bloques.append((pagina, ' '.join(actual)))
                actual = []
            continue
        actual.append(line)
    if actual and pagina:
        bloques.append((pagina, ' '.join(actual)))
    return bloques


def coincidencias(texto: str, patrones: dict[str, str]) -> list[str]:
    return [nombre for nombre, patron in patrones.items() if re.search(patron, texto, re.IGNORECASE)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pdf', nargs='?', type=Path, default=DEFAULT_PDF)
    parser.add_argument('out', nargs='?', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--depurar', type=Path)
    args = parser.parse_args()

    doc = fitz.open(args.pdf)
    if len(doc) != PAGINAS:
        raise SystemExit(f'El PDF tiene {len(doc)} páginas y se esperaban {PAGINAS}')

    parrafos = leer_transcripcion(TRANSCRIPCION)
    intro_general = ''
    intros_bloque = {'ini': '', 'const': '', 'pol': '', 'glob': ''}
    items: list[tuple[str, str, int, str]] = []  # (bloque_cod, codigo, pagina, texto)

    seccion = 'ini'
    for pagina, texto in parrafos:
        if texto.startswith('REFORMA SOCIAL') or texto == 'PROGRAMA ELECTORAL' or texto.startswith('Depósito Legal'):
            continue
        if texto.startswith('Reforma Social Española pretenderá'):
            intro_general = texto
            continue
        if texto.startswith('En general, Reforma Social Española'):
            seccion = 'glob'
            intros_bloque['glob'] = texto
            continue
        if texto.startswith('5. Promoción de una nueva Constitución'):
            seccion = 'const'
            intros_bloque['const'] = texto
            continue
        if texto.startswith('6. Durante el proceso constituyente'):
            seccion = 'pol'
            intros_bloque['pol'] = texto
            continue

        m_num = re.match(r'^(\d+)\.\s+(.*)$', texto)
        m_let = re.match(r'^([a-m])\)\s+(.*)$', texto)
        if seccion == 'ini' and m_num:
            items.append(('ini', m_num.group(1), pagina, m_num.group(2)))
        elif seccion == 'const' and m_let:
            items.append(('const', f'5{m_let.group(1)}', pagina, m_let.group(2)))
        elif seccion == 'pol' and m_let:
            items.append(('pol', f'6{m_let.group(1)}', pagina, m_let.group(2)))
        elif seccion == 'glob' and m_num:
            items.append(('glob', f'g{m_num.group(1)}', pagina, m_num.group(2)))

    codigos = [c for _, c, _, _ in items]
    if sorted(codigos) != sorted(MEDIDAS_META):
        raise SystemExit(f'Desajuste de medidas: {set(codigos) ^ set(MEDIDAS_META)}')

    bloques, secciones, medidas = [], [], []
    numero = {c: i for i, (_, c, _, _) in enumerate(items, start=1)}
    bloque_num = {cod: i for i, (cod, _, _) in enumerate(BLOQUES_DEF, start=1)}

    for b, (cod, titulo, pag) in enumerate(BLOQUES_DEF, start=1):
        bloques.append({'id': b, 'titulo': titulo, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag})
        secciones.append({
            'id': f'{b}.1', 'bloque': b, 'titulo': titulo, 'tituloFrase': titulo,
            'intro': intros_bloque[cod], 'pagina': pag, 'subapartados': [],
        })

    for b_cod, codigo, pagina, texto in items:
        b = bloque_num[b_cod]
        titulo, categoria = MEDIDAS_META[codigo]
        frases_cifra = [c[4] for c in CIFRAS if c[0] == codigo]
        plazo = next((p[1] for p in PLAZOS if p[0] == codigo), None)
        for cita in frases_cifra + [p[2] for p in PLAZOS if p[0] == codigo]:
            if cita not in texto:
                raise SystemExit(f'Cita {cita!r} ausente en {codigo}')
        completo = f'{titulo} {texto}'
        medidas.append({
            'n': numero[codigo],
            'bloque': b,
            'seccion': f'{b}.1',
            'pagina': pagina,
            'subapartado': None,
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': categoria,
            'colectivos': coincidencias(completo, EXTRA_COLECTIVOS),
            'palancas': coincidencias(completo, EXTRA_PALANCAS),
            'territorios': coincidencias(completo, EXTRA_TERRITORIOS),
            'cifras': frases_cifra,
            'plazo': plazo,
            'deroga': None,
        })

    cifras = [{'valor': v, 'unidad': u, 'texto': t, 'contexto': ctx, 'medida': numero[c]}
              for c, v, u, t, ctx in CIFRAS]
    plazos = [{'plazo': p, 'texto': t, 'medida': numero[c]} for c, p, t in PLAZOS]

    programa = {
        'notaMetodo': (
            'El folleto procede del Archivo General de la Universidad de Alicante (Fondo Archivo de la Democracia, '
            f'signatura {SIGNATURA}), que lo cedió a este sitio para publicarlo íntegro. Es un escaneo sin capa de '
            'texto: el PDF de este sitio ({pdf}) separa el pliego central en dos páginas (cuatro páginas en total) y '
            'añade como capa de texto invisible una transcripción revisada contra el escaneo. Cada punto numerado o '
            'con letra (1-4, 5.a-5.l, 6.a-6.m y los cuatro objetivos globales) es una propuesta: {n} propuestas en '
            'total, en el orden del folleto. Los encabezados de los puntos 5 y 6 se conservan como introducción de '
            'sus bloques. Los títulos de cada propuesta y las categorías principales son asignaciones editoriales; '
            'los colectivos, palancas y territorios se detectan con palabras clave.'
        ),
        'id': 'rse',
        'partido': 'Reforma Social Española',
        'siglas': 'RSE',
        'color': '#2b6cb0',
        'colorClaro': '#cfe2f3',
        'vacio': False,
        'programa': 'Programa electoral',
        'subtitulo': 'Programa de Reforma Social Española para las elecciones generales de 1977',
        'elecciones': 'Elecciones generales · 15 de junio de 1977',
        'pdf': '/programas/rse-programa-15j-1977.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/rse-programa-15j-1977-ua-ad-308-059-original.pdf',
        'logotipoAgradecimiento': {
            'imagen': '/agradecimientos/archivo-de-la-democracia.png',
            'nombre': 'Archivo de la Democracia — Universidad de Alicante',
        },
        'agradecimiento': (
            'Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la '
            'Democracia). Programa electoral de Reforma Social Española (RSE). 1977. Archivo General de la '
            f'Universidad de Alicante. Fondo Archivo de la Democracia. {SIGNATURA}. Le agradecemos sinceramente su '
            'ayuda, que hace posible que cualquier persona pueda leer hoy este documento.'
        ),
        'paginas': len(doc),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no procede de la web de un partido: es el escaneo del Archivo General de la Universidad de '
            'Alicante, que lo cedió para publicarlo en este sitio. Su reutilización necesita la autorización del '
            'Archivo. «Descargar programa completo» ofrece la copia de lectura en cuatro páginas con texto buscable; '
            '«Escaneo original» ofrece el escaneo sin cambios (3 páginas, con el pliego central abierto).',
            'El impreso lleva depósito legal M-18.363-1977 (T. G. Victoria, Madrid) y no indica fecha exacta del día.',
        ],
        'presentacion': {'titulo': 'Programa electoral', 'texto': intro_general},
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
    print(f'RSE 1977: {len(medidas)} propuestas, {len(bloques)} bloques -> {args.out}')


if __name__ == '__main__':
    main()
