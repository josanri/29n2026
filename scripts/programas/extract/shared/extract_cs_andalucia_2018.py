"""Extrae las 300 propuestas del programa de Ciudadanos (Cs) para las elecciones al Parlamento de Andalucía de 2018 (100 páginas).

El PDF es una impresión web de Chrome con fuentes Type3 sin tabla ToUnicode; se lee mediante OCR de Windows
(`scripts/programas/ocr_pages.ps1` sobre PNGs a 200 DPI en `--ocr <carpeta>` o renderizado temporal).
- Páginas 1-14: presentación y decálogo introductorio.
- Páginas 15-100: 12 bloques temáticos y exactamente 300 medidas numeradas (`1.` a `300.`), donde el número va en el margen izquierdo
  (`x0 < 265`) a la misma altura que el título de la medida (`x0 >= 285`).

Uso: python scripts/programas/extract_cs_andalucia_2018.py <pdf> <salida.json> [--ocr <carpeta>] [--depurar <volcado.txt>]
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
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402
from gva_common import clasificar_medida, construir_programa, guardar_json  # noqa: E402
from prog_lib import unir  # noqa: E402

TOTAL = 300

BLOQUES_CS = [
    (15, 'Una economía competitiva que sea garantía de prosperidad y favorezca la creación de empleo', 'empleo'),
    (27, 'Regeneración para acabar con la corrupción', 'democracia'),
    (37, 'Unión, igualdad y solidaridad entre todos los españoles', 'territorio'),
    (40, 'Una sanidad pública andaluza universal, moderna, equitativa y de calidad', 'sanidad'),
    (49, 'Una educación que promueva el talento y garantice la igualdad de oportunidades', 'educacion'),
    (58, 'Potenciar el turismo, la cultura y el deporte como motores del desarrollo andaluz', 'identidad'),
    (64, 'Autonomía personal y la accesibilidad universal: atención a la dependencia y la discapacidad', 'social'),
    (68, 'Conciliación, igualdad y apoyo a las familias andaluzas', 'familia'),
    (74, 'Una Andalucía para todos donde nadie se quede atrás: inclusión, derechos y justicia social', 'social'),
    (80, 'Una apuesta decidida por la ciencia, la tecnología y la innovación para transformar la economía andaluza', 'innovacion'),
    (84, 'Unas infraestructuras racionales para promover una Andalucía más cohesionada y una movilidad sostenible', 'infraestructuras'),
    (89, 'Medio ambiente y medio rural: un desarrollo económico y sostenible que aproveche al máximo las oportunidades de nuestros recursos naturales', 'rural'),
]

# Cuatro números que el OCR omitió junto al margen pero cuyas líneas de texto están presentes en la página.
EXTRA_NUMS = [
    (43, 27, 1180, 'Suprimiremos los aforamientos políticos'),
    (97, 43, 125, 'Se promoverá la adherencia de los servicios del Servicio Andaluz de Salud'),
    (113, 47, 436, 'Aseguraremos que se implementa la Receta Electrónica'),
    (223, 77, 1355, 'Actualizaremos el Plan Andaluz sobre Drogas y Adicciones'),
]

OCR_FIXES = [
    (r'\beL\b', 'el'),
    (r'\bEI\b', 'El'),
    (r'\b10\s+(?=necesario|que\b|antes|mejor)', 'lo '),
    (r'\bLas\b(?<!^Las)', 'las'),
    (r'(?<=\s)La(?=\s+[a-záéíóúñ])', 'la'),
    (r'(?<=\s)Las(?=\s+[a-záéíóúñ])', 'las'),
    (r'(?<=\s)Los(?=\s+[a-záéíóúñ])', 'los'),
    (r'\bIgtbi\b|\blgtbfobia\b', 'LGTBI'),
    (r'\bmásjóvenes\b', 'más jóvenes'),
    (r'\bde o a 3 años\b', 'de 0 a 3 años'),
    (r'\bnivel CI\b', 'nivel C1'),
]


def fix_ocr_text(text: str) -> str:
    for pat, repl in OCR_FIXES:
        text = re.sub(pat, repl, text)
    return re.sub(r'\s+', ' ', text).strip()


def load_ocr_lines(doc, ocr_dir: Path):
    if not ocr_dir.exists() or not any(ocr_dir.glob('*.json')):
        ocr_dir.mkdir(parents=True, exist_ok=True)
        for i, pg in enumerate(doc, 1):
            pg.get_pixmap(dpi=200).save(ocr_dir / f'p{i:03d}.png')
        ps1 = Path(__file__).resolve().parent / 'ocr_pages.ps1'
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(ps1), str(ocr_dir)], check=True)
    pages = {}
    for p in range(1, len(doc) + 1):
        lines = json.loads((ocr_dir / f'p{p:03d}.json').read_text(encoding='utf-8'))
        pages[p] = sorted(lines, key=lambda r: (r['y0'], r['x0']))
    return pages


def parse(pdf_path: Path, ocr_dir: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 100, f'Esperadas 100 páginas, hay {len(doc)}'
    ocr_pages = load_ocr_lines(doc, ocr_dir)

    # Presentación (páginas 1-6 antes del Decálogo)
    pres_lines = []
    for p in range(1, 7):
        for l in ocr_pages[p]:
            if 75 < l['y0'] < 1550 and l['x0'] > 280:
                pres_lines.append(fix_ocr_text(l['t']))
    presentacion = unir(pres_lines)[:1800]

    # Recopilar todos los números 1..300 con su (página, y0)
    markers = []
    for p in range(15, 101):
        for l in ocr_pages[p]:
            if 70 < l['y0'] < 1550 and l['x0'] < 265:
                t = l['t'].strip()
                m = re.match(r'^(\d{1,3})[.,•\s]*$', t)
                if m:
                    n = int(m.group(1))
                    if 1 <= n <= TOTAL:
                        markers.append((n, p, l['y0']))
    present_nums = {m[0] for m in markers}
    for n, p, y0, prefix in EXTRA_NUMS:
        if n not in present_nums:
            # localizar la línea exacta por prefijo si existe
            match = next((l for l in ocr_pages[p] if prefix.lower() in fix_ocr_text(l['t']).lower()), None)
            markers.append((n, p, match['y0'] if match else y0))
    markers.sort(key=lambda x: (x[1], x[2]))
    assert [m[0] for m in markers] == list(range(1, TOTAL + 1)), f'Numeración incompleta: {len(markers)}'

    # Extraer líneas del cuerpo (p15..p100, x0 >= 285) marcando saltos de bloque / «Ocultar información» / subapartados naranja (gap >= 95)
    body_lines = []
    for p in range(15, 101):
        lines_p = [l for l in ocr_pages[p] if 75 < l['y0'] < 1555]
        nums_p = [l for l in lines_p if l['x0'] < 265 and re.match(r'^\d{1,3}[.,•\s]*$', l['t'].strip())]
        # También incluir EXTRA_NUMS de esta página para detectar subapartados encima de ellos
        for en, ep, ey0, _ in EXTRA_NUMS:
            if ep == p:
                nums_p.append({'y0': ey0})
        body_p = [l for l in lines_p if l['x0'] >= 285]
        prev_y = None
        for idx, l in enumerate(body_p):
            t = fix_ocr_text(l['t'])
            if not t or re.match(r'^(Sede en Sevilla|C/ Santo Domingo|41018 Sevilla|Contacto|Aviso legal)', t):
                continue
            if p == 100 and l['y0'] > 900:
                continue
            if t == 'Ocultar información':
                body_lines.append((p, l['y0'], '__STOP__', ''))
                prev_y = l['y0']
                continue
            gap = (l['y0'] - prev_y) if prev_y is not None else 0
            # Un subapartado naranja está precedido por un hueco >= 95 px (o es la primera línea tras «Ocultar información») y va seguido de un número a <= 170 px
            is_sub = gap >= 95 and any(35 <= n['y0'] - l['y0'] <= 170 for n in nums_p)
            body_lines.append((p, l['y0'], '__SUB__' if is_sub else '__TEXT__', t))
            prev_y = l['y0']

    # Asignar cada línea de cuerpo a la medida anterior o actual (cortando en __STOP__ / __SUB__)
    measures_raw_lines = {i: [] for i in range(1, TOTAL + 1)}
    measure_pages = {n: p for n, p, _ in markers}

    m_idx = -1
    capturing = False
    for p, y0, kind, t in body_lines:
        while m_idx + 1 < len(markers):
            _, mp, my = markers[m_idx + 1]
            if (p > mp) or (p == mp and y0 >= my - 12):
                m_idx += 1
                capturing = True
            else:
                break
        if kind in ('__STOP__', '__SUB__'):
            # Si una línea subapartado continúa en la línea siguiente antes del próximo número, dejar de capturar hasta el próximo número
            capturing = False
            continue
        if not capturing or m_idx < 0:
            continue
        cur_n = markers[m_idx][0]
        measures_raw_lines[cur_n].append(t)

    # Bloques y secciones
    bloques = []
    secciones = []
    for b_id, (start_p, title, _) in enumerate(BLOQUES_CS, 1):
        bloques.append({'id': b_id, 'titulo': title, 'lema': '', 'cita': '', 'intro': '', 'pagina': start_p})
        secciones.append({'id': f'{b_id}.1', 'bloque': b_id, 'titulo': title, 'tituloFrase': title,
                          'intro': '', 'pagina': start_p, 'subapartados': []})

    def block_for_page(pag: int) -> int:
        return max(i for i, (sp, _, _) in enumerate(BLOQUES_CS, 1) if pag >= sp)

    medidas_raw = []
    for n in range(1, TOTAL + 1):
        pag = measure_pages[n]
        b_id = block_for_page(pag)
        default_cat = BLOQUES_CS[b_id - 1][2]
        completo = unir(measures_raw_lines[n])
        cat = clasificar_medida(completo, default_cat)
        medidas_raw.append({
            'bloque': b_id, 'seccion': f'{b_id}.1', 'pagina': pag,
            'completo': completo, 'categoria': cat,
        })

    return construir_programa(
        pid='cs',
        partido='Ciudadanos',
        siglas='Cs',
        comunidad='Andalucía',
        color='#eb6109',
        color_claro='#fbd5bc',
        programa='Nuestras Propuestas Andalucía 2018',
        subtitulo='Programa electoral de Ciudadanos para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
        elecciones='Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
        pdf='/programas/cs-programa-andalucia-2018.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/Andalucia/2018/Ciudadanos.pdf',
        paginas=100,
        fecha_pdf='2018-12-01',
        presentacion_titulo='La primera oposición útil en cuatro décadas',
        presentacion_texto=presentacion,
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        unidad_medida='medida',
        unidad_medidas='medidas',
        observaciones=[
            'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, como impresión web de la página de Ciudadanos Andalucía.',
            'Las 300 medidas numeradas se agrupan en los doce bloques del programa; las páginas iniciales recogen la presentación y el decálogo introductorio.',
        ],
        nota_metodo=(
            'El texto se extrae mediante OCR del PDF de Ciudadanos para Andalucía 2018 (/programas/cs-programa-andalucia-2018.pdf). '
            'Cada apartado principal es un bloque y cada punto numerado del 1 al 300 es una medida (300 en total); el título es su primera frase. '
            'La categoría parte del bloque y se ajusta por palabras clave, al igual que los colectivos, palancas y territorios.'
        ),
        cifras=[
            {'valor': '1,5 puntos', 'unidad': 'rebaja en todos los tramos del IRPF',
             'texto': 'rebaja de 1,5 puntos en todos los tramos de la escala autonómica del IRPF',
             'contexto': 'volveremos a bajar los tipos del IRPF, ahora en 1,5 puntos'},
            {'valor': '100 %', 'unidad': 'bonificación Sucesiones y Donaciones',
             'texto': 'bonificación del 100 % del Impuesto de Sucesiones y Donaciones entre parientes directos',
             'contexto': 'bonificaremos el 100%'},
        ],
        extra_territorios=['Andalucía'],
    )


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--ocr' in args:
        idx = args.index('--ocr')
        ocr_path = Path(args[idx + 1])
        clean_args = args[:idx] + args[idx + 2:]
    else:
        ocr_path = Path(tempfile.mkdtemp(prefix='cs_and_ocr_'))
        clean_args = args
    data = parse(Path(clean_args[0]), ocr_path)
    guardar_json(Path(clean_args[1]), data)
