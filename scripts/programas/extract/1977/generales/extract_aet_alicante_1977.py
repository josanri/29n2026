"""Extrae el programa de la Agrupación Electoral de los Trabajadores (AET) de Alicante para las generales de 1977.

Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la Democracia,
signatura AD_DT_007_006).

Uso:
  python scripts/programas/extract_aet_alicante_1977.py [pdf] [out] [--depurar <archivo>]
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
DEFAULT_PDF = ROOT / f'public/{ELECCION}/programas/aet-alicante-programa-15j-1977.pdf'
DEFAULT_OUT = ROOT / f'src/data/{ELECCION}/programas/aet-alicante.json'
TRANSCRIPCION = ROOT / f'scripts/data/{ELECCION}/aet-alicante-transcripcion.txt'
CATALOGO = 'https://a3w-ua.odilo.es/portalArchivo/seleccionopac?action=inicio&OP=OP999&usr=consulta&PT=PT000006'
SIGNATURA = 'AD_DT_007_006'
PAGINAS = 7

BLOQUES_DEF = [
    ('I', 'Libertades democráticas y forma de Estado', 2),
    ('II', 'Reivindicaciones laborales y sociales', 3),
    ('III', 'Salida popular a la crisis y transformación económica', 4),
    ('IV', 'Unidad popular y sindical', 5),
    ('V', 'Propuestas para el País Valenciano', 6),
]

MEDIDAS_META = {
    '1': ('Libertades políticas, legalización de la ORT y amnistía total', 'democracia'),
    '2': ('Derecho de autodeterminación, estatutos de autonomía y lenguas oficiales', 'territorio'),
    '3': ('Separación de la Iglesia y el Estado y libertad religiosa', 'democracia'),
    '4': ('Política exterior independiente, fuera de bloques y democratización del Ejército', 'exterior'),
    '5': ('Incluir estos derechos en la Constitución y anular las leyes políticas franquistas', 'democracia'),
    '6': ('Derecho del pueblo a elegir entre monarquía y República Democrática', 'democracia'),
    '7': ('Empleo, salario justo, paro al 100 %, jornada de 40 horas y jubilación a los 60 años', 'empleo'),
    '8': ('Precios justos, seguridad social estatal y apoyo técnico para campesinos', 'rural'),
    '9': ('Plena igualdad de la mujer ante la ley y derecho al control del cuerpo', 'social'),
    '10': ('Voto a los 18 años y formación cultural y profesional para la juventud', 'democracia'),
    '11': ('Empleo adecuado e impulso a la investigación científica y técnica', 'innovacion'),
    '12': ('Protección y desarrollo de la pequeña industria y el comercio', 'innovacion'),
    '13': ('Divorcio, nacionalización del suelo urbano, transporte, escuela pública hasta los 16 años y sanidad', 'social'),
    '14': ('Nacionalización de la banca, grandes industrias y monopolios con control obrero', 'administracion'),
    '15': ('Reforma fiscal inmediata sobre grandes propiedades y rentas', 'fiscalidad'),
    '16': ('Reforma agraria, expropiación de latifundios y fin de intermediarios monopolistas', 'rural'),
    '17': ('Control del capitalismo extranjero y revisión de la legislación franquista', 'exterior'),
    '18': ('Formación de un Frente Popular y unidad sindical de los trabajadores', 'democracia'),
    'v1': ('Autogobierno provisional de la Generalitat y Estatuto de Autonomía en plebiscito', 'territorio'),
    'v2': ('Oficialidad del valenciano junto al castellano', 'identidad'),
    'v3': ('Control democrático obrero de las grandes empresas nacionalizadas', 'empleo'),
    'v4': ('Participación popular en el plan económico general del País Valenciano', 'administracion'),
    'v5': ('Control de las Cajas de Ahorro por la Generalitat', 'administracion'),
    'v6': ('Ayuda técnica y financiera y cooperativismo para la pequeña y mediana empresa', 'innovacion'),
    'v7': ('Planificación educativa comarcal adaptada al entorno lingüístico y cultural', 'educacion'),
}

CIFRAS = [
    ('7', '100 %', 'seguro de desempleo', 'Seguro de desempleo al 100 %', 'un seguro de desempleo al 100 por 100'),
    ('7', '40', 'horas', 'Jornada laboral de 40 horas', 'una jornada laboral de 40 horas'),
    ('7', '60', 'años', 'Jubilación a los 60 años (55 en las minas)', 'jubilación a los 60 años (55 en las minas)'),
    ('10', '18', 'años', 'Derecho de voto a los 18 años', 'derecho de voto a los 18 años'),
    ('13', '16', 'años', 'Enseñanza gratuita y obligatoria hasta los 16 años', 'enseñanza gratuita y obligatoria hasta los 16 años'),
]
PLAZOS = [
    ('1', 'Inmediato', 'el inmediato y pleno reconocimiento de las libertades'),
    ('15', 'Inmediata', 'una inmediata reforma Fiscal'),
]
ORDEN_PLAZOS = ['Inmediato', 'Inmediata']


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
    intros: dict[str, list[str]] = {cod: [] for cod, _, _ in BLOQUES_DEF}
    items: list[tuple[str, str, int, str]] = []

    sec = ''
    v_idx = 0
    for pagina, texto in parrafos:
        if pagina in (1, 7):
            continue
        m_sec = re.fullmatch(r'—\s*(I|II|III|IV|V)\s*—', texto)
        if m_sec:
            sec = m_sec.group(1)
            continue
        if not sec:
            continue
        m_num = re.match(r'^(\d+)\)\.-?\s*(.*)$', texto)
        if m_num and sec in ('I', 'II', 'III', 'IV'):
            items.append((sec, m_num.group(1), pagina, m_num.group(2)))
        elif sec == 'V' and texto.startswith('— '):
            v_idx += 1
            items.append(('V', f'v{v_idx}', pagina, texto[2:].strip()))
        else:
            if not items or items[-1][0] != sec:
                intros[sec].append(texto)

    codigos = [c for _, c, _, _ in items]
    if sorted(codigos) != sorted(MEDIDAS_META):
        raise SystemExit(f'Desajuste de medidas: {set(codigos) ^ set(MEDIDAS_META)}')

    bloques, secciones, medidas = [], [], []
    numero = {c: i for i, (_, c, _, _) in enumerate(items, start=1)}
    bloque_num = {cod: i for i, (cod, _, _) in enumerate(BLOQUES_DEF, start=1)}

    for b, (cod, titulo, pag) in enumerate(BLOQUES_DEF, start=1):
        intro_txt = '\n\n'.join(p for p in intros[cod] if not (p.endswith(':') and len(p) < 35))
        bloques.append({'id': b, 'titulo': titulo, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag})
        secciones.append({
            'id': f'{b}.1', 'bloque': b, 'titulo': titulo, 'tituloFrase': titulo,
            'intro': intro_txt, 'pagina': pag, 'subapartados': [],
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
            f'signatura {SIGNATURA}), que lo cedió a este sitio para publicarlo íntegro. Es un escaneo de siete '
            'páginas sin capa de texto: el PDF de este sitio ({pdf}) conserva las siete páginas e incorpora como '
            'capa de texto invisible una transcripción revisada contra el escaneo. Cada uno de los 18 puntos '
            'numerados y de las 7 propuestas del apartado V para el País Valenciano es una propuesta ({n} propuestas '
            'en total). Los títulos de los bloques y de cada propuesta, así como las categorías principales, son '
            'asignaciones editoriales; los colectivos, palancas y territorios se detectan con palabras clave.'
        ),
        'id': 'aet-alicante',
        'partido': 'Agrupación Electoral de los Trabajadores (Alicante)',
        'siglas': 'AET Alicante',
        'comunidad': 'Comunidad Valenciana',
        'color': '#b91c1c',
        'colorClaro': '#fecaca',
        'vacio': False,
        'programa': 'El voto útil para el pueblo',
        'subtitulo': 'Programa de la Agrupación Electoral de los Trabajadores de Alicante para las elecciones generales de 1977',
        'elecciones': 'Elecciones generales · 15 de junio de 1977',
        'pdf': '/programas/aet-alicante-programa-15j-1977.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/aet-alicante-programa-15j-1977-ua-ad-dt-007-006-original.pdf',
        'logotipoAgradecimiento': {
            'imagen': '/agradecimientos/archivo-de-la-democracia.png',
            'nombre': 'Archivo de la Democracia — Universidad de Alicante',
        },
        'agradecimiento': (
            'Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la '
            'Democracia). Programa. Agrupación electoral de los trabajadores de Alicante. Archivo General de la '
            f'Universidad de Alicante. Fondo Archivo de la Democracia. {SIGNATURA}. Le agradecemos sinceramente su '
            'ayuda, que hace posible que cualquier persona pueda leer hoy este documento.'
        ),
        'paginas': len(doc),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no procede de la web de un partido: es el escaneo del Archivo General de la Universidad de '
            'Alicante, que lo cedió para publicarlo en este sitio. Su reutilización necesita la autorización del '
            'Archivo. «Descargar programa completo» ofrece la copia de lectura con texto buscable; «Escaneo original» '
            'ofrece el escaneo sin cambios.',
            'La Agrupación Electoral de los Trabajadores (AET) fue la candidatura impulsada por la Organización '
            'Revolucionaria de Trabajadores (ORT), todavía no legalizada en las elecciones del 15 de junio de 1977. '
            'La última página recoge la candidatura completa por la provincia de Alicante.',
        ],
        'presentacion': {
            'titulo': 'El voto útil para el pueblo',
            'texto': '\n\n'.join(intros['I'][:2]),
        },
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
    print(f'AET Alicante 1977: {len(medidas)} propuestas, {len(bloques)} bloques -> {args.out}')


if __name__ == '__main__':
    main()
