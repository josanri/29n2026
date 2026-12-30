"""Extrae el Manifiesto-Programa Electoral Municipal de PTE–ORT para las municipales del 3 de abril de 1979.

Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la Democracia,
signatura AD_303_001).

Uso:
  python scripts/programas/extract_pte_ort_1979.py [pdf] [out] [--depurar <archivo>]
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
ELECCION = '1979/municipales'
DEFAULT_PDF = ROOT / f'public/{ELECCION}/programas/pte-ort-programa-3a-1979.pdf'
DEFAULT_OUT = ROOT / f'src/data/{ELECCION}/programas/pte-ort.json'
TRANSCRIPCION = ROOT / f'scripts/data/{ELECCION}/pte-ort-transcripcion.txt'
CATALOGO = 'https://a3w-ua.odilo.es/portalArchivo/seleccionopac?action=inicio&OP=OP999&usr=consulta&PT=PT000006'
SIGNATURA = 'AD_303_001'
PAGINAS = 17

BLOQUES_DEF = [
    (1, 'Autonomía y autogobierno municipal', 2, ['1', '2', '3', '4', '5']),
    (2, 'Participación popular permanente', 4, ['6', '7', '8', '9']),
    (3, 'Hacienda, patrimonio y administración local', 5, ['10', '11', '12', '13']),
    (4, 'Soluciones de urgencia para los municipios', 6, ['14', '15', '16', '17', '18']),
    (5, 'Revitalización y reequilibrio territorial', 8, ['19', '20', '21', '22']),
    (6, 'Sectores y actividades populares', 8, ['23', '24', '25', '26', '27']),
    (7, 'Compromiso autonomista y programa de actuación', 10, ['28', '29']),
]

MEDIDAS_META = {
    '1': ('Carta Municipal con elección directa y proporcionalidad pura', 'democracia'),
    '2': ('Pleno Municipal como máximo órgano de autogobierno', 'democracia'),
    '3': ('Descentralización en Juntas Vecinales de barrio con competencias decisorias', 'democracia'),
    '4': ('Mancomunidades, organismos comarcales y reforma de las Diputaciones', 'territorio'),
    '5': ('Revisar las competencias de los Gobernadores Civiles y eliminar su tutela', 'administracion'),
    '6': ('Información municipal veraz, asambleas, encuestas y consultas periódicas', 'democracia'),
    '7': ('Iniciativa popular, referéndum local y voz sindical y vecinal en los Plenos', 'democracia'),
    '8': ('Comisiones Mixtas de supervisión y gestión compartida de centros cívicos', 'democracia'),
    '9': ('Apoyo en locales, boletín municipal y exenciones a asociaciones y sindicatos', 'democracia'),
    '10': ('Reforma fiscal local: un tercio del gasto público y Fondo de Haciendas Municipales', 'fiscalidad'),
    '11': ('Presupuestos simplificados con debate ciudadano y partidas para los más necesitados', 'administracion'),
    '12': ('Impedir la privatización del patrimonio local y reinversión de Cajas de Ahorros', 'administracion'),
    '13': ('Sindicación y profesionalización de funcionarios bajo organismos autonómicos', 'administracion'),
    '14': ('Planeamiento urbanístico y prohibición de recalificar suelo industrial o dotacional', 'vivienda'),
    '15': ('Rehabilitación de vivienda, censo habitacional y oficina municipal de urbanismo', 'vivienda'),
    '16': ('Primacía del transporte público, carriles bus y redes comarcales coordinadas', 'infraestructuras'),
    '17': ('Consejos Escolares municipales y prioridad presupuestaria para centros estatales', 'educacion'),
    '18': ('Red descentralizada de centros de salud y hospitales comarcales con urgencias', 'sanidad'),
    '19': ('Inventario y rehabilitación del patrimonio urbano, rural y de parajes naturales', 'identidad'),
    '20': ('Reequilibrio territorial: equipamientos, zonas verdes e industria rural', 'territorio'),
    '21': ('Canales directos entre campo, pesca y consumidores con precios justos', 'rural'),
    '22': ('Agua y energía no contaminante y reciclaje comarcal de residuos', 'energia'),
    '23': ('Censo municipal de parados y creación local de empleo contra la emigración', 'empleo'),
    '24': ('Casas de la Juventud, concejalía de juventud y comisión municipal joven', 'identidad'),
    '25': ('Agencia municipal de asistencia social para parados, pensionistas y minorías', 'social'),
    '26': ('Estudios municipales para pymes en crisis y cooperativización del pequeño comercio', 'innovacion'),
    '27': ('Fomento de cultura y festejos locales y policía municipal colaborativa', 'identidad'),
    '28': ('Compromiso autonomista para acelerar los procesos autonómicos', 'territorio'),
    '29': ('Programa de actuación inmediata con fuerzas progresistas contra los monopolios', 'democracia'),
}

CIFRAS = [
    ('10', '1/3', 'del gasto público global', 'Participación local de al menos un tercio del gasto público', 'un tercio del gasto público global'),
]
PLAZOS = [
    ('29', 'Inmediata', 'un programa de actuación inmediata con todas las fuerzas progresistas y democráticas locales'),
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
    args = parser.parse_args()

    doc = fitz.open(args.pdf)
    if len(doc) != PAGINAS:
        raise SystemExit(f'El PDF tiene {len(doc)} páginas y se esperaban {PAGINAS}')

    parrafos = leer_transcripcion(TRANSCRIPCION)
    intro_general: list[str] = []
    items: dict[str, tuple[int, str]] = {}
    for pagina, texto in parrafos:
        if pagina == 2 and texto.startswith(('Coherentemente', 'Ante el grave')):
            intro_general.append(texto)
            continue
        m = re.match(r'^(\d+)\.—\s*(.*)$', texto)
        if m:
            items[m.group(1)] = (pagina, m.group(2))

    if sorted(items) != sorted(MEDIDAS_META):
        raise SystemExit(f'Desajuste de medidas: {set(items) ^ set(MEDIDAS_META)}')

    bloques, secciones, medidas = [], [], []
    numero = {str(i): i for i in range(1, 30)}

    for b, titulo, pag, cods in BLOQUES_DEF:
        bloques.append({'id': b, 'titulo': titulo, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag})
        secciones.append({
            'id': f'{b}.1', 'bloque': b, 'titulo': titulo, 'tituloFrase': titulo,
            'intro': '', 'pagina': pag, 'subapartados': [],
        })
        for cod in cods:
            pagina, texto = items[cod]
            m_titulo, categoria = MEDIDAS_META[cod]
            frases_cifra = [c[4] for c in CIFRAS if c[0] == cod]
            plazo = next((p[1] for p in PLAZOS if p[0] == cod), None)
            for cita in frases_cifra + [p[2] for p in PLAZOS if p[0] == cod]:
                if cita not in texto:
                    raise SystemExit(f'Cita {cita!r} ausente en {cod}')
            completo = f'{m_titulo} {texto}'
            medidas.append({
                'n': numero[cod],
                'bloque': b,
                'seccion': f'{b}.1',
                'pagina': pagina,
                'subapartado': None,
                'titulo': m_titulo,
                'tituloFrase': m_titulo,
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
            f'signatura {SIGNATURA}), que lo cedió a este sitio para publicarlo íntegro. Es un escaneo de diez '
            'pliegos sin capa de texto: el PDF de este sitio ({pdf}) separa los pliegos en 17 páginas en orden de '
            'lectura (con la contraportada al final) y añade una capa de texto invisible revisada contra el escaneo. '
            'Cada uno de los 27 puntos numerados y los 2 compromisos finales del programa municipal es una propuesta '
            '({n} propuestas en 7 bloques); el manifiesto político de las páginas 11 a 16 no se cuenta como medidas. '
            'Los títulos y categorías principales son editoriales; colectivos, palancas y territorios se detectan '
            'con palabras clave.'
        ),
        'id': 'pte-ort',
        'partido': 'Partido del Trabajo de España – Organización Revolucionaria de Trabajadores',
        'siglas': 'PTE–ORT',
        'coalicion': True,
        'color': '#1d4ed8',
        'colorClaro': '#dbeafe',
        'vacio': False,
        'programa': 'Nuestra unión hace tu fuerza',
        'subtitulo': 'Manifiesto-Programa Electoral Municipal de PTE–ORT para las elecciones municipales de 1979',
        'elecciones': 'Elecciones municipales · 3 de abril de 1979',
        'pdf': '/programas/pte-ort-programa-3a-1979.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/pte-ort-programa-3a-1979-ua-ad-303-001-original.pdf',
        'logotipoAgradecimiento': {
            'imagen': '/agradecimientos/archivo-de-la-democracia.png',
            'nombre': 'Archivo de la Democracia — Universidad de Alicante',
        },
        'agradecimiento': (
            'Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la '
            'Democracia). Manifiesto-Programa Electoral Municipal. PTE-ORT. Archivo General de la Universidad de '
            f'Alicante. Fondo Archivo de la Democracia. {SIGNATURA}. Le agradecemos sinceramente su ayuda, que hace '
            'posible que cualquier persona pueda leer hoy este documento.'
        ),
        'paginas': len(doc),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no procede de la web de un partido: es el escaneo del Archivo General de la Universidad de '
            'Alicante, que lo cedió para publicarlo en este sitio. Su reutilización necesita la autorización del '
            'Archivo. «Descargar programa completo» ofrece la copia de lectura página a página con texto buscable; '
            '«Escaneo original» ofrece el escaneo sin cambios (10 pliegos).',
            'Aunque la ficha del archivo data el documento en 1976, el texto cita expresamente la Constitución recién '
            'aprobada, las elecciones legislativas del 1 de marzo y la convocatoria municipal del 3 de abril de 1979.',
        ],
        'presentacion': {'titulo': 'Programa Electoral Municipal ORT-PTE', 'texto': '\n\n'.join(intro_general)},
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
    print(f'PTE-ORT 1979: {len(medidas)} propuestas, {len(bloques)} bloques -> {args.out}')


if __name__ == '__main__':
    main()
