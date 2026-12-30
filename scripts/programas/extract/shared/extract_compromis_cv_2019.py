"""Extrae el programa de Compromís para las Corts Valencianes de 2019 (PDF conjunto de 306 páginas: Corts + Generales).

Maquetación del PDF:
- El PDF alterna en cada uno de sus 18 capítulos la parte de «Eleccions a les Corts Valencianes 2019» y la de
  «Eleccions Generals 2019». Este extractor recoge EXCLUSIVAMENTE las páginas de les Corts Valencianes (más la
  introducción autonómica de las páginas 6-9).
- Dos columnas por página (`x < 390` y `x >= 390`): números en `AkkuratPro-Bold` 14 pt (`0xec6555`) y texto en
  `AkkuratPro-Regular` 8,3 pt (`0x231f20`).

Uso: python scripts/programas/extract_compromis_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
import fitz  # noqa: E402
from gva_common import clasificar_medida, construir_programa, guardar_json  # noqa: E402
from prog_lib import columnas, unir  # noqa: E402

# (título, categoría base, pág_inicio_corts, pág_fin_corts_inclusive)
CAPITULOS_CORTS = [
    ('1. Polítiques inclusives', 'social', 15, 21),
    ('2. Educació', 'educacion', 26, 36),
    ('3. Cultura', 'identidad', 43, 56),
    ('4. Salut', 'sanidad', 61, 78),
    ('5. Ocupació', 'empleo', 84, 87),
    ('6. Habitatge', 'vivienda', 98, 100),
    ('7. Esport', 'identidad', 105, 108),
    ('8. Canvi climàtic', 'energia', 112, 124),
    ('9. Agricultura', 'rural', 145, 152),
    ('10. Desenvolupament rural', 'rural', 160, 164),
    ('11. Territori', 'infraestructuras', 167, 175),
    ('12. Model econòmic', 'innovacion', 183, 199),
    ('13. Nou model turístic', 'innovacion', 209, 212),
    ('14. Drets de la ciutadania', 'democracia', 217, 236),
    ('15. Feminismes', 'social', 256, 263),
    ('16. Joves', 'familia', 270, 276),
    ('17. Drets LGTBI', 'social', 285, 289),
    ('18. Cooperació', 'exterior', 294, 296),
]

NUM_RE = re.compile(r'^(\d{1,3})\.(?:\s+(.*))?$')


def parse(pdf_path: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 306, f'Esperadas 306 páginas, hay {len(doc)}'

    # Introducción Corts Valencianes (páginas 7-9 tras la portada de sección en p6)
    pres_piezas = []
    for pno in (7, 8, 9):
        for f in columnas(doc[pno - 1], [0, 390]):
            if abs(f['tamano'] - 8.3) < 0.6:
                pres_piezas.append(f['texto'])
    presentacion = unir(pres_piezas)[:2000]

    bloques = []
    secciones = []
    medidas_raw = []

    for b_id, (titulo, default_cat, p_ini, p_fin) in enumerate(CAPITULOS_CORTS, 1):
        bloques.append({'id': b_id, 'titulo': titulo, 'lema': '', 'cita': '', 'intro': '', 'pagina': p_ini})
        secciones.append({'id': f'{b_id}.1', 'bloque': b_id, 'titulo': titulo, 'tituloFrase': titulo,
                          'intro': '', 'pagina': p_ini, 'subapartados': []})
        actual = None
        for pno in range(p_ini, p_fin + 1):
            for f in columnas(doc[pno - 1], [0, 390]):
                t = f['texto']
                if not t or f['tamano'] < 8 or f['color'] == 0x808285 or f['y'] < 52 or f['y'] > 535:
                    continue
                if 'Bold' in f['fuente'] and 12.5 <= f['tamano'] <= 15.5 and f['color'] != 0xFFFFFF:
                    m = NUM_RE.match(t)
                    if m:
                        resto = (m.group(2) or '').strip()
                        actual = {'bloque': b_id, 'seccion': f'{b_id}.1', 'pagina': pno,
                                  'piezas': [resto] if resto else []}
                        medidas_raw.append((actual, default_cat))
                        continue
                if 8.0 <= f['tamano'] <= 9.8 and actual is not None:
                    actual['piezas'].append(t)

    medidas_final = []
    for m, default_cat in medidas_raw:
        completo = unir(m['piezas'])
        if not completo:
            continue
        cat = clasificar_medida(completo, default_cat)
        medidas_final.append({
            'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'completo': completo, 'categoria': cat,
        })

    return construir_programa(
        pid='compromis',
        partido='Compromís',
        siglas='Compromís',
        comunidad='Comunitat Valenciana',
        color='#eb6118',
        color_claro='#fde0cc',
        programa='Programa electoral 2019 · Corts Valencianes',
        subtitulo='Programa de Compromís para las elecciones a las Corts Valencianes del 28 de abril de 2019',
        elecciones='Elecciones a las Corts Valencianes · 28 de abril de 2019',
        pdf='/programas/compromis-programa-corts-2019.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/compromis.pdf',
        paginas=306,
        fecha_pdf='2019-04-01',
        presentacion_titulo='Introducció · Eleccions a les Corts Valencianes',
        presentacion_texto=presentacion,
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_final,
        unidad_medida='medida',
        unidad_medidas='medidas',
        observaciones=[
            'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
            'El documento conjunto incluye en cada capítulo las propuestas para las Corts Valencianes y para las elecciones generales; este extractor recoge únicamente las medidas autonómicas para las Corts Valencianes.',
        ],
        nota_metodo=(
            'El texto se extrae del PDF del programa de Compromís 2019 (/programas/compromis-programa-corts-2019.pdf), seleccionando '
            'exclusivamente los apartados dedicados a las Eleccions a les Corts Valencianes. Cada uno de los 18 capítulos es un bloque '
            f'y cada punto numerado es una medida ({len(medidas_final)} en total). Las categorías, colectivos, palancas y territorios se detectan por palabras clave.'
        ),
        lang='ca',
        extra_territorios=['Comunidad Valenciana'],
    )


if __name__ == '__main__':
    data = parse(Path(sys.argv[1]))
    guardar_json(Path(sys.argv[2]), data)
