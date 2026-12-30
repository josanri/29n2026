"""Extrae el programa municipal de MCPV–OEC («La lucha contra la derecha en el Ayuntamiento», 1979).

Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la Democracia,
signatura AD_808_030_002).

Uso:
  python scripts/programas/extract_mcpv_oec_municipales_1979.py [pdf] [out]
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
DEFAULT_PDF = ROOT / f'public/{ELECCION}/programas/mcpv-oec-programa-3a-1979.pdf'
DEFAULT_OUT = ROOT / f'src/data/{ELECCION}/programas/mcpv-oec.json'
TRANSCRIPCION = ROOT / f'scripts/data/{ELECCION}/mcpv-oec-transcripcion.txt'
CATALOGO = 'https://a3w-ua.odilo.es/portalArchivo/seleccionopac?action=inicio&OP=OP999&usr=consulta&PT=PT000006'
SIGNATURA = 'AD_808_030_002'
PAGINAS = 57

BLOQUES_DEF = [
    (1, 'Exigir la solución de los problemas del municipio', 7),
    (2, 'Los diversos sectores del pueblo en el municipio', 33),
    (3, 'Por unos municipios democráticos', 43),
]

# (bloque, id_sec, titulo, categoria_base, marcador_inicio, pag_min, pag_max)
SECCIONES_DEF = [
    (1, '1.1', 'El urbanismo bajo control popular', 'vivienda', 'EL URBANISMO BAJO CONTROL POPULAR', 7, 10),
    (1, '1.2', 'Contra la especulación del suelo', 'vivienda', 'CONTRA LA ESPECULACION DEL SUELO', 9, 11),
    (1, '1.3', 'Defensa del patrimonio histórico, arqueológico, artístico y ambiental', 'identidad', 'POR LA DEFENSA DEL PATRIMONIO', 11, 12),
    (1, '1.4', 'Por una vivienda digna para las clases populares', 'vivienda', 'POR UNA VIVIENDA DIGNA', 11, 16),
    (1, '1.5', 'Prioridad al peatón y al transporte público', 'infraestructuras', 'PRIORIDAD AL PEATON Y AL TRANSPORTE PUBLICO', 16, 18),
    (1, '1.6', 'Por otra calidad de vida', 'energia', 'POR OTRA CALIDAD DE VIDA', 17, 23),
    (1, '1.7', 'Centros Municipales de Salud', 'sanidad', 'SON NECESARIOS CENTROS MUNICIPALES DE SALUD', 22, 26),
    (1, '1.8', 'La enseñanza y el municipio', 'educacion', 'LA ENSEÑANZA Y EL MUNICIPIO', 25, 30),
    (1, '1.9', 'Disfrutar de la cultura, el ocio y el deporte', 'identidad', 'DISFRUTAR DE LA CULTURA, EL OCIO Y EL DEPORTE', 29, 32),
    (2, '2.1', 'Las mujeres', 'social', 'LAS MUJERES', 33, 36),
    (2, '2.2', 'Las y los jóvenes', 'social', 'LAS Y LOS JOVENES', 36, 37),
    (2, '2.3', 'Las y los trabajadores en paro', 'empleo', 'LAS Y LOS TRABAJADORES EN PARO', 37, 39),
    (2, '2.4', 'La tercera edad', 'social', 'LA TERCERA EDAD', 38, 41),
    (2, '2.5', 'Los disminuidos físicos', 'social', 'LOS DISMINUIDOS FISICOS', 40, 42),
    (3, '3.1', 'Por unos Ayuntamientos democráticos', 'democracia', 'Por unos municipios', 42, 46),
    (3, '3.2', 'El pueblo ha de ser el protagonista', 'democracia', 'EL PUEBLO HA DE SER EL PROTAGONISTA', 45, 49),
    (3, '3.3', 'La Hacienda Municipal al servicio de las clases populares', 'fiscalidad', 'LA HACIENDA MUNICIPAL HA DE ESTAR', 48, 52),
]


def short_title(texto: str, limit: int = 86) -> str:
    clean = re.sub(r'\s+', ' ', texto).strip()
    m = re.match(r'^([^.:;]{12,86})[.:;]', clean)
    if m:
        return m.group(1).strip()
    if len(clean) <= limit:
        return clean.rstrip('.,;:')
    cut = clean[:limit].rsplit(' ', 1)[0]
    return cut.rstrip('.,;:') + '…'


def coincidencias(texto: str, patrones: dict[str, str]) -> list[str]:
    return [nombre for nombre, patron in patrones.items() if re.search(patron, texto, re.IGNORECASE)]


def parse_pages(path: Path) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    page = 0
    for raw in path.read_text(encoding='utf-8').splitlines():
        s = raw.strip()
        m = re.fullmatch(r'## (\d+)', s)
        if m:
            page = int(m.group(1))
            continue
        if not s or s.startswith('#'):
            continue
        out.append((page, s))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pdf', nargs='?', type=Path, default=DEFAULT_PDF)
    parser.add_argument('out', nargs='?', type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    doc = fitz.open(args.pdf)
    if len(doc) != PAGINAS:
        raise SystemExit(f'El PDF tiene {len(doc)} páginas y se esperaban {PAGINAS}')

    lines = parse_pages(TRANSCRIPCION)
    pres_lines = [t for p, t in lines if p in (4, 5) and not t.startswith(('Camtnin', 'POV)', 'Nuestros', 'La lucha'))]

    # Segment lines into the 17 sections (pages 7..51)
    sec_lines: dict[str, list[tuple[int, str]]] = {s[1]: [] for s in SECCIONES_DEF}
    cur_sec: str | None = None
    for p, t in lines:
        if p < 7 or p > 51:
            continue
        matched = False
        for _, sid, _, _, marker, pmin, pmax in SECCIONES_DEF:
            if pmin <= p <= pmax and (t.startswith(marker) or (sid == '3.1' and p == 42 and t == 'Por')):
                cur_sec = sid
                matched = True
                break
        if matched:
            continue
        if cur_sec:
            sec_lines[cur_sec].append((p, t))

    bloques = [{'id': b, 'titulo': t, 'lema': '', 'cita': '', 'intro': '', 'pagina': p} for b, t, p in BLOQUES_DEF]
    secciones = []
    medidas = []
    n = 0

    for b, sid, stitulo, cat_base, _, pmin, _ in SECCIONES_DEF:
        slines = sec_lines[sid]
        sec_pag = slines[0][0] if slines else pmin
        secciones.append({
            'id': sid, 'bloque': b, 'titulo': stitulo, 'tituloFrase': stitulo,
            'intro': '', 'pagina': sec_pag, 'subapartados': [],
        })

        # Extract bullet/numbered items; for prose sections (2.1 Las mujeres, 2.4 La tercera edad), split by subheadings/paragraphs
        raw_items: list[tuple[int, str]] = []
        if sid in ('2.1', '2.4'):
            buf: list[str] = []
            buf_p = sec_pag
            for p, t in slines:
                if (t.startswith('Por ') and len(t) < 70) or (len(buf) >= 5 and buf[-1].endswith('.')):
                    if buf:
                        raw_items.append((buf_p, ' '.join(buf)))
                        buf = []
                    buf_p = p
                if not buf:
                    buf_p = p
                buf.append(t)
            if buf:
                raw_items.append((buf_p, ' '.join(buf)))
        else:
            cur_item: list[str] = []
            cur_p = sec_pag
            for p, t in slines:
                if t.startswith(('La lucha contra la derecha', 'en el Ayuntamiento', 'NO Mas')):
                    continue
                m_item = re.match(r'^(?:\d+\.|—)\s+(.*)$', t)
                if m_item:
                    if cur_item:
                        raw_items.append((cur_p, ' '.join(cur_item)))
                    cur_p = p
                    cur_item = [m_item.group(1)]
                elif cur_item:
                    # Stop if a section subheading appears before a new list
                    if t.isupper() and len(t) > 10:
                        raw_items.append((cur_p, ' '.join(cur_item)))
                        cur_item = []
                    else:
                        cur_item.append(t)
            if cur_item:
                raw_items.append((cur_p, ' '.join(cur_item)))

        if not raw_items:
            raise SystemExit(f'Sección sin medidas: {sid} {stitulo}')

        for pag, texto in raw_items:
            texto = re.sub(r'\s+', ' ', texto).strip()
            if len(texto) < 25:
                continue
            n += 1
            titulo = short_title(texto)
            completo = f'{titulo} {texto}'
            medidas.append({
                'n': n,
                'bloque': b,
                'seccion': sid,
                'pagina': pag,
                'subapartado': None,
                'titulo': titulo,
                'tituloFrase': titulo,
                'texto': texto,
                'oculta': False,
                'categoria': cat_base,
                'colectivos': coincidencias(completo, EXTRA_COLECTIVOS),
                'palancas': coincidencias(completo, EXTRA_PALANCAS),
                'territorios': coincidencias(completo, EXTRA_TERRITORIOS),
                'cifras': [],
                'plazo': None,
                'deroga': None,
            })

    # Add verified cifras & plazos
    cifras = []
    plazos = []
    for m in medidas:
        t = m['texto']
        if 'mínimo de un 5 por ciento' in t:
            ctx = 'un 5 por ciento'
            m['cifras'].append(ctx)
            cifras.append({'valor': '5 %', 'unidad': 'barrera electoral', 'texto': 'Supresión de la barrera electoral del 5 %', 'contexto': ctx, 'medida': m['n']})
        if '6 a 14 años' in t:
            ctx = '6 a 14 años'
            m['cifras'].append(ctx)
            cifras.append({'valor': '6-14', 'unidad': 'años', 'texto': 'Escolarización obligatoria con control municipal', 'contexto': ctx, 'medida': m['n']})
        if 'dos mil habitantes' in t:
            ctx = 'dos mil habitantes'
            m['cifras'].append(ctx)
            cifras.append({'valor': '2.000', 'unidad': 'habitantes', 'texto': 'Concejo abierto en municipios menores de 2.000 habitantes', 'contexto': ctx, 'medida': m['n']})
        if 'Suspensión inmediata de los planes' in t:
            m['plazo'] = 'Inmediata'
            plazos.append({'plazo': 'Inmediata', 'texto': 'Suspensión inmediata de los planes', 'medida': m['n']})
        elif 'Confección inmediata de un catálogo' in t:
            m['plazo'] = 'Inmediata'
            plazos.append({'plazo': 'Inmediata', 'texto': 'Confección inmediata de un catálogo', 'medida': m['n']})

    programa = {
        'notaMetodo': (
            'El folleto procede del Archivo General de la Universidad de Alicante (Fondo Archivo de la Democracia, '
            f'signatura {SIGNATURA}), que lo cedió a este sitio para publicarlo íntegro. Es un escaneo de 33 pliegos '
            'sin capa de texto: el PDF de este sitio ({pdf}) separa los pliegos en 57 páginas en orden de lectura '
            '(con la contraportada al final) y añade una capa de texto invisible generada mediante OCR revisado. '
            'Las {n} propuestas corresponden a los puntos numerados y viñetas de los tres capítulos programáticos '
            '(17 apartados) y a los bloques temáticos de las secciones en prosa («Las mujeres» y «La tercera edad»). '
            'El capítulo introductorio («Nuestros municipios hoy») figura como presentación y el capítulo final '
            'político no cuenta como medidas.'
        ),
        'id': 'mcpv-oec',
        'partido': "Moviment Comunista del País Valencià – Organització d'Esquerra Comunista",
        'siglas': 'MCPV–OEC',
        'coalicion': True,
        'color': '#991b1b',
        'colorClaro': '#fee2e2',
        'vacio': False,
        'programa': 'La lucha contra la derecha en el Ayuntamiento',
        'subtitulo': 'Programa municipal de MCPV–OEC (MC–OIC) para las elecciones municipales de 1979',
        'elecciones': 'Elecciones municipales · 3 de abril de 1979',
        'pdf': '/programas/mcpv-oec-programa-3a-1979.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/mcpv-oec-programa-3a-1979-ua-ad-808-030-002-original.pdf',
        'logotipoAgradecimiento': {
            'imagen': '/agradecimientos/archivo-de-la-democracia.png',
            'nombre': 'Archivo de la Democracia — Universidad de Alicante',
        },
        'agradecimiento': (
            'Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la '
            'Democracia). Programa municipal: la lucha contra la derecha en el Ayuntamiento. MCPV. OEC. 1979. Archivo '
            f'General de la Universidad de Alicante. Fondo Archivo de la Democracia. {SIGNATURA}. Le agradecemos '
            'sinceramente su ayuda, que hace posible que cualquier persona pueda leer hoy este documento.'
        ),
        'paginas': len(doc),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no procede de la web de un partido: es el escaneo del Archivo General de la Universidad de '
            'Alicante, que lo cedió para publicarlo en este sitio. Su reutilización necesita la autorización del '
            'Archivo. «Descargar programa completo» ofrece la copia de lectura página a página con texto buscable; '
            '«Escaneo original» ofrece el escaneo sin cambios (33 pliegos).',
            'La transcripción de este cuaderno de 57 páginas procede del OCR de Windows con limpieza automática de '
            'guiones y erratas frecuentes; no está revisada línea a línea y puede contener imprecisiones tipográficas.',
            'El Archivo de la Democracia conserva también el cuadríptico resumen municipal de MCPV–OEC (AD_808_006_009); '
            'esta ficha publica el programa municipal íntegro.',
        ],
        'presentacion': {'titulo': 'Nuestros municipios hoy', 'texto': ' '.join(pres_lines)},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ['Inmediata'] if plazos else [],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'MCPV-OEC 1979 municipales: {len(medidas)} propuestas, {len(bloques)} bloques, {len(secciones)} secciones, cifras={len(cifras)}, plazos={len(plazos)} -> {args.out}')


if __name__ == '__main__':
    main()
