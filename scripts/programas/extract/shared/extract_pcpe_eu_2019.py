"""Extrae el programa del PCPE para las elecciones al Parlamento Europeo (26M 2019, 4 páginas).

Maquetación del PDF (4 páginas, `LiberationSans`):
- Página 1: portada. Página 4: contraportada («NO A LA EUROPA DE LA GUERRA Y LOS MONOPOLIOS»).
- Páginas 2 y 3: párrafo inicial de presentación y 6 epígrafes en rojo (`I.` a `VI.`) con párrafos de tesis y llamamiento.

Uso: python scripts/programas/extract_pcpe_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

ROMANO_RE = re.compile(r'^(I|II|III|IV|V|VI)\.\s+(.*)$')


def presentacion(doc):
    piezas = []
    for raw in doc[1].get_text('text').splitlines():
        t = raw.strip()
        if not t or t == '2':
            continue
        if ROMANO_RE.match(t):
            break
        piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []
    en_cabecera = False

    for pno in (2, 3):
        page = doc[pno - 1]
        parrafos = []
        actual_par = []
        prev_y = None
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in sp).strip()
                if not txt or l['bbox'][1] > 755:
                    continue
                sz = round(sp[0]['size'], 1)
                col = sp[0]['color']
                y = l['bbox'][1]
                x = l['bbox'][0]
                if sz == 11.0 and col == 0xcc0404:
                    if actual_par:
                        parrafos.append((len(apartados), pno, actual_par))
                        actual_par = []
                    m = ROMANO_RE.match(txt)
                    if m:
                        apartados.append({'titulo': m.group(2), 'pagina': pno})
                        en_cabecera = True
                    elif en_cabecera and apartados:
                        apartados[-1]['titulo'] += ' ' + txt
                    continue
                en_cabecera = False
                if not apartados:
                    continue
                if x > 80 or (prev_y is not None and y - prev_y > 16):
                    if actual_par:
                        parrafos.append((len(apartados), pno, actual_par))
                        actual_par = []
                actual_par.append(txt)
                prev_y = y
        if actual_par:
            parrafos.append((len(apartados), pno, actual_par))

        for ap_id, pg, piezas in parrafos:
            # Continuación en p.3 del último párrafo de p.2 («más autoritario, que también mantiene...»)
            if pno == 3 and puntos and piezas[0][:1].islower():
                puntos[-1]['piezas'].extend(piezas)
            else:
                puntos.append({'apartado': ap_id, 'pagina': pg, 'piezas': piezas})

    return apartados, puntos


CFG = {
    'id': 'pcpe',
    'partido': 'Partido Comunista de los Pueblos de España',
    'siglas': 'PCPE',
    'color': '#dc2626',
    'claro': '#fee2e2',
    'programa': 'No a la Europa de la guerra y los monopolios. Por la salida del euro, la UE y la OTAN',
    'subtitulo': 'Manifiesto-programa del PCPE para las elecciones al Parlamento Europeo del 26 de mayo de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/pcpe-europeas-2019.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2019/pcpe.pdf',
    'fuenteNoOficial': True,
    'paginas': 4,
    'fecha': '2019-05-09',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'El documento es un manifiesto-programa de 4 páginas articulado en 6 apartados expositivos y de llamamiento (I a VI). En el texto figura la errata «25 de mayo» en lugar de «26 de mayo».',
    ],
    'categorias': {
        1: 'administracion',
        2: 'empleo',
        3: 'defensa',
        4: 'exterior',
        5: 'empleo',
        6: 'democracia',
    },
    'excepciones': {
        'empleo': [2, 3, 4, 5, 14, 15, 16],
        'rural': [6],
        'sanidad': [7],
        'defensa': [8],
        'justicia': [9],
        'exterior': [10, 11, 12, 13],
        'democracia': [17, 18],
    },
    'cifras': [
        {
            'valor': '> 14 %',
            'unidad': 'tasa de desempleo citada en el manifiesto',
            'texto': 'Tasa de desempleo superior al 14 % atribuida al marco de la UE',
            'contexto': 'tasa de desempleo superior al 14%',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
